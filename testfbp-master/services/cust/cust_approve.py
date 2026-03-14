# -*- coding: utf-8 -*-
"""
@Time  ： 2023/4/6 11:35
@Auth  ： huanngliyu
@Email :huangliyu@linklogis.com
@Team  : 标品产品开发团队
@project ：MultiSTD
"""
import json
import sys
from time import sleep

from loguru import logger
from tep.client import BaseRequest
from fixtures.fixture_env_vars import Vars
from services.cust.cust_manage import custAgw
from services.workflow.workflow import workflow


class CustApprove(BaseRequest):
    """内管端客户管理审批相关方法"""

    def query_info_verify(self, app_no: str) -> list:
        """
        查询企业基本信息核验结果
        @param app_no: 业务流程编号
        @return: 返回值是一个json数据
        """
        # 获取当前接口的初始化数据信息
        interface = self.case_vars.interface_info[self.__class__.__name__][sys._getframe().f_code.co_name]
        __url = self.case_vars.domain['agw'] + interface['url']
        payload = interface['body']
        payload["appNo"] = app_no
        res = self.request(
            method=interface['method'],
            url=__url,
            params=payload,
            headers=self.case_vars.req_headers['agw'],
            cookies=self.case_vars.get('agw_cookie'),
            verify=False)
        assert res.json()['message'] == "OK"
        assert res.json()['code'] == "200"
        return res.json()

    def query_media_verify(self, app_no: str) -> list:
        """
        查询企业影像件核验结果
        @param app_no: 业务流程编号
        @return: 返回值为自动核查比对不通过的核查类型
        """
        # 获取当前接口的初始化数据信息
        interface = self.case_vars.interface_info[self.__class__.__name__][sys._getframe().f_code.co_name]
        __url = self.case_vars.domain['agw'] + interface['url']
        payload = interface['body']
        payload["appNo"] = app_no
        res = self.request(
            method=interface['method'],
            url=__url,
            params=payload,
            headers=self.case_vars.req_headers['agw'],
            cookies=self.case_vars.get('agw_cookie'),
            verify=False)
        assert res.json()['message'] == "OK"
        assert res.json()['code'] == "200"
        return res.json()

    def save_manual(self, app_no, check_type, check_msg='人工核查通过', check_result='MANUAL_AUTHENTICATION_PASSED'):
        """
        人工核验企业信息
        @param app_no: 业务流程编号
        @param check_type: 需要核验的项目类型
        @param check_msg: 人工核验意见，可不传，默认核验意见为“人工核查通过”
        @param check_result: 人工核验结果，可不传，默认核验通过
        @return: 返回值是一个json数据
        """
        # 获取当前接口的初始化数据信息
        interface = self.case_vars.interface_info[self.__class__.__name__][sys._getframe().f_code.co_name]
        __url = self.case_vars.domain['agw'] + interface['url']
        payload = interface['body']
        payload["appNo"] = app_no
        payload["checkType"] = check_type
        payload["manualCheckMsg"] = check_msg
        payload["manualCheckResult"] = check_result
        res = self.request(
            method=interface['method'],
            url=__url,
            json=payload,
            headers=self.case_vars.req_headers['agw'],
            cookies=self.case_vars.get('agw_cookie'),
            verify=False)
        assert res.json()['message'] == "OK"
        assert res.json()['code'] == "200"
        return res.json()

    def __loop_verify_res(self, businessKey,userBusinessKey):

        count = 0
        check_type = []
        while True:
            count += 1
            sleep(2)
            logger.warning(f"第{count}次轮询审批页面的自动化核查结果")
            # 审批页面查询企业基本信息核验结果不通过的核查类型
            res_info_verify = self.query_info_verify(businessKey)['data']
            # 审批页面查询企业影像件核验结果不通过的核查类型
            res_media_verify = self.query_media_verify(businessKey=businessKey,userBusinessKey=userBusinessKey)['data']
            if (None not in res_info_verify and None not in res_media_verify) or count == 26:
                num1 = 0
                for data in res_info_verify:
                    if data:
                        if "审核不通过" in json.loads(data['autoCheckResult'])['displayName']:
                            num1 += 1
                            check_type.append(json.loads(data['checkType'])['dictParam'])  # 获取自动化核查不通过的项目类型
                num2 = 0
                for res in res_media_verify:
                    if res:
                        if "自动认证不通过" in json.loads(res['autoCheckResult'])['displayName']:
                            num2 += 1
                            check_type.append(json.loads(res['checkType'])['dictParam'])  # 获取自动化核查不通过的项目类型
                if len(check_type) == num1 + num2 or len(check_type) == 6:
                    break
                elif "CORE_FUNCTIONAL_DEPARTMENT" in companyTypes and len(check_type) == 2:
                    break
            elif count == 120:
                logger.warning(f"查询次数达到{count}次自动退出")
                break
            else:
                continue
        return check_type

    def approve(self, cust_name, first_approve_res='pass', second_approve_res='pass'):
        logger.info("******内管端客户管理审批-业务经理审批******")
        result1 = workflow.listPage('agw', approve_type='cust', keyword=cust_name)
        one_task_id = result1['taskId']
        business_key = result1['businessKey']
        workflow.claim_task('agw', one_task_id)
        if first_approve_res == 'pass':
            # 获取审批页面核查不通过的类型，全部标记为人工核查通过
            company = custAgw.get_cust_info(cust_name)['data']['records'][0]['companyTypes']
            companyTypes = []
            for i in company:
                companyTypes.append(json.loads(i)['dictParam'])
            check_type_list = self.__loop_verify_res(business_key=business_key, companyTypes=companyTypes)
            for check_type in check_type_list:
                self.save_manual(business_key, check_type)
        # 业务经理审批提交审批结果
        workflow.submit('agw', one_task_id, approve_result=first_approve_res)
        if first_approve_res == 'pass':
            logger.info("******内管端客户管理审批-风控负责人审批******")
            result2 = workflow.listPage('agw', approve_type='cust', keyword=cust_name)
            two_task_id = result2['taskId']
            workflow.claim_task('agw', two_task_id)
            workflow.submit('agw', two_task_id, approve_result=second_approve_res)


cust_approve = CustApprove(Vars)

if __name__ == '__main__':
    from services.gateway.login import loginAgw

    business_key = '1662722006333919232'
    cust_name = ''
    loginAgw.login()
    cust_approve.approve('毕节市网新恒天传媒有限公司')
    # res = cust_approve.loop_verify_res(business_key=business_key)
    # print(res)
