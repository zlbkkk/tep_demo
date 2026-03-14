# -*- coding: utf-8 -*-
"""
@Time  ： 2025/4/14 11:54
@Auth  ： huangliyu
@Email :huangliyu@linklogis.com
@Team  : 研发二部
@project ：TestFbp
"""

import os
import sys

from utils.time_stamp import TimeStamp

project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if project_root not in sys.path:
    sys.path.insert(0, project_root)
import random
import threading
from time import sleep
from urllib.parse import quote

from loguru import logger
from services.gateway.login_fbp import login
from fixtures.fixture_env_vars import db_fbp
from services.common.meidia_file_tree import media
from services.common.upload_file import upload
from services.common.business_common import business
from services.cust.cust_manage import custAgw, custSp, custOPS
from services.cust.gen_cust_info import gen_cust_info, deep_replace
from services.cust.face_verify import Face
from utils.create_data import data
from utils.file_handle import get_exit_files, get_resource_dir
from services.workflow.ops import ops, update_auto_check_result

# 全局线程锁，用于保护ID生成和获取的原子操作
_id_generation_lock = threading.Lock()


#


def __upload_files(client, cust_id, busiKeyEncrypt, is_head_company, author_id=None, modelCode='MA001'):
    # 查询影像树文件信息
    catgId = media.list_file_tree(
        client='agw',
        model_code=modelCode,
        busi_key=cust_id,
        busiKeyEncrypt=busiKeyEncrypt
    )

    # 如果是总公司,不需要上传总公司影像件信息
    if is_head_company == "Y":
        exclude_categories = {
            "总公司营业执照",
            "总公司法定代表人证件(人像面)",
            "总公司法定代表人证件(国徽面)"
        }
        for i in exclude_categories:
            del catgId[i]
    # 遍历所有目录
    for category_name, category_id in catgId.items():
        # 获取该目录下的文件
        files = get_exit_files('files/images', category_name)
        # 上传该目录下的所有文件
        for file_name in files:
            if category_name == file_name.rsplit('.', 1)[0]:
                try:
                    # logger.info(f"准备上传文件: {file_path}")
                    upload.upload_media_file(
                        client=client,
                        busi_key=cust_id,
                        author_id=author_id,
                        file_name=file_name,
                        model_code=modelCode,
                        catg_id=category_id,
                        busiKeyEncrypt=busiKeyEncrypt
                    )
                except Exception as e:
                    # 处理上传失败的情况
                    logger.info(f"文件上传失败: {file_name}, 错误: {str(e)}")


def agw_add(build_type, is_head_company, companyTypes: list, build_status, company_info: dict = None, productName=None,
            dbTenantName=None,
            projectName=None,
            user_info=None,
            **kwargs):
    """
    创建用户
    is_submit:控制生成的开户状态，造数工具需要使用到
    @return: 返回企业信息
    "核心企业": "CORE",
     "核心企业分公司": "CORE_BRANCH",
     "核心企业子公司": "CORE_SUB",
     "核心企业职能部门": "CORE_FUNCTIONAL_DEPARTMENT",
     "供应商": "SUPPLIER",
     "资金方": "FINANCE",
     identifyStyle传值INVITE（客户录入）、INVITE_AGW（平台录入）
    """
    # 第一步生成企业基本信息
    logger.warning("*****第一步生成基本资料信息*****")
    global cust_name, author_phone, second_company_info, third_company_info, four_company_info, Dbtenantcode, projectId, productId, remark, db_tenant_name
    if projectName:
        tenant_info = business.get_tenant_info_by_project(projectName)
        Dbtenantcode = tenant_info['db_tenant_code']
        projectId = tenant_info['project_id']
        productId = tenant_info['product_id']
        remark = tenant_info['platform_product_code']
        sql1 = f"select lt.name FROM lowcode_pplatform.tenant_setting_config lt WHERE lt.db_tenant_code='{Dbtenantcode}'"
        db_tenant_name = db_fbp.execute_sql(sql1)[0][0]
    elif productName and dbTenantName:
        db_tenant_name = dbTenantName
        sql1 = f"select lt.db_tenant_code FROM lowcode_pplatform.tenant_setting_config lt WHERE lt.tenant_flag_zh='{dbTenantName}'"
        Dbtenantcode = db_fbp.execute_sql(sql1)[0][0]
        product_list = custAgw.get_all_product_by_cust_type(tenantCode=Dbtenantcode, companyType=companyTypes[0])
        projectId = None
        for product in product_list:
            if product["platformProductName"] == productName:
                productId = product["platformProductId"]
                remark = product['platformProductCode']
                logger.info(f"查询到的产品名称标识为【{remark}】")
                break
        else:
            logger.error(f"产品名称【{productName}】在当前租户【{Dbtenantcode}】不存在，请检查")
    base_company_info = gen_cust_info(build_type=build_type, step=1, company_info=company_info, user_info=user_info,
                                      companyTypes=companyTypes, is_head_company=is_head_company, **kwargs)
    formItems = base_company_info["formItems"]
    for i in formItems:
        if i["url"] == "/cust-web/custInfo/checkCustInfoBeforeSave":
            cust_name = i["data"]["custCompanyInfoDO"]["name"]
            author_phone = i["data"]["custPersonInfoDO"]["phone"]
    if build_type == '平台录入':
        base_company_info = deep_replace(base_company_info, key_target='identifyStyle', key_value='INVITE_AGW')
    elif build_type == '客户录入':
        base_company_info = deep_replace(base_company_info, key_target='identifyStyle', key_value='INVITE')
    elif build_type == '简易认证':
        base_company_info = deep_replace(base_company_info, key_target='identifyStyle', key_value='SIMPLE')

    base_company_info = deep_replace(base_company_info, key_target='projectId', key_value=projectId)
    base_company_info = deep_replace(base_company_info, key_target='tenantCode', key_value=Dbtenantcode)
    base_company_info = deep_replace(base_company_info, key_target='productId', key_value=productId)
    base_company_info = deep_replace(base_company_info, key_target='remark', key_value=remark)
    custEnglishName = custAgw.fomat_chinese_to_pinyin(cust_name)["data"]
    base_company_info = deep_replace(base_company_info, key_target='custEnglishName', key_value=custEnglishName)
    base_company_info = deep_replace(base_company_info, key_target='custShortName', key_value=cust_name)
    base_company_info = deep_replace(base_company_info, key_target='custEnglishShortName', key_value=custEnglishName)
    # 使用线程锁保护ID生成和获取，确保原子操作，防止多线程并发时ID被覆盖
    with _id_generation_lock:
        custAgw.generateIds(size=2)
        cust_id = custAgw.case_vars.get("id")[0]
        busiKeyEncrypt = custAgw.case_vars.get("sign_id")[0]
        author_id = custAgw.case_vars.get("id")[1]
    base_company_info = deep_replace(base_company_info, old_value='cust_id', new_value=cust_id)
    base_company_info = deep_replace(base_company_info, old_value='author_id', new_value=author_id)
    if "FINANCE" in companyTypes:
        # 如果kwargs中有填写，则取填写的值；否则使用默认值
        financeOrgName = kwargs.get("financeOrgName", "中国银行")
        financeOrgFlag = custAgw.get_finance_org_flag(financeOrgName)
        abroadCust = kwargs.get("abroadCust", "N")
        outsideOrg = kwargs.get("outsideOrg", "N")
        base_company_info = deep_replace(base_company_info, key_target='abroadCust', key_value=abroadCust)  # 是否境外必传
        base_company_info = deep_replace(base_company_info, key_target='outsideOrg', key_value=outsideOrg)  # 是否外部机构必传
        base_company_info = deep_replace(base_company_info, key_target='financeOrgFlag',
                                         key_value=financeOrgFlag)  # 金融机构身份标识
    # 上传影像件
    __upload_files(client='agw', cust_id=cust_id, author_id=author_id, busiKeyEncrypt=busiKeyEncrypt,
                   is_head_company=is_head_company)
    # 随机选择一个运营客服
    operation_list = custAgw.get_operation_list()
    operation = random.choice(operation_list)
    base_company_info = deep_replace(base_company_info, key_target='operator', key_value=operation["userName"])
    base_company_info = deep_replace(base_company_info, key_target='operatorId', key_value=operation["id"])
    base_company_info = deep_replace(base_company_info, key_target='operatorRealname', key_value=operation["realName"])
    base_company_info["context"]["businessIdEncrypt"] = busiKeyEncrypt
    # 第一步保存企业基本信息

    logger.warning("*****第一步保存基本资料信息*****")
    custAgw.submit_cust_info(Dbtenantcode=Dbtenantcode, payload=base_company_info)
    if build_type != '简易认证':
        # 第二步保存企业资料信息
        logger.warning("*****第二步生成企业资料信息*****")
        second_company_info = gen_cust_info(step=2, build_type=build_type, companyTypes=companyTypes,
                                            is_head_company=is_head_company)
        second_company_info = deep_replace(second_company_info, old_value='cust_id', new_value=cust_id)
        if is_head_company != "Y":
            # 生成总公司信息，使用线程锁保护ID生成和获取
            with _id_generation_lock:
                custAgw.generateIds(size=1)
                head_cust_id = custAgw.case_vars.get("id")[0]
                headBusiKeyEncrypt = custAgw.case_vars.get("sign_id")[0]
            second_company_info = deep_replace(second_company_info, old_value='head_cust_id', new_value=head_cust_id)
            second_company_info["context"]["businessIdEncrypt"] = busiKeyEncrypt
            __upload_files(client='agw', cust_id=head_cust_id, is_head_company=is_head_company,
                           busiKeyEncrypt=headBusiKeyEncrypt)
        # 通过企业id查询code
        sql = f"select code from lowcode_pplatform.cust_company_info cci where cci.id ='{cust_id}'"
        cust_code = db_fbp.execute_sql(sql)[0]
        second_company_info = deep_replace(second_company_info, key_target='code', key_value=cust_code)
        logger.warning("*****第二步保存企业资料信息*****")
        custAgw.submit_cust_info(Dbtenantcode=Dbtenantcode, payload=second_company_info)
        # 第三步添加银行账号信息
        third_company_info = gen_cust_info(step=3, build_type=build_type, companyTypes=companyTypes,
                                           is_head_company=is_head_company)
        third_company_info = deep_replace(third_company_info, old_value='cust_id', new_value=cust_id)
        third_company_info = deep_replace(third_company_info, key_target='accountName', key_value=cust_name)
        third_company_info = deep_replace(third_company_info, key_target='accountNo',
                                          key_value=data.create_credit_card_number())
        third_company_info["context"]["businessIdEncrypt"] = busiKeyEncrypt
        logger.warning("*****第三步保存银行账号信息*****")
        custAgw.submit_cust_info(Dbtenantcode=Dbtenantcode, payload=third_company_info)
        # 提交流程到下一节点
        if build_status != 'INIT':
            four_company_info = gen_cust_info(step=4, build_type=build_type, companyTypes=companyTypes,
                                              is_head_company=is_head_company)
            four_company_info = deep_replace(four_company_info, old_value='cust_id', new_value=cust_id)
            four_company_info["context"]["businessIdEncrypt"] = busiKeyEncrypt
            if build_type == '客户录入':
                four_company_info["formItems"][0]["filters"] = [
                    {
                        "type": "JAVA",
                        "key": "f1f8js7a"
                    }
                ]
                four_company_info["formItems"][0]["condition"] = {
                    "expression": "true",
                    "type": "EL",
                    "key": "f1f2vqms"
                }

            else:
                pass
            logger.warning("*****第四步提交流程到下一节点*****")
            custAgw.submit_cust_info(Dbtenantcode=Dbtenantcode, payload=four_company_info)
        else:
            logger.info(f"*****已保存初始化状态的企业信息：{cust_name}*****")
    else:
        third_company_info = deep_replace(base_company_info, key_target='accountName', key_value=cust_name)
        third_company_info = deep_replace(base_company_info, key_target='accountNo',
                                          key_value=data.create_credit_card_number())
        logger.warning("*****简易认证直接提交建档*****")

    company_info = {
        "base_company_info": base_company_info,
        "company_name": cust_name,
        "cust_id": cust_id,
        "author_id": author_id,
        "author_phone": author_phone,
        "db_tenant_name": db_tenant_name
    }
    custAgw.case_vars.put('company_name', cust_name)
    custAgw.case_vars.put('cust_id', cust_id)
    if build_type != "简易认证":
        company_info["second_company_info"] = second_company_info
        company_info["third_company_info"] = third_company_info
        if build_status != 'INIT':
            company_info["four_company_info"] = four_company_info
    else:
        pass
    return company_info


def cust_face_verify(companyId):
    logger.info(f'客户端企业信息确认步骤：人脸识别')
    Face.buildCustUserFaceVerifyParamDTO(businessKey=companyId)
    Face.skin()
    Face.getBusiThirdConfig()
    Face.face_verify()
    custOPS.getAndSaveFaceVerifyResultNew(businessKey=companyId)


def cust_confirm(companyId, companyType, isHeadCompany, authModel="on_auth", legal_verify_type="LEGAL_SMS"):
    """客户端进行客户信息确认"""
    global is_cust_confirm
    is_cust_confirm = "N"
    custSp.checkLogin()
    custSp.init()
    sql1 = f"SELECT name FROM lowcode_pplatform.cust_company_info WHERE id = '{companyId}'"
    company_name = db_fbp.execute_sql(sql1)[0][0]
    current_user = custSp.getCurrentUser()
    current_company_id = current_user['companyId']
    if companyId != current_company_id:
        custSp.changeCompany(companyId=companyId, companyName=company_name, companyType=companyType[0])
    else:
        logger.info(f"当前登录企业和建档企业一致，无需切换企业")
    custSp.canInputProjectCode()
    custSp.checkNeedCrossTenantSync()
    custSp.checkBuild()
    custSp.needMiniAuth()
    custSp.isGetDbTenantCode()
    custSp.get_token(companyId=companyId, companyType=companyType)
    custOPS.update_head_company(isHeadCompany=isHeadCompany)
    company_info = custOPS.index_company_info()
    corpStatus = company_info["custCorpStatusDOList"]
    identify_style = business.case_vars.get("identify_style")
    if corpStatus:
        if identify_style == "INVITE_AGW":
            for i in corpStatus:
                corp_status_id = i["id"]
                if i["remark"] != "签署授权书":
                    if i["remark"] == "添加收款账户":
                        taskDefKey = "account"
                    else:
                        taskDefKey = "info"
                    logger.warning(f'客户端企业信息确认步骤：{i["remark"]}')
                    custOPS.update_company_info(corp_status_id=corp_status_id, taskDefKey=taskDefKey)
                    custOPS.success(corp_status_id=corp_status_id)
                elif i["remark"] == "签署授权书":  # 平台录入在最后签署授权书环节进行人脸识别
                    auth_res = custOPS.get_auth_type(corpId=corp_status_id)
                    userAuth = auth_res["data"]["userAuth"]
                    legalAuth = auth_res["data"]["legalAuth"]
                    if userAuth or legalAuth:
                        cust_face_verify(companyId)
                        update_auto_check_result(businessId=ops.case_vars.get("ops_businessId"))
                        logger.info("*******人脸识别完成，提交认证结果******")
                        custOPS.commitConfirmInfo(corp_status_id=corp_status_id)
                        # if is_confirm_read == "Y":
                        #     custSp.previewDownload(companyId=companyId)
                        #     custSp.confirmRead(companyId=companyId)
                else:
                    logger.warning(f'未获取到corpStatus信息！')
        elif identify_style == "INVITE":
            for i in corpStatus:
                corp_status_id = i["id"]
                if i["remark"] not in ["确认被授权人", "签署授权书"]:
                    if i["remark"] == "添加收款账户":
                        taskDefKey = "account"
                    else:
                        taskDefKey = "info"
                    logger.warning(f'客户端企业信息确认步骤：{i["remark"]}')
                    custOPS.update_company_info(corp_status_id=corp_status_id, taskDefKey=taskDefKey)
                    custOPS.success(corp_status_id=corp_status_id)
                elif i["remark"] == "确认被授权人":  # 客户录入在确认被授权人环节进行人脸识别
                    auth_res = custOPS.get_auth_type(corpId=corp_status_id)
                    userAuth = auth_res["data"]["userAuth"]
                    legalAuth = auth_res["data"]["legalAuth"]
                    if userAuth or legalAuth:
                        cust_face_verify(companyId)
                        custOPS.success(corp_status_id=corp_status_id)

                elif i["remark"] == "签署授权书":  # 客户录入签署授权书环节支持选择线上/线下签署
                    custOPS.updateAuthModel(authModel, corpId=corp_status_id)
                    if authModel == "on_auth":
                        files = custOPS.preViewAuthFileList()

                        def get_file_list():
                            file_list = []
                            for one in files:
                                fileRename = one["fileRename"]
                                file_list.append(fileRename)
                            return file_list

                        file_list = get_file_list()
                        logger.info(f"*************获取的协议内容：【{file_list}】*************")
                        for name in file_list:
                            logger.info(f"*************线上签署协议：【{name}】*************")
                            # 进行 URL 编码
                            encoded_file_name = quote(name)
                            custOPS.updateRead(fileName=encoded_file_name, corpStatusId=corp_status_id)

                    elif authModel == "off_auth":
                        busiKeyEncrypt = custAgw.case_vars.get("sign_id")[0]
                        author_id = custAgw.case_vars.get("id")[1]
                        file_name = "企业授权及确认书.pdf"
                        upload.upload_media_file(
                            client="PC",
                            busi_key=companyId,
                            author_id=author_id,
                            file_name=file_name,
                            model_code="MA001",
                            catg_id="A0004",
                            busiKeyEncrypt=busiKeyEncrypt
                        )
                    custOPS.updateLegalPersonVerifyType(verifyType=legal_verify_type)
                    legal_auth_res = custOPS.get_auth_type(corpId=corp_status_id, name="auth")
                    legal_auth = legal_auth_res["data"]["legalAuth"]
                    if legal_auth:
                        if legal_verify_type == "LEGAL_FACE_MISS":  # 法人人脸识别
                            cust_face_verify(companyId)
                            # legal_verify_type == "LEGAL_SMS"
                        else:  # 法人短信验证
                            custOPS.phoneSendCode()
                            custOPS.phoneSendCodeCheck()
                        logger.info(f"*************客户认证步骤已完成，提交运营中台审批*************")
                        custOPS.success(corp_status_id=corp_status_id)
                        is_cust_confirm = "Y"
                else:
                    logger.info(f'所有corpStatus已处理完成')
        elif identify_style == "SIMPLIE":
            pass
        else:
            logger.error(f'不支持操作的建档方式：{identify_style}')
    else:
        logger.warning(f'未获取到corpStatus信息！')
    return is_cust_confirm


def cust_add(buildType, companyTypes, isHeadCompany, company_info: dict = None, user_info=None, projectName=None,
             buildStatus='BUILD_SUCCESS', **kwargs):
    """buildStatus（企业认证状态）枚举值：
     INIT（初始化）
    BUILD_SUCCESS（认证成功）
    CUST_BUILDING（审批中）
    CUST_CONFIRM_AWAIT(待客户确认)
    AWAIT_CUST_CONFIRM(待客户认证)
    BUILD_FAIL(认证失败)
    """
    if buildStatus in ['INIT', 'BUILD_SUCCESS', 'CUST_BUILDING', 'CUST_CONFIRM_AWAIT', 'AWAIT_CUST_CONFIRM',
                       'BUILD_FAIL']:
        company_info = agw_add(build_type=buildType,
                               is_head_company=isHeadCompany,
                               projectName=projectName,
                               companyTypes=companyTypes,
                               company_info=company_info,
                               user_info=user_info,
                               build_status=buildStatus,
                               **kwargs)
        sleep(3)
        author_id = company_info['author_id']
        username = company_info['author_phone']
        dbtenantName = company_info["db_tenant_name"]
        companyId = company_info["cust_id"]
        # 从返回的company_info中获取企业名称，而不是使用全局变量
        cust_name = company_info.get("company_name")
        if not cust_name:
            logger.error("无法获取企业名称，请检查agw_add返回值")
            raise ValueError("无法获取企业名称，企业创建可能失败")
        sp_password = kwargs.get("sp_password", "Aa@123456")
        isSetPassword = kwargs.get("isSetPassword", "Y")
        if buildStatus != 'INIT':
            if isSetPassword == "Y":
                login.login(client="pc", dbtenantName=dbtenantName, username=username, password=sp_password)
            max_retries = 10  # 最大重试次数
            retry_count = 0
            while retry_count < max_retries:
                retry_count += 1
                logger.info(f'******************第{retry_count}次查询企业建档状态******************')
                cust_info = business.get_company_info(company_name=cust_name, tenant_name=dbtenantName)
                # 检查查询结果是否为None，多线程并发时可能查询不到数据
                if cust_info is None:
                    logger.warning(f'第{retry_count}次查询企业【{cust_name}】信息失败，可能数据尚未同步到数据库，等待后重试')
                    if retry_count < max_retries:
                        sleep(2)  # 等待2秒后重试
                        continue
                    else:
                        logger.error(f'查询企业【{cust_name}】信息达到最大重试次数，无法获取企业状态')
                        raise ValueError(f'无法查询到企业【{cust_name}】的信息，请检查企业是否创建成功')
                cust_build_status = cust_info[2]
                if buildStatus == cust_build_status:
                    logger.info(f'******************已新增企业认证状态为【{cust_build_status}】的企业数据******************')
                    break
                if cust_build_status == 'CUST_BUILDING' and buildStatus != 'CUST_BUILDING':  # 审批中
                    if buildStatus == "BUILD_FAIL":
                        first_approve_res = "reject"
                    else:
                        first_approve_res = "pass"
                    ops.approve(company_name=cust_name, first_approve_res=first_approve_res)
                    sleep(2)
                    logger.info('******************运营中台审批完成再次查询企业建档状态******************')
                elif cust_build_status == 'CUST_CONFIRM_AWAIT' and buildStatus != 'CUST_CONFIRM_AWAIT':  # 平台录入或客户录入，待客户确认
                    confirm_count = 0
                    while confirm_count == 0:
                        cust_confirm(companyId=companyId, companyType=companyTypes, isHeadCompany=isHeadCompany)
                        confirm_count += 1
                        sleep(5)
                        logger.info(f'******************客户认证完成再次查询企业建档状态******************')
                    continue
                elif cust_build_status == 'AWAIT_CUST_CONFIRM' and buildStatus != 'AWAIT_CUST_CONFIRM':  # 简易认证，待客户认证
                    # 待客户确认状态，无需操作，跳出循环
                    logger.info('******************简易认证的企业请登录客户端确认******************')
                    break
                elif cust_build_status == 'CUST_BUILD_SUCCESS' or cust_build_status == 'BUILD_SUCCESS':
                    logger.info('******************企业建档完成，流程结束******************')
                    break
                elif cust_build_status not in ['CUST_BUILDING', 'CUST_CONFIRM_AWAIT', 'AWAIT_CUST_CONFIRM',
                                               'CUST_BUILD_SUCCESS', 'BUILD_SUCCESS', 'BUILD_FAIL']:
                    logger.warning(f'不支持的建档状态:{cust_build_status}，请检查')
                    break

                # 在最后一次循环前添加短暂延迟，确保状态更新
                if retry_count < max_retries:
                    sleep(2)
                else:
                    logger.warning(f'建档状态查询已达到最大重试次数{max_retries}')
                    break
        else:
            pass
        return company_info
    else:
        logger.warning(f'建档认证状态枚举值【{buildStatus}】不在定义范围内，请检查')


if __name__ == '__main__':
    from utils.public import SerialNumberGenerator

    gen = SerialNumberGenerator(digits=3)
    login.login(client="agw", dbtenantName='联易融自营租户', username="huangliyu2", password="Aa@123457")
    # type = {
    #         "核心企业": "CORE",
    #         "项目公司": "PROJECT_COMPANY",
    #         "供应商": "SUPPLIER",
    #         "资金方": "FINANCE",
    #         "核心企业管理机构"："CORE_MANAGER",
    #         "经销商": "DEALER"}

    # # 以下所有角色建档需传
    # companyTypes = ["FINANCE"]
    companyTypes = ["CORE"]
    # companyTypes = ["SUPPLIER"]
    # companyTypes = ["PROJECT_COMPANY"]
    # companyTypes = ["DEALER"]
    needRegisterCa = "Y"  # 供应商/项目公司必须开通ca,为Y
    # cust_name = data.create_company_name() + 'auto'
    # cust_name = 'ly的开单额度测试金融' + gen.next()
    cust_name = '勿动产融压测造数测试企业' + TimeStamp.str_time()
    # cust_name = 'ly的开单额度测试金融' + TimeStamp.str_time()
    # projectName = 'ly的交e保测试项目无需重算服务费'
    # projectName = 'ly的测试项目（产融新建）1112'
    projectName = 'ly的自营租户交e保测试项目'
    # projectName = 'LN1项目1'
    # projectName = '陆港易融-中国银行'
    # projectName = 'ly的交e保测试项目'  # uat
    # projectName = '深天马项目'
    # projectName = '怡亚通项目'
    # projectName = 'LN1应收易融项目'
    # 92个体工商户统码
    # cust_cert_no = data.generate_usci(cust_tp="G")
    # 91开头企业统码
    cust_cert_no = data.generate_usci(cust_tp="B")
    # cust_cert_no = "91130283431793727Y"
    cust_info = {
        "cust_name": cust_name,
        "cust_cert_no": cust_cert_no,
    }
    user_info = {
        # "author_name": "李昊",
        # "author_card_no": "440304199403031253",
        # "author_phone": "18902345763",
        # "author_email": "huangliyu@linklogis.com",
        # "legal_name": "李昊六六",
        # "legal_card_no": "440304199403031253",
        # "legal_phone": "18902345763",
        # "legal_email": "huangliyu@linklogis.com",
        # "author_name": "朱程",
        # "author_card_no": "440304199403036732",
        # "author_phone": "18123445679",
        # "author_email": "huangliyu@linklogis.com",
        # "legal_name": "朱程",
        # "legal_card_no": "440304199403036732",
        # "legal_phone": "18123445679",
        # "legal_email": "huangliyu@linklogis.com",
        "author_name": "张淑英",
        "author_card_no": "511025194409037922",
        "author_phone": "15137858800",
        "author_email": "yangyuan@minglu.cn",
        "legal_name": "张淑英",
        "legal_card_no": "511025194409037922",
        "legal_phone": "15137858800",
        "legal_email": "yangyuan@minglu.c",
    }
    # # buildStatus（企业认证状态）枚举值：
    # # INIT（初始化）BUILD_SUCCESS（认证成功）CUST_BUILDING（审批中）BUILD_FAIL(认证失败)
    # # CUST_CONFIRM_AWAIT(待客户确认-平台录入、客户录入) AWAIT_CUST_CONFIRM(待客户认证-简易认证)
    build_status = 'BUILD_SUCCESS'
    is_head_company = 'Y'
    build_type = '客户录入'  # 枚举：平台录入、简易认证、客户录入
    # # 金融机构建档需额外传：
    # #user_info传了取传的值，传None随机生成
    company_info = cust_add(buildType=build_type,
                            companyTypes=companyTypes,
                            projectName=projectName,
                            company_info=cust_info,
                            user_info=None,
                            # user_info=user_info,
                            isHeadCompany=is_head_company,
                            buildStatus=build_status,
                            needRegisterCa=needRegisterCa,
                            isSetPassword="Y",
                            )
