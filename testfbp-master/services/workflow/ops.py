# -*- coding: utf-8 -*-
"""
@Time  ： 2025/5/21 13:54
@Auth  ： huangliyu
@Email :huangliyu@linklogis.com
@Team  : 产融平台
@project ：Fbp
"""
import json
import os
import sys
from time import sleep

from loguru import logger
from requests import Timeout, RequestException

from fixtures.base_fixtrue import BaseRequest
from fixtures.fixture_env_vars import Vars, db_ops

from utils.file_handle import get_pro_path


def update_auto_check_result(businessId):
    sql1 = f"select auto_check_result,manual_check_result from operation_cust.cust_auto_check where business_key = '{businessId}'"
    auto_check_results = db_ops.execute_sql(sql1)
    for i in auto_check_results:
        if i[0] == 'fail' or 'toBeVerified' and i[1] != "pass":
            sql2 = f"update operation_cust.cust_auto_check set auto_check_result='pass' where business_key = '{businessId}'"
            db_ops.execute_sql(sql2)


class OPS(BaseRequest):

    # def listPage(self, queryType, keyword=None):
    #     """
    #     运营中台查询建档审核待领取列表
    #     @param client: 操作的端口类型，取值只能是‘agw’(内管端)或'sp'（客户端）
    #     @param approve_type: 审批类型,取值只能是cust、
    #     @param business_key:
    #     @return: 根据入参返回待领取任务数据或任务id
    #     """
    #     # 获取当前接口的初始化数据信息
    #     interface = self.case_vars.interface_info[self.__class__.__name__][sys._getframe().f_code.co_name]
    #     __url = self.case_vars.domain['ops'] + interface['url']
    #     payload = interface['body']
    #     payload['queryCondition']['extData']['ext1'] = keyword
    #     res = self.request(
    #         method=interface['method'],
    #         url=__url,
    #         params={"queryType": queryType},
    #         json=payload,
    #         headers={"Cookie": self.case_vars.get('agw_cookie')},
    #         verify=False)
    #     assert res.status_code == 200 and res.json()['code'] == '200'
    #     if keyword is not None:  # 如果传入查询关键字，则返回对应的任务id和业务编号businesskey
    #         for record in res.json()['data']['records']:
    #             if len(record) > 0:
    #                 if keyword in (
    #                         record['extData']['ext1'],
    #                         record['extData']['ext2'],
    #                         record['extData']['ext4'],
    #                         record['extData']['ext5'],
    #                         record['extData']['ext6']):
    #                     return {'taskId': record['id'], 'businessId': record['businessId']}
    #             else:
    #                 logger.warning(f"未查询到关键字为【{keyword}】的记录")
    #                 return res.json()
    #     else:
    #         return res.json()

    def listPage(self, queryType, keyword=None, return_data_pattern="dict", current=1, size=10):
        """
        查询待领取/待办列表
        queryType:unAssigned(待领取)，assigned(待办)
        """

        # 获取当前接口的初始化数据信息
        interface = self.case_vars.interface_info[self.__class__.__name__][sys._getframe().f_code.co_name]
        __url = self.case_vars.domain['ops'] + interface['url']
        payload = interface['body']
        payload['queryCondition']['extData']['ext1'] = keyword
        payload['current'] = current
        payload['size'] = size
        res = self.request(
            method=interface['method'],
            url=__url,
            params={"queryType": queryType},
            json=payload,
            headers={"Cookie": self.case_vars.get('agw_cookie')},
            verify=False)
        assert res.status_code == 200 and res.json()['code'] == '200'
        result = res.json()['data']
        records = result['records']
        if keyword is not None:  # 如果传入查询关键字，则返回对应的任务id和业务编号businesskey
            if return_data_pattern == "dict":
                for record in records:
                    if len(record) > 0:
                        if keyword in (
                                record['extData']['ext1'],
                                record['extData']['ext2'],
                                record['extData']['ext4'],
                                record['extData']['ext6']) or (
                                'ext5' in record['extData'] and keyword in (record['extData']['ext5'])):
                            taskId = record['id']
                            businessId = record['businessId']
                            appNo = record['appNo']
                            self.case_vars.put('taskId', taskId)
                            self.case_vars.put('businessId', businessId)
                            self.case_vars.put('appNo', appNo)
                            return {'taskId': taskId, 'businessId': businessId}
                    else:
                        logger.warning(f"未查询到关键字为【{keyword}】的记录")
                        return res.json()
            else:
                return result
        else:
            return res.json()

    def claim_task(self, task_id: str) -> str:
        """
        领取任务
        @param client: 操作的端口类型，取值只能是‘agw’(内管端)或'sp'（客户端）
        @param task_id: 任务id
        @return: 返回值是一个json格式的数据
        """
        # 获取当前接口的初始化数据信息
        interface = self.case_vars.interface_info[self.__class__.__name__][sys._getframe().f_code.co_name]
        __url = self.case_vars.domain['ops'] + interface['url']
        res = self.request(
            method=interface['method'],
            url=__url,
            params={"taskId": task_id},
            headers={"Cookie": self.case_vars.get('agw_cookie')},
            verify=False)
        assert res.json()['message'] == "OK"
        assert res.json()['code'] == "200"
        return res.json()

    #
    def unclaim_task(self, task_id: str) -> str:
        """
        退领任务
        @param task_id: 任务id
        @return: 返回值是一个json格式的数据
        """
        interface = self.case_vars.interface_info[self.__class__.__name__][sys._getframe().f_code.co_name]
        __url = self.case_vars.domain['ops'] + interface['url']
        res = self.request(
            method=interface['method'],
            url=__url,
            params={"taskId": task_id},
            headers={"Cookie": self.case_vars.get('agw_cookie')},
            verify=False)
        assert res.json()['message'] == "OK"
        assert res.json()['code'] == "200"
        return res.json()

    def listTaskAuditStateByTaskId(self, task_id: str) -> dict:
        """
        退领任务
        @param task_id: 任务id
        @return: 返回值是一个json格式的数据
        """
        interface = self.case_vars.interface_info[self.__class__.__name__][sys._getframe().f_code.co_name]
        __url = self.case_vars.domain['ops'] + interface['url']
        res = self.request(
            method=interface['method'],
            url=__url,
            params={"taskId": task_id},
            headers={"Cookie": self.case_vars.get('agw_cookie')},
            verify=False).json()
        assert res['message'] == "OK"
        assert res['code'] == "200"
        return res

    def getCompanyRelUser(self, company_id: str) -> dict:
        """
        退领任务
        @param task_id: 任务id
        @return: 返回值是一个json格式的数据
        """
        interface = self.case_vars.interface_info[self.__class__.__name__][sys._getframe().f_code.co_name]
        __url = self.case_vars.domain['ops'] + interface['url']
        res = self.request(
            method=interface['method'],
            url=__url,
            json={"id": company_id},
            headers={"Cookie": self.case_vars.get('agw_cookie')},
            verify=False).json()
        assert res['message'] == "成功"
        assert res['code'] == "200"
        return res['data']

    def getInfoCheck(self, businessKey: str, isReVerifyFrom3rdServ="Y"):
        """
        获取自动化核查-信息核查结果
        @param businessKey: 业务流程编号
        @return: 返回值是一个json格式的数据
        """
        global is_ocr, manualCheckResult
        interface = self.case_vars.interface_info[self.__class__.__name__][sys._getframe().f_code.co_name]
        __url = self.case_vars.domain['ops'] + interface['url']
        payload = interface['body']
        payload["businessKey"] = businessKey
        payload["isReVerifyFrom3rdServ"] = isReVerifyFrom3rdServ
        res = self.request(
            method=interface['method'],
            url=__url,
            json=payload,
            headers={"Cookie": self.case_vars.get('agw_cookie')},
            verify=False)
        assert res.json()['message'] == "成功"
        assert res.json()['code'] == "200"
        failed_ids = []
        for item in res.json()["data"]:
            if "autoCheckResult" in item:
                check_result = json.loads(item["autoCheckResult"])
                if check_result.get("displayName") == "审核不通过":
                    failed_ids.append(item["id"])
                    is_ocr = "Y"
                    manualCheckResult = item.get("manualCheckResult", "N")
                elif check_result.get("displayName") == "待核查":
                    is_ocr = "N"
                    manualCheckResult = item.get("manualCheckResult", "N")
        return {"failed_ids": failed_ids,
                "is_ocr": is_ocr,
                "manualCheckResult": manualCheckResult,
                }

    def getMediaCheckInfo(self, businessKey: str, userBusinessKey):
        """
        获取自动化核查-影像件核查结果
        @param businessKey: 业务流程编号
          @param userBusinessKey：被授权人id
        @return: 返回值是一个json格式的数据
        """
        global is_ocr, manualCheckResult
        interface = self.case_vars.interface_info[self.__class__.__name__][sys._getframe().f_code.co_name]
        __url = self.case_vars.domain['ops'] + interface['url']
        payload = interface['body']
        payload["businessKey"] = businessKey
        payload["userBusinessKey"] = userBusinessKey
        res = self.request(
            method=interface['method'],
            url=__url,
            json=payload,
            headers={"Cookie": self.case_vars.get('agw_cookie')},
            verify=False)
        assert res.json()['message'] == "成功"
        assert res.json()['code'] == "200"
        failed_ids = []
        for item in res.json()["data"]["totalCompareList"]:
            if "checkFlag" in item:
                check_result = json.loads(item["checkFlag"])
                if check_result.get("displayName") == "审核不通过":
                    failed_ids.append(item["id"])
                    is_ocr = "Y"
                    manualCheckResult = item.get("manualCheckResult", "N")
                elif check_result.get("displayName") == "待核查":
                    is_ocr = "N"
                    manualCheckResult = item.get("manualCheckResult", "N")

        return {"failed_ids": failed_ids,
                "is_ocr": is_ocr,
                "manualCheckResult": manualCheckResult,
                }

    def updateAutoCheckInfo(self, check_info_id, check_type="media", businessKey=None, manualCheckResult="PASS") -> str:
        """
        获取自动化核查-影像件核查结果
        @param businessKey: 业务流程编号
          @param userBusinessKey：被授权人id
        @return: 返回值是一个json格式的数据
        """
        interface = self.case_vars.interface_info[self.__class__.__name__][sys._getframe().f_code.co_name]
        __url = self.case_vars.domain['ops'] + interface['url']
        payload = interface['body']
        payload["id"] = check_info_id
        payload["manualCheckResult"] = manualCheckResult
        if check_type == "info":
            payload["businessKey"] = businessKey
        res = self.request(
            method=interface['method'],
            url=__url,
            json=payload,
            headers={"Cookie": self.case_vars.get('agw_cookie')},
            verify=False)
        assert res.json()['message'] == "成功"
        assert res.json()['code'] == "200"
        return res.json()

    def completeTask(self, auditState, taskId) -> str:
        """
        获取自动化核查-影像件核查结果
        @param businessKey: 业务流程编号
          @param userBusinessKey：被授权人id
        @return: 返回值是一个json格式的数据
        """

        interface = self.case_vars.interface_info[self.__class__.__name__][sys._getframe().f_code.co_name]
        __url = self.case_vars.domain['ops'] + interface['url']
        payload = interface['body']
        payload["auditState"] = auditState
        payload["taskId"] = taskId
        if auditState == "通过":
            payload["comment"] = "自动化测试审核通过"
        else:
            payload["comment"] = "自动化测试审核拒绝"
        try:
            res = self.request(
                method=interface['method'],
                url=__url,
                params=payload,
                headers={"Cookie": self.case_vars.get('agw_cookie')},
                verify=False)
            response = res.json()
            self.case_vars.put('response', response)
        except Exception as e:
            logger.error(e)

    def ops_upload_media_file(self, file_name, busi_key, model_code, catg_id, author_id=None):
        """
        上传影像文件公共方法
        @param client: 操作的端口类型，取值只能是‘agw’(内管端)或'sp'（客户端）
        @param file_name: 文件名称，从images下取文件对应的文件名称
        @param catgId: 文件分类
        @param model_code: 企业影像固定为MA001
        @return: 返回值是一个json格式的数据
        :param author_id: 被授权人id
        """
        # 获取当前接口的初始化数据信息--从interface.yaml读取相应的信息
        file_path = get_pro_path() + f'/files/images/{file_name}'
        f = open(file_path, 'rb')
        payload = {'rename': False, 'modelCode': model_code, 'catgId': catg_id, 'busiKey': busi_key}
        if catg_id in ['A0011', 'A0004']:
            payload['userBusiKey'] = author_id
        global __url, files, name
        file_extension = os.path.splitext(file_name)[1].lower()  # 判断文件类型
        # # 内管端，域名加s,文件名为files
        # if client == 'agw':
        #     __url = self.case_vars.domain[client] + interface['url'] + 's'  # 内管端域名uploadMediaFiles
        #     name = 'files'
        # # 客户端，域名不加s,文件名为file
        # elif client == 'sp':
        #     __url = self.case_vars.domain[client] + interface['url']  # 客户端域名uploadMediaFile
        #     name = 'file'
        __url = self.case_vars.domain['ops'] + '/operation-platform-web/media/opera/do/uploadMediaFile'
        name = 'file'
        if file_extension == '.png':
            files = {name: (file_name, f, 'image/png')}
        elif file_extension == '.jpg' or '.jpeg':
            files = {name: (file_name, f, 'image/jpeg')}
        elif file_extension == '.pdf':
            files = {name: (file_name, f, 'application/pdf')}
        else:
            logger.error('client传值错误，请传入agw或sp')
        header = {'Cookie': self.case_vars.get('agw_cookie')}
        res = self.request(
            method='post',
            url=__url,
            params=payload,
            files=files,
            headers=header,
            verify=False)
        assert res.json()['message'] == "成功"
        assert res.json()['code'] == "200"
        return res.json()

    def reOcrAndCheck(self, companyId: str, max_retries: int = 1, timeout=40) -> dict:
        """
        获取自动化核查-影像件核查结果

        Args:
            companyId: 公司ID
            max_retries: 最大重试次数，默认为3

        Returns:
            返回解析后的JSON响应数据

        Raises:
            RequestException: 当请求失败且达到最大重试次数时抛出
            AssertionError: 当响应不符合预期时抛出
        """
        # 获取接口配置信息
        interface_name = self.__class__.__name__
        method_name = sys._getframe().f_code.co_name
        interface = self.case_vars.interface_info[interface_name][method_name]

        # 构造请求URL和payload
        url = self.case_vars.domain['ops'] + interface['url']
        payload = {**interface['body'], "companyId": companyId}

        # 准备请求头
        headers = {"Cookie": self.case_vars.get('agw_cookie')}
        # 重试逻辑
        for retry in range(1, max_retries + 1):
            try:
                # 发送请求
                response = self.request(
                    method=interface['method'],
                    url=url,
                    params=payload,
                    headers=headers,
                    verify=False,
                    timeout=timeout  # 超时参数
                )

                # 验证响应
                response_data = response.json()
                if response.status_code == 504:
                    raise TimeoutError("504 Gateway Timeout")

                elif response_data.get('code') != "200":
                    raise ValueError(f"Unexpected response code: {response_data.get('code')}")

                elif response_data.get('message') != "OK":
                    raise ValueError(f"Unexpected message: {response_data.get('message')}")
                return response_data
            except Timeout:
                # 超时异常处理
                logger.warning(f"************ocr请求超时【{timeout}】秒，数据库修改自动化核查结果为通过***********")
                update_auto_check_result(companyId)
            except (TimeoutError, RequestException, ValueError) as e:
                logger.warning(f"请求失败 ({str(e)}), 重试 {retry}/{max_retries}...")
                if retry == max_retries:
                    logger.warning("达到最大重试次数，ocr操作失败")

    def approve(self, company_name, first_approve_res='pass', second_approve_res='pass'):
        global auditState, res1
        logger.warning("******运营中台节点1：企业工商信息查询（合同岗）审批******")
        count = 0
        while count < 15:
            count += 1
            sleep(3)
            logger.warning(f"审批节点1第{count}次查询待领取列表")
            res1 = self.listPage(keyword=company_name, queryType="unAssigned")
            if res1 is not None:
                first_task_id = res1['taskId']
                self.claim_task(task_id=first_task_id)
                break
            else:
                logger.warning(f"审批节点1第{count}次查询待办列表")
                res1 = self.listPage(keyword=company_name, queryType="assigned")
                if res1 is not None:
                    break

        if count < 15:
            first_task_id = res1['taskId']
            businessId = res1['businessId']
            self.case_vars.put('ops_businessId', businessId)
            if first_approve_res == 'pass':
                company_rel_info = self.getCompanyRelUser(company_id=businessId)
                author_id = company_rel_info["custEnterpriseUserDO"]["id"]
                check_media = self.getMediaCheckInfo(businessKey=businessId, userBusinessKey=author_id)
                is_ocr = check_media["is_ocr"]
                if is_ocr == "N":
                    # 重新OCR识别
                    logger.info("******运营中台OCR******")
                    self.reOcrAndCheck(companyId=businessId)
                else:
                    logger.info("******已经通过OCR识别，直接获取核查不通过的数据******")
                # 获取自动化核查不通过的id，手动标记通过
                check_info = self.getInfoCheck(businessKey=businessId)
                check_info_fail_id = check_info["failed_ids"]
                check_media = self.getMediaCheckInfo(businessKey=businessId, userBusinessKey=author_id)
                check_media_fail_id = check_media["failed_ids"]
                logger.warning("******人工核查不通过的信息******")
                for info_id in check_info_fail_id:
                    self.updateAutoCheckInfo(check_info_id=info_id, check_type='info', businessKey=businessId)
                logger.warning("******人工核查不通过的影像件******")
                for meidia_id in check_media_fail_id:
                    self.updateAutoCheckInfo(check_info_id=meidia_id)
                # 提交审批结果
                auditState_list = self.listTaskAuditStateByTaskId(task_id=first_task_id)["data"]
                for i in auditState_list:
                    if i.get("value") == "提交风控审核":
                        auditState = "提交风控审核"
                        break
                    elif i.get("value") == "通过":
                        auditState = "通过"
                        break
                    elif i.get("value") == "提交客户确认":
                        auditState = "提交客户确认"
                        break
                self.completeTask(auditState=auditState, taskId=first_task_id)
                first_result = self.case_vars.get('response')
                print(first_result)
                if "审核未通过" in first_result['message']:
                    update_auto_check_result(businessId)
                    logger.info("******数据库修改自动化核查结果后再次审批******")
                    self.completeTask(auditState=auditState, taskId=first_task_id)
                else:
                    pass
                if auditState == "提交风控审核":
                    logger.warning("******运营中台节点2：企业审核(风控岗)审批******")
                    count = 0
                    while True:
                        count += 1
                        sleep(3)
                        logger.warning(f"审批节点2第{count}次查询待领取列表")
                        unclaim_res = self.listPage(keyword=company_name, queryType="unAssigned")
                        if unclaim_res is not None:
                            self.claim_task(task_id=unclaim_res['taskId'])
                        logger.warning(f"审批节点2第{count}次查询待办列表")
                        todo_res = self.listPage(keyword=company_name, queryType="assigned")
                        if todo_res is not None or count == 15:
                            break
                    second_task_id = todo_res['taskId']
                    if second_approve_res == 'pass':
                        # 上传面签材料
                        self.ops_upload_media_file(busi_key=businessId, author_id=author_id,
                                                   file_name="运营中台审核面签材料.jpg",
                                                   model_code="MA001Z", catg_id="A0028")
                        # 提交审批结果
                        self.completeTask(auditState="提交客户确认", taskId=second_task_id)
                    else:
                        # 提交审批结果
                        self.completeTask(auditState="退回", taskId=second_task_id)
            elif first_approve_res != 'pass':
                self.completeTask(auditState="拒绝", taskId=first_task_id)
        else:
            logger.warning(f"******运营中台未获取到审核任务，查询企业建档状态******")
            sql1 = f"select check_status from operation_cust.cust_enterprise where company_name = '{company_name}'"
            check_status = db_ops.execute_sql(sql1)
            if check_status == "CUSTS003":
                logger.info(f"******企业建档满足十项核查自动审核通过，企业已认证成功******")
            else:
                logger.warning(f"******企业建档异常，请检查******")


ops = OPS(Vars)
if __name__ == '__main__':
    from services.gateway.login_fbp import login

    login.login(client="agw", dbtenantName='联易融自营租户', username="huangliyu2", password="Aa@123457")
    #
    result = ops.listPage(keyword='交e保清分测试金融202505271830', queryType="assigned", return_data_pattern="list")
    # # print(result)
    # ops.claim_task(result['taskId'])
    # ops.reOcrAndCheck(companyId=result['businessId'])
    # result = ops.listPage(keyword="交e保清分测试核心客户录入202506041542")
    # print(result)
    # ops.approve(company_name="ly的测试企业1", author_id="1964874095775784962")
    # ops.getInfoCheck(businessKey="1927691183651950593",isReVerifyFrom3rdServ="N")
    # ops.unclaim_task(result['taskId'])

    # result2 = ops.listPage('交e保清分测试供应三')
    # print(result2)

    # LoginSp(Vars).login('sp', '13600000009', 'Aa@123456')
    # ops.claim_task('sp', '1520201')
    # ops.unclaim_task('sp', '1520201')
    # ops.submit('sp', '1520201', approve_result='back')
    # login.login(client="pc", dbtenanantName="LN1", username="14766818059", password="Aa@123457")
    # custSp.get_token(companyId="6825881476756467043", companyType="SUPPLIER")
    # custSp.buildCustUserFaceVerifyParamDTO(businessKey='6074083894156417111')
