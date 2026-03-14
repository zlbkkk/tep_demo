# -*- coding: utf-8 -*-
"""
@Time  ： 2025/9/22 18:08
@Auth  ： huangliyu
@Email :huangliyu@linklogis.com
@Team  : 产融平台
@project ：Fbp
"""
import math
import traceback

from fixtures.fixture_env_vars import db_fbp
from services.cust.cust_add import cust_add
from services.cust.cust_manage import custAgw, custSp
from services.gateway.login_fbp import login
from services.workflow.ops import ops
from utils.create_data import data
from utils.log import logger
from utils.public import SerialNumberGenerator
from utils.time_stamp import TimeStamp
import threading
import time
import queue
from concurrent.futures import ThreadPoolExecutor, as_completed
import uuid


# 全局线程安全的序列号生成器
_global_gen_lock = threading.Lock()
_global_gen = SerialNumberGenerator(digits=3, start=0)


def create_cust(build_status):
    # 使用线程安全的全局序列号生成器
    with _global_gen_lock:
        serial_num = _global_gen.next()

    # 获取线程ID和微秒级时间戳，确保唯一性
    thread_id = threading.current_thread().ident
    # 使用微秒级时间戳 + 线程ID + UUID短码确保唯一性
    mic_time = TimeStamp.mic_time()
    uuid_hex = uuid.uuid4().hex[:4]
    unique_suffix = f"{mic_time}{thread_id % 10000}{uuid_hex}"

    # type = {
    #         "核心企业": "CORE",
    #         "项目公司": "PROJECT_COMPANY",
    #         "供应商": "SUPPLIER",
    #         "资金方": "FINANCE",
    #         "核心企业管理机构"："CORE_MANAGER",
    #         "经销商": "DEALER"}

    companyTypes = ["SUPPLIER"]
    needRegisterCa = "Y"  # 供应商/项目公司必须开通ca,为Y
    # 使用时间戳 + 序列号 + 唯一后缀确保企业名称唯一
    time_str = TimeStamp.str_time()
    cust_name = (f'勿动产融压测造数企业{time_str}'
                 f'{serial_num}{unique_suffix[-8:]}')
    # projectName = 'ly的交e保测试项目无需重算服务费'
    # projectName = 'ly的测试项目（产融新建）1112'
    # projectName = 'ly的自营租户交e保测试项目'
    projectName = 'ly的交e保清分项目'  # dev2

    # 使用线程ID和UUID确保统一社会信用代码的唯一性
    # 虽然generate_usci使用随机数，但在高并发下仍可能碰撞
    # 注意：统一社会信用代码有固定格式，不能直接修改
    max_retries = 10
    cust_cert_no = None
    for _ in range(max_retries):
        cert_no = data.generate_usci(cust_tp="B")
        # 这里可以添加数据库检查逻辑，确保cert_no唯一
        # 暂时使用生成的cert_no，如果后续有重复，
        # 可以通过数据库唯一约束捕获
        cust_cert_no = cert_no
        break

    if not cust_cert_no:
        # 如果生成失败，使用UUID作为后备方案
        # （需要根据实际业务调整）
        raise ValueError("无法生成唯一的统一社会信用代码")

    cust_info = {
        "cust_name": cust_name,
        "cust_cert_no": cust_cert_no,
    }
    # # buildStatus（企业认证状态）枚举值：
    # # INIT（初始化）BUILD_SUCCESS（认证成功）
    # # CUST_BUILDING（审批中）BUILD_FAIL(认证失败)
    # # CUST_CONFIRM_AWAIT(待客户确认-平台录入、客户录入)
    # # AWAIT_CUST_CONFIRM(待客户认证-简易认证)
    is_head_company = 'Y'
    isSetPassword = "N"
    build_type = '客户录入'  # 枚举：平台录入、简易认证、客户录入
    cust_add(buildType=build_type,
             companyTypes=companyTypes,
             projectName=projectName,
             company_info=cust_info,
             user_info=None,
             isHeadCompany=is_head_company,
             buildStatus=build_status,
             needRegisterCa=needRegisterCa,
             isSetPassword=isSetPassword,
             )


def make_cust(num, build_status='CUST_BUILDING', thread_count=5, max_retries=0,
              show_progress=True, timeout_per_task=300):
    """
    Args:
        num: 需要创建的企业数量
        thread_count: 线程数，默认为5
        max_retries: 最大重试次数，默认为2
        show_progress: 是否显示进度，默认为True
        timeout_per_task: 每个任务的超时时间（秒），默认5分钟
    """
    global progress_bar
    start_time = time.time()

    # 创建任务队列
    task_queue = queue.Queue()
    for i in range(num):
        task_queue.put(i + 1)

    # 共享资源保护
    lock = threading.Lock()
    success_count = 0
    failed_count = 0
    completed_tasks = 0  # 已完成任务计数（无论成功失败）
    error_details = []  # 存储详细的错误信息

    # 进度显示
    if show_progress:
        try:
            from tqdm import tqdm
            progress_bar = tqdm(total=num, desc="创建企业进度")
        except ImportError:
            print("未安装tqdm库，将使用简单进度显示")
            show_progress = False

    # 任务状态跟踪
    task_status = {}  # 记录每个任务的状态和重试次数

    def worker():
        """工作线程函数"""
        nonlocal success_count, failed_count, completed_tasks, error_details

        while True:
            try:
                # 从队列获取任务，设置超时避免永久阻塞
                try:
                    task_num = task_queue.get(timeout=1)  # 1秒超时
                except queue.Empty:
                    # 检查是否所有任务都已完成
                    with lock:
                        if completed_tasks >= num:
                            break
                    continue

                # 初始化任务状态
                if task_num not in task_status:
                    task_status[task_num] = {'retries': 0, 'status': 'pending'}

                retries = task_status[task_num]['retries']

                # 检查是否超过最大重试次数
                if retries > max_retries:
                    with lock:
                        failed_count += 1
                        completed_tasks += 1
                        error_msg = f"第{task_num}个企业新增失败，已超过最大重试次数"
                        error_details.append({
                            'task_num': task_num,
                            'error': error_msg,
                            'retries': retries,
                            'thread': threading.current_thread().name
                        })
                        logger.error(error_msg)
                        if show_progress:
                            progress_bar.update(1)
                    task_queue.task_done()
                    continue

                try:
                    thread_name = threading.current_thread().name
                    logger.info(f"线程 {thread_name} 开始新增第{task_num}个企业")

                    # 设置任务超时
                    try:
                        create_cust(build_status=build_status)

                        with lock:
                            success_count += 1
                            completed_tasks += 1
                            logger.info(f"第{task_num}个企业新增成功")
                            if show_progress:
                                progress_bar.update(1)

                    except Exception as e:
                        error_msg = f"第{task_num}个企业新增失败: {str(e)}"
                        logger.error(error_msg)
                        # 检查是否达到最大重试次数
                        if retries < max_retries:
                            logger.info(f"第{task_num}个企业将进行第{retries + 1}次重试")
                            # 重新放回队列
                            task_queue.put(task_num)
                            task_status[task_num]['retries'] += 1
                        else:
                            with lock:
                                failed_count += 1
                                completed_tasks += 1
                                final_error_msg = (f"第{task_num}个企业新增最终失败，"
                                                   f"已重试{retries}次")
                                error_details.append({
                                    'task_num': task_num,
                                    'error': final_error_msg,
                                    'original_error': str(e),
                                    'retries': retries,
                                    'thread': threading.current_thread().name,
                                    'traceback': traceback.format_exc()
                                })
                                logger.error(final_error_msg)
                                if show_progress:
                                    progress_bar.update(1)

                except Exception as e:
                    error_msg = f"第{task_num}个企业新增失败: {str(e)}"
                    logger.error(error_msg)

                    # 检查是否达到最大重试次数
                    if retries < max_retries:
                        logger.info(f"第{task_num}个企业将进行第{retries + 1}次重试")
                        # 重新放回队列
                        task_queue.put(task_num)
                        task_status[task_num]['retries'] += 1
                    else:
                        with lock:
                            failed_count += 1
                            completed_tasks += 1
                            final_error_msg = (f"第{task_num}个企业新增最终失败，"
                                               f"已重试{retries}次")
                            error_details.append({
                                'task_num': task_num,
                                'error': final_error_msg,
                                'original_error': str(e),
                                'retries': retries,
                                'thread': threading.current_thread().name,
                                'traceback': traceback.format_exc()
                            })
                            logger.error(final_error_msg)
                            if show_progress:
                                progress_bar.update(1)

                finally:
                    # 标记任务完成（只有最终成功或失败的任务才标记）
                    if task_status[task_num].get('status') == 'completed':
                        task_queue.task_done()
                    elif retries >= max_retries:
                        task_status[task_num]['status'] = 'completed'
                        task_queue.task_done()

            except Exception as e:
                logger.error(f"工作线程异常: {e}")
                traceback.print_exc()

    # 使用ThreadPoolExecutor
    logger.info(f"开始使用{thread_count}个线程创建{num}个企业，最大重试次数{max_retries}")

    # 创建线程池
    with ThreadPoolExecutor(max_workers=thread_count, thread_name_prefix="CustWorker") as executor:
        # 提交任务
        futures = [executor.submit(worker) for _ in range(min(thread_count, num))]

        # 设置总体超时（最长等待时间）
        overall_timeout = timeout_per_task * num / thread_count + 300  # 预估时间 + 5分钟缓冲

        try:
            # 等待所有任务完成，设置超时
            for future in as_completed(futures, timeout=overall_timeout):
                try:
                    future.result()
                except Exception as e:
                    logger.error(f"线程执行异常: {e}")
        except TimeoutError:
            logger.error(f"任务执行超时，已运行{time.time() - start_time:.2f}秒")
            # 强制关闭线程池
            executor.shutdown(wait=False)

    # 关闭进度条
    if show_progress:
        progress_bar.close()

    end_time = time.time()
    time_interval_seconds = end_time - start_time
    time_interval_minutes = time_interval_seconds / 60

    logger.warning(f"企业新增任务完成: 成功{success_count}个, "
                   f"失败{failed_count}个")
    logger.warning(f"总用时: {time_interval_seconds:.2f}秒 "
                   f"({time_interval_minutes:.2f}分钟)")

    if num > 0:
        logger.warning(f"平均每个企业用时: {time_interval_seconds / num:.2f}秒")
        logger.warning(f"QPS(每秒处理数): {num / time_interval_seconds:.2f}")

    # 统一输出所有失败任务的详细错误信息
    if error_details:
        logger.error("=" * 80)
        logger.error("企业新增失败详细错误信息汇总:")
        logger.error("=" * 80)
        for i, error_info in enumerate(error_details, 1):
            logger.error(f"失败任务 {i}:")
            logger.error(f"  任务编号: {error_info['task_num']}")
            logger.error(f"  执行线程: {error_info['thread']}")
            logger.error(f"  重试次数: {error_info['retries']}")
            logger.error(f"  错误信息: {error_info['error']}")
            if 'original_error' in error_info:
                logger.error(f"  原始错误: {error_info['original_error']}")
            if 'traceback' in error_info:
                logger.error("  错误堆栈:")
                for line in error_info['traceback'].split('\n'):
                    if line.strip():
                        logger.error(f"    {line}")
            logger.error("-" * 60)
        logger.error("=" * 80)
        logger.error(f"总计 {len(error_details)} 个任务失败，"
                     f"详细错误信息如上所示")
    else:
        logger.info("所有任务均执行成功，无失败记录")

    return success_count, failed_count


def get_approve_cust_data(num, file_name, keyword="产融压测造数企业勿动", thread_count=20):
    with open(file_name, 'r+', encoding='utf-8') as f:
        f.truncate()
        result_unassigned = ops.listPage(queryType="unAssigned", keyword=keyword, return_data_pattern="list")
        total_unassigned = result_unassigned["total"]
        logger.info(f"待领取列表共{total_unassigned}笔数据")
        if total_unassigned > 0:
            pages_unassigned = result_unassigned["pages"]
            page_count = 0
            while page_count <= pages_unassigned:
                page_count += 1
                logger.info(f"开始获取第{page_count}页数据")
                result1 = ops.listPage(queryType="unAssigned", keyword=keyword, return_data_pattern="list",
                                       current=page_count, size=100)
                cust_list1 = result1["records"]
                for one in cust_list1:
                    first_task_id = one['id']
                    ops.claim_task(task_id=first_task_id)
        result_assigned = ops.listPage(queryType="assigned", keyword=keyword, return_data_pattern="list")
        total_assigned = result_assigned["total"]
        logger.info(f"待办列表共{total_assigned}笔数据")
        if total_assigned < num:
            make_cust(num - total_assigned, thread_count=thread_count, show_progress=False)
            result_assigned = ops.listPage(queryType="assigned", keyword=keyword, return_data_pattern="list")
            total_assigned = result_assigned["total"]
        if total_assigned > 0:
            if total_assigned > num:
                pages_assigned = math.ceil(num / 100)
            else:
                pages_assigned = result_assigned["pages"]
            page_count_assigned = 0
            written_count = 0  # 记录已写入的记录数
            while page_count_assigned < pages_assigned and written_count < num:
                page_count_assigned += 1
                logger.info(f"开始获取第{page_count_assigned}页数据")
                result2 = ops.listPage(queryType="assigned", keyword=keyword, return_data_pattern="list",
                                       current=page_count_assigned, size=100)
                cust_list2 = result2["records"]
                for cust in cust_list2:
                    if written_count >= num:  # 如果已达到所需数量，跳出循环
                        break
                    first_task_id = cust['id']
                    # 获取审批结果
                    auditState_list = ops.listTaskAuditStateByTaskId(task_id=first_task_id)["data"]
                    values = [item["value"] for item in auditState_list]
                    if "拒绝" in values:
                        auditState = "拒绝"
                    else:
                        for i in auditState_list:
                            # if i.get("value") == "提交风控审核":
                            #     auditState = "提交风控审核"
                            #     businessId = cust["businessId"]
                            #     company_rel_info = ops.getCompanyRelUser(company_id=businessId)
                            #     author_id = company_rel_info["custEnterpriseUserDO"]["id"]
                            #     check_media = ops.getMediaCheckInfo(businessKey=businessId, userBusinessKey=author_id)
                            #     is_ocr = check_media["is_ocr"]
                            #     if is_ocr == "N":
                            #         # 重新OCR识别
                            #         logger.info("******运营中台OCR******")
                            #         ops.reOcrAndCheck(companyId=businessId, timeout=1)
                            #     else:
                            #         logger.info("******已经通过OCR识别，直接获取核查不通过的数据******")
                            #     # 获取自动化核查不通过的id，手动标记通过
                            #     check_info = ops.getInfoCheck(businessKey=businessId)
                            #     check_info_fail_id = check_info["failed_ids"]
                            #     check_info_manual_result = check_info["manualCheckResult"]
                            #     if check_info_manual_result != "Y":
                            #         logger.warning("******人工核查不通过的信息******")
                            #         for info_id in check_info_fail_id:
                            #             ops.updateAutoCheckInfo(check_info_id=info_id, check_type='info',
                            #                                     businessKey=businessId)
                            #     else:
                            #         logger.warning("******人工已核查不通过的信息******")
                            #     check_media = ops.getMediaCheckInfo(businessKey=businessId, userBusinessKey=author_id)
                            #     check_media_fail_id = check_media["failed_ids"]
                            #     check_media_manual_result = check_media["manualCheckResult"]
                            #     if check_media_manual_result != "Y":
                            #         logger.warning("******人工核查不通过的影像件******")
                            #         for meidia_id in check_media_fail_id:
                            #             ops.updateAutoCheckInfo(check_info_id=meidia_id)
                            #     else:
                            #         logger.warning("******人工已核查不通过的影像件******")
                            #     break
                            if i.get("value") == "通过":
                                auditState = "通过"
                                break
                            elif i.get("value") == "提交客户确认":
                                auditState = "提交客户确认"
                                break
                    taskId = first_task_id
                    appNo = cust["appNo"]
                    auditState = auditState
                    f.write(str(taskId) + ',' + str(appNo) + ',' + str(auditState) + '\n')
                    written_count += 1  # 写入一条记录后，计数器加1
        f.close()
        logger.info(f"数据获取完成，实际写入{written_count}条记录到文件{file_name}")


def get_init_cust_data(num, file_name, keyword="产融压测造数企业勿动", thread_count=20):
    with open(file_name, 'r+', encoding='utf-8') as f:
        f.truncate()
        result_page = custAgw.countData(nameKeyword=keyword, custBuildStatus="INIT")
        total_count = int(result_page["企业总数(个)"])
        logger.info(f"企业信息列表共找到{total_count}笔数据")
        if total_count < num:
            make_cust(num - total_count, thread_count=thread_count, show_progress=False)
            result_page = custAgw.page(nameKeyword=keyword, custBuildStatus="INIT", size=100)
            total_count = result_page["total"]
        if total_count > 0:
            if total_count > num:
                pages_count = math.ceil(num / 100)
            else:
                pages_count = result_page["pages"]
            page_count_init = 0
            written_count = 0  # 记录已写入的记录数
            while page_count_init < pages_count and written_count < num:
                page_count_init += 1
                logger.info(f"开始获取第{page_count_init}页数据")
                result2 = custAgw.page(nameKeyword=keyword, custBuildStatus="INIT", size=100)
                cust_list2 = result2["records"]
                for cust in cust_list2:
                    if written_count >= num:  # 如果已达到所需数量，跳出循环
                        break
                    businessId = cust["id"]
                    f.write(str(businessId) + '\n')
                    written_count += 1  # 写入一条记录后，计数器加1
        f.close()
        logger.info(f"数据获取完成，实际写入{written_count}条记录到文件{file_name}")


def get_db_tenant_code(file_name):
    sql = "select db_tenant_code from lowcode_pplatform.tenant_setting_config"
    results = db_fbp.execute_sql(sql)
    with open(file_name, 'r+', encoding='utf-8') as f:
        f.truncate()
        written_count = 0  # 记录已写入的记录数
        for item in results:
            db_tenant_code = item[0]
            f.write(str(db_tenant_code) + '\n')
            written_count += 1  # 写入一条记录后，计数器加1
    f.close()
    logger.info(f"数据获取完成，实际写入{written_count}条记录到文件{file_name}")


def get_sp_cookie(num, file_name, keyword="勿动产融压测造数企业",
                  thread_count=20, dbtenantName='联易融自营租户',
                  password="Aa@123456", cookie_thread_count=10,
                  max_retries=2):
    """
    创建指定数量的企业，获取被授权人手机号，登录获取cookie并写入文件

    Args:
        num: 需要创建的企业数量
        file_name: 输出文件名
        keyword: 企业名称关键字，默认为"产融压测造数企业勿动"
        thread_count: 创建企业的线程数，默认为20
        password: 登录密码，默认为"Aa@123456"
        cookie_thread_count: 获取cookie的线程数，默认为10
        max_retries: 最大重试次数，默认为2
    """
    # 1. 查询数据库中新建企业客户认证时未推送运营中台的数量
    # 先查询租户代码
    sql_tenant = f"SELECT db_tenant_code FROM lowcode_pplatform.tenant_setting_config WHERE name='{dbtenantName}'"
    tenant_results = db_fbp.execute_sql(sql_tenant)
    if not tenant_results:
        logger.error(f"未找到租户:{dbtenantName}")
        return
    db_tenant_code = tenant_results[0][0]
    logger.info("开始查询现有的企业个数...")
    sql_nums = f"""
            SELECT count(cci.name)
            FROM lowcode_pplatform.cust_company_info cci
            INNER JOIN lowcode_pplatform.cust_role_info cri
            ON cri.ref_cust_company_info = cci.code
            WHERE cci.name LIKE '%{keyword}%'
            AND cci.cust_build_status = 'CUST_CONFIRM_AWAIT'
            AND cci.db_tenant_code = '{db_tenant_code}'
            AND cri.platform_cust_id is null 
            ORDER BY cci.create_time DESC
        """
    nums_results = db_fbp.execute_sql(sql_nums)[0][0]
    logger.info(f"现有的企业个数为：{nums_results}个企业...")
    if nums_results < num:
        # 2. 调用make_cust方法多线程创建企业
        make_cust(num-nums_results, build_status='CUST_CONFIRM_AWAIT', thread_count=thread_count,
                  show_progress=False)
    # 3. 查询被授权人手机号
    sql_phone = f"""
        SELECT DISTINCT cpi.user_name
        FROM lowcode_pplatform.cust_person_info cpi
        INNER JOIN lowcode_pplatform.cust_company_info cci
        ON cpi.ref_cust_company_info = cci.code
        INNER JOIN lowcode_pplatform.cust_role_info cri
        ON cri.ref_cust_company_info = cci.code
        WHERE cci.name LIKE '%{keyword}%'
        AND cci.cust_build_status = 'CUST_CONFIRM_AWAIT'
        AND cci.db_tenant_code = '{db_tenant_code}'
        AND cpi.user_type = 'accountAdmin'
        AND cpi.enable = 'Y'
        AND cri.platform_cust_id is null 
        ORDER BY cci.create_time DESC
        LIMIT {num}
    """
    phone_results = db_fbp.execute_sql(sql_phone)

    if phone_results:
        # 提取手机号列表
        author_phone_list = [phone[0] for phone in phone_results]
        with open("D:/项目资料/17-产融平台/性能测试/压测脚本/产融压测/author_phone.txt", 'w', encoding='utf-8') as f:
            f.truncate()
            written_count = 0  # 记录已写入的记录数
            for item in author_phone_list:
                author_phone = item
                f.write(str(author_phone) + '\n')
                written_count += 1  # 写入一条记录后，计数器加1
        f.close()
        logger.info(f"被授权人手机号数据获取完成，实际写入{written_count}条记录到文件{file_name}")

        logger.info(f"查询到{len(author_phone_list)}个被授权人手机号")

        # 4. 多线程登录获取cookie（支持重试）
        logger.info(f"开始使用{cookie_thread_count}个线程登录获取cookie，"
                    f"最大重试次数: {max_retries}")

        # 清空文件
        with open(file_name, 'w', encoding='utf-8') as f:
            f.truncate()

        # 线程锁用于保护文件写入和计数器
        file_lock = threading.Lock()
        written_count = 0
        failed_count = 0
        error_details = []

        # 创建任务队列
        task_queue = queue.Queue()
        for phone in author_phone_list:
            task_queue.put(phone)

        # 任务状态跟踪：记录每个手机号的重试次数和状态
        phone_status = {}
        # 正在处理的手机号集合（防止同一手机号被多个线程同时处理）
        processing_phones = set()

        def get_cookie_for_phone(phone):
            """单个线程处理函数：登录并获取cookie（支持重试）"""
            nonlocal written_count, failed_count, error_details

            # 初始化手机号状态
            if phone not in phone_status:
                phone_status[phone] = {'retries': 0, 'status': 'pending'}

            retries = phone_status[phone]['retries']

            # 检查该手机号是否已经成功写入过（防止重试成功后重复写入）
            if phone_status[phone].get('status') == 'success':
                logger.debug(f"手机号{phone}已经成功获取过cookie，跳过处理")
                return True

            # 检查是否超过最大重试次数
            if retries > max_retries:
                with file_lock:
                    failed_count += 1
                    error_msg = f"手机号{phone}获取cookie失败，已超过最大重试次数"
                    error_details.append({
                        'phone': phone,
                        'error': error_msg,
                        'retries': retries,
                        'thread': threading.current_thread().name
                    })
                    logger.error(error_msg)
                return False

            try:
                # 在锁内执行登录、init 和获取 cookie，确保原子操作
                # 防止验证码被其他线程覆盖，防止 cookie 被其他线程覆盖
                sp_cookie_only = None
                with file_lock:
                    # 检查状态（可能在等待锁的过程中已经完成）
                    if phone_status[phone].get('status') == 'success':
                        logger.debug(
                            f"手机号{phone}的cookie已经写入过，"
                            f"跳过重复处理"
                        )
                        return True

                    # 第一步：登录，等待登录成功
                    # login.login() 内部会获取验证码并存储到共享的 case_vars 中
                    # 在锁内执行，确保获取验证码和使用验证码是原子操作
                    logger.info(f"手机号{phone}开始登录...")
                    login_result = login.login(
                        client="pc",
                        dbtenantName=dbtenantName,
                        username=phone,
                        password=password
                    )

                    # 确保登录成功（login.login 失败会抛出异常）
                    if login_result:
                        # 第二步：登录成功后再调用 init（在锁内执行，防止并发）
                        logger.info(f"手机号{phone}登录成功，开始初始化...")
                    custSp.init()

                        # 第三步：立即获取cookie（必须在锁内，防止被其他线程覆盖）
                    sp_cookie_only = custSp.case_vars.get('init_cookie')

                    if sp_cookie_only:
                            # 写入cookie到文件
                            with open(file_name, 'a', encoding='utf-8') as f:
                                f.write(str(sp_cookie_only) + '\n')
                                written_count += 1
                                current_count = written_count
                                # 标记为成功状态
                                phone_status[phone]['status'] = 'success'
                                # 保存手机号和cookie的映射关系（用于调试和验证）
                                phone_status[phone]['cookie'] = sp_cookie_only
                                logger.info(f"第{current_count}个cookie获取成功，"
                                            f"手机号: {phone}，重试次数: {retries}")
                                return True

                # 未获取到cookie或登录失败，需要重试（在锁外处理，避免死锁）
                if not login_result or not sp_cookie_only:
                    if retries < max_retries:
                        phone_status[phone]['retries'] += 1
                        logger.warning(
                            f"手机号{phone}登录后未获取到cookie，"
                            f"将进行第{phone_status[phone]['retries']}次重试"
                        )
                        task_queue.put(phone)  # 重新放入队列
                        return False
                    else:
                        with file_lock:
                            failed_count += 1
                            error_msg = (
                                f"手机号{phone}登录后未获取到cookie，"
                                f"已重试{retries}次"
                            )
                            error_details.append({
                                'phone': phone,
                                'error': error_msg,
                                'retries': retries,
                                'thread': threading.current_thread().name
                            })
                            logger.error(error_msg)
                        return False

            except Exception as e:
                error_msg = f"手机号{phone}处理失败: {str(e)}"
                logger.error(error_msg)
                traceback.print_exc()

                # 检查是否达到最大重试次数
                if retries < max_retries:
                    phone_status[phone]['retries'] += 1
                    logger.info(
                        f"手机号{phone}将进行第"
                        f"{phone_status[phone]['retries']}次重试"
                    )
                    task_queue.put(phone)  # 重新放入队列
                    return False
                else:
                    with file_lock:
                        failed_count += 1
                        final_error_msg = (
                            f"手机号{phone}处理最终失败，"
                            f"已重试{retries}次"
                        )
                        error_details.append({
                            'phone': phone,
                            'error': final_error_msg,
                            'original_error': str(e),
                            'retries': retries,
                            'thread': threading.current_thread().name,
                            'traceback': traceback.format_exc()
                        })
                        logger.error(final_error_msg)
                    return False

        def worker():
            """工作线程函数"""
            while True:
                try:
                    # 从队列获取任务，设置超时避免永久阻塞
                    try:
                        phone = task_queue.get(timeout=1)
                    except queue.Empty:
                        # 检查是否所有任务都已完成
                        with file_lock:
                            completed = (
                                written_count + failed_count >=
                                len(author_phone_list)
                            )
                        if completed:
                            break
                        continue

                    # 在锁内检查并标记为处理中，防止同一手机号被多个线程同时处理
                    with file_lock:
                        # 如果手机号已经成功，跳过
                        if phone_status.get(phone, {}).get('status') == 'success':
                            logger.debug(
                                f"手机号{phone}已经成功，跳过处理"
                            )
                            task_queue.task_done()
                            continue

                        # 如果手机号正在被其他线程处理，重新放回队列
                        if phone in processing_phones:
                            logger.debug(
                                f"手机号{phone}正在被其他线程处理，"
                                f"重新放回队列"
                            )
                            task_queue.put(phone)
                            task_queue.task_done()
                            continue

                        # 标记为处理中
                        processing_phones.add(phone)
                        # 初始化状态（如果不存在）
                        if phone not in phone_status:
                            phone_status[phone] = {
                                'retries': 0,
                                'status': 'pending'
                            }

                    # 处理任务
                    try:
                        get_cookie_for_phone(phone)
                    except Exception as e:
                        logger.error(
                            f"处理手机号{phone}时发生异常: {e}"
                        )
                        traceback.print_exc()
                    finally:
                        # 处理完成后，从处理中集合移除（确保异常时也能清理）
                        with file_lock:
                            processing_phones.discard(phone)
                        task_queue.task_done()

                except Exception as e:
                    logger.error(f"工作线程异常: {e}")
                    traceback.print_exc()
                    # 如果是在获取任务后出现异常，确保清理
                    try:
                        with file_lock:
                            if 'phone' in locals():
                                processing_phones.discard(phone)
                    except Exception:
                        pass

        # 使用线程池并发执行
        start_time = time.time()
        logger.info(
            f"开始使用{cookie_thread_count}个线程处理"
            f"{len(author_phone_list)}个手机号"
        )

        with ThreadPoolExecutor(
                max_workers=cookie_thread_count,
                thread_name_prefix="CookieWorker") as executor:
            # 提交工作线程
            futures = [
                executor.submit(worker)
                for _ in range(min(cookie_thread_count,
                                 len(author_phone_list)))
            ]

            # 等待所有任务完成
            for future in as_completed(futures):
                try:
                    future.result()
                except Exception as e:
                    logger.error(f"线程执行异常: {e}")

        end_time = time.time()
        logger.info(
            f"数据获取完成，成功{written_count}个，失败{failed_count}个，"
            f"总用时{end_time - start_time:.2f}秒"
        )

        # 输出失败任务的详细错误信息
        if error_details:
            logger.error("=" * 80)
            logger.error("Cookie获取失败详细错误信息汇总:")
            logger.error("=" * 80)
            for i, error_info in enumerate(error_details, 1):
                logger.error(f"失败任务 {i}:")
                logger.error(f"  手机号: {error_info['phone']}")
                logger.error(f"  执行线程: {error_info['thread']}")
                logger.error(f"  重试次数: {error_info['retries']}")
                logger.error(f"  错误信息: {error_info['error']}")
                if 'original_error' in error_info:
                    logger.error(f"  原始错误: {error_info['original_error']}")
                if 'traceback' in error_info:
                    logger.error("  错误堆栈:")
                    for line in error_info['traceback'].split('\n'):
                        if line.strip():
                            logger.error(f"    {line}")
                logger.error("-" * 60)
            logger.error("=" * 80)
            logger.error(
                f"总计 {len(error_details)} 个任务失败，"
                f"详细错误信息如上所示"
            )
        else:
            logger.warning(f"未查询到被授权人手机号，请检查关键字'{keyword}'")


if __name__ == '__main__':
    login.login(client="agw", dbtenantName='联易融自营租户', username="huangliyu2", password="Aa@123457")
    num = 110
    # CUST_BUILDING  INIT
    make_cust(num=num, build_status="CUST_CONFIRM_AWAIT", thread_count=30, show_progress=False)
    file_path = "D:/项目资料/17-产融平台/性能测试/压测脚本/产融压测"
    # get_approve_cust_data(num=num, thread_count=2, keyword="产融压测造数企业勿动",file_name=fr'{file_path}/approve_cust_data.txt')
    # get_init_cust_data(num=num, keyword="产融压测造数企业勿动", file_name=fr'{file_path}/init_cust_data.txt')
    # get_db_tenant_code(file_name=fr'{file_path}/dbTenantCode.txt')
    # get_sp_cookie(num=num, file_name=fr'{file_path}/sp_cookie_data.txt', keyword="勿动产融压测造数企业",
    #               thread_count=20, dbtenantName='联易融自营租户',cookie_thread_count=20,
    #               password="Aa@123456")
    # login.login(client="pc", dbtenantName='联易融自营租户',username='19002281826', password='Aa@123456')
    custSp.init()
    # sp_cookie_only = custSp.case_vars.get('init_cookie')
    # print(sp_cookie_only)