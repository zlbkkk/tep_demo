# -*- coding: utf-8 -*-
"""
@Time    : 2023/3/17 10:11
@Author  : huangliyu
@Email   : huangliyu@linklogis.com
@Team  : 标品产品质量管理团队
@project ：MultiSTD
"""
import sys

from loguru import logger
from tep.client import BaseRequest
from fixtures.fixture_env_vars import Vars


class Workflow(BaseRequest):

    def get_my_unclaimed(self, client: str, approve_type: str, keyword=None):
        """
        查询待领取列表
        @param client: 操作的端口类型，取值只能是‘agw’(内管端)或'sp'（客户端）
        @param approve_type: 审批类型,取值只能是cust、
        @param business_key:
        @return: 根据入参返回待领取任务数据或任务id
        """
        if client in ('agw', 'sp'):
            # 获取当前接口的初始化数据信息
            init_data = self.case_vars.interface_info[self.__class__.__name__]
            interface = init_data[sys._getframe().f_code.co_name]
            __url = self.case_vars.domain[client] + init_data[client + '_web'] + interface['url']
            payload = init_data['approve_type'][approve_type]  # 获取对应审批类型的入参信息
            payload['queryCondition']['extQueryCondition']['ext2'] = keyword
            res = self.request(
                method=interface['method'],
                url=__url,
                json=payload,
                headers=self.case_vars.interface_info['headers'][client],
                cookies=self.case_vars.get(client + '_cookie'),
                verify=False)
            assert res.status_code == 200 and res.json()['code'] == '200'
            if keyword is not None:  # 如果传入查询关键字，则返回对应的任务id和业务编号businesskey
                for record in res.json()['data']['records']:
                    if len(record) > 0:
                        if keyword in (
                                record['ext1'], record['ext2'], record['ext3'], record['ext4'], record['ext5'],
                                record['ext6']):
                            return {'taskId': record['taskId'], 'businessKey': record['ext3']}
                    else:
                        logger.warning(f"未查询到关键字为【{keyword}】的记录")
                        return res.json()
            else:
                return res.json()
        else:
            logger.error("client传值错误，请传入agw或sp")

    def get_my_todo(self, client: str, approve_type: str, keyword=None):
        """
        查询待办列表
        @param client: 操作的端口类型，取值只能是‘agw’(内管端)或'sp'（客户端）
        @param approve_type: 审批类型,取值只能是cust、
        @param business_key:
        @return: 根据入参返回待办任务数据或任务id
        """
        if client in ('agw', 'sp'):
            # 获取当前接口的初始化数据信息
            init_data = self.case_vars.interface_info[self.__class__.__name__]
            interface = init_data[sys._getframe().f_code.co_name]
            __url = self.case_vars.domain[client] + init_data[client + '_web'] + interface['url']
            payload = init_data['approve_type'][approve_type]  # 获取对应审批类型的入参信息
            payload['queryCondition']['extQueryCondition']['ext2'] = keyword
            res = self.request(
                method=interface['method'],
                url=__url,
                json=payload,
                headers=self.case_vars.interface_info['headers'][client],
                cookies=self.case_vars.get(client + '_cookie'),
                verify=False)
            assert res.status_code == 200 and res.json()['code'] == '200'
            if keyword is not None:  # 如果传入查询关键字，则返回对应的任务id和业务编号businesskey
                for record in res.json()['data']['records']:
                    if len(record) > 0:
                        if keyword in (
                                record['ext1'], record['ext2'], record['ext3'], record['ext4'], record['ext5'],
                                record['ext6']):
                            return {'taskId': record['taskId'], 'businessKey': record['ext3']}
                    else:
                        logger.warning(f"未查询到关键字为【{keyword}】的记录")
                        return res.json()
            else:
                return res.json()
        else:
            logger.error("client传值错误，请传入agw或sp")

    def claim_task(self, client: str, task_id: str) -> str:
        """
        领取任务
        @param client: 操作的端口类型，取值只能是‘agw’(内管端)或'sp'（客户端）
        @param task_id: 任务id
        @return: 返回值是一个json格式的数据
        """
        if client in ('agw', 'sp'):
            # 获取当前接口的初始化数据信息
            interface = self.case_vars.interface_info[self.__class__.__name__][sys._getframe().f_code.co_name]
            __url = self.case_vars.domain[client] + self.case_vars.interface_info[self.__class__.__name__][
                client + '_web'] + interface['url']
            res = self.request(
                method=interface['method'],
                url=__url,
                json={"taskId": task_id},
                headers=self.case_vars.interface_info['headers'][client],
                cookies=self.case_vars.get(client + '_cookie'),
                verify=False)
            assert res.json()['message'] == "OK"
            assert res.json()['code'] == "200"
            return res.json()
        else:
            logger.error("client传值错误，请传入agw或sp")

    def un_claim_task(self, client: str, task_id: str) -> str:
        """
        退领任务
        @param client: 操作的端口类型，取值只能是‘agw’(内管端)或'sp'（客户端）
        @param task_id: 任务id
        @return: 返回值是一个json格式的数据
        """
        if client in ('agw', 'sp'):
            # 获取当前接口的初始化数据信息
            interface = self.case_vars.interface_info[self.__class__.__name__][sys._getframe().f_code.co_name]
            __url = self.case_vars.domain[client] + self.case_vars.interface_info[self.__class__.__name__][
                client + '_web'] + interface['url']
            res = self.request(
                method=interface['method'],
                url=__url,
                json={"taskId": task_id},
                headers=self.case_vars.interface_info['headers'][client],
                cookies=self.case_vars.get(client + '_cookie'),
                verify=False)
            assert res.json()['message'] == "OK"
            assert res.json()['code'] == "200"
            return res.json()
        else:
            logger.error("client传值错误，请传入agw或sp")

    def submit(self, client: str, task_id: str, approve_result: str, param_json: str = None,
               approve_opinions: str = '自动化测试审批', jump_type=None) -> str:
        """
        提交审批结果
        @param client: 操作的端口类型，取值只能是‘agw’(内管端)或'sp'（客户端）
        @param task_id: 任务id
        @param param_json:
        @param approve_opinions: 审批意见，不传，默认显示为‘自动化测试审批’
        @param approve_result: 审批结果，必填，取值只能为“pass/reject/back”
        @param jump_type: 跳转类型：formal-正常流转; back-跳回源点; 当前任务是退回的时候，办理需要传参
        @return: 返回值是一个json格式的数据
        """
        if client in ('agw', 'sp'):
            # 获取当前接口的初始化数据信息
            interface = self.case_vars.interface_info[self.__class__.__name__][sys._getframe().f_code.co_name]
            __url = self.case_vars.domain[client] + self.case_vars.interface_info[self.__class__.__name__][
                client + '_web'] + interface['url']
            payload = interface['body']
            payload['taskId'] = task_id
            payload['approveResult'] = approve_result
            payload['approveOpinions'] = approve_opinions
            payload['json'] = param_json
            payload['jumpType'] = jump_type
            res = self.request(
                method=interface['method'],
                url=__url,
                json=payload,
                headers=self.case_vars.interface_info['headers'][client],
                cookies=self.case_vars.get(client + '_cookie'),
                verify=False)
            assert res.json()['message'] == "OK"
            assert res.json()['code'] == "200"
            return res.json()
        else:
            logger.error("client传值错误，请传入agw或sp")

    # 客户端待办查询
    def pageClaimAndToDo(self, procdefKeys: list, elementKeys:list,keyword=None,page="1",size=10000):
        """
        客户端待办查询
        @param task_id: 任务id
        @return: 返回值是一个json格式的数据
        """
        __url = "acflow/spyPc-web/workbench/display/pageClaimAndToDo"
        res = self.request(
            method="post",
            url=self.case_vars.domain_sp + __url,
            json={"current": page, "size": size, "asc": [], "desc": [],
                  "queryCondition": {"procdefKeys": procdefKeys,
                                     "elementKeys": elementKeys}},
            headers=self.case_vars.interface_info['headers']["sp"],
            cookies=self.case_vars.get('sp_cookie'),
            verify=False)
        assert res.json()['message'] == "OK"
        assert res.json()['code'] == "200"
        return res.json()

workflow = Workflow(Vars)
if __name__ == '__main__':
    from services.gateway.login import loginAgw, loginSp
    from services.common.business_common import business
    # loginAgw.login()
    # result = workflow.listPage('agw', 'cust', '自动化测试中建创业信息有限公司')
    # print(result)
    # workflow.claim_task('agw', '1485265')
    # workflow.un_claim_task('agw', '1485265')
    # LoginSp(Vars).login('sp', '13600000009', 'Aa@123456')
    # workflow.claim_task('sp', '1520201')
    # workflow.un_claim_task('sp', '1520201')
    # workflow.submit('sp', '1520201', approve_result='back')
    res = loginSp.login(username="13447553199", password="Aa@123456")
    companyType = 'SUPPLIER'
    companyName = res["data"]["custName"]
    companyId = res["data"]["custId"]
    business.changeCompanyType(companyId=companyId, companyName=companyName, companyType=companyType)
    file_path = "D:/项目资料/4-多级流转/多级流转标品/性能测试"
    # def get
