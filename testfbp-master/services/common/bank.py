# -*- coding: utf-8 -*-
"""
@Time  ： 2023/4/21 13:38
@Auth  ： huangliyu
@Email :huangliyu@linklogis.com
@Team  : 标品产品开发团队
@project ：MultiSTD
"""

import sys
from tep.client import BaseRequest


class Bank(BaseRequest):
    def get_bank_list(self, client):
        """
        获取银行信息公共方法，不需要传参
        @param client: 操作的端口，内管端或客户端，取值只能是agw或sp
        @return: 返回值是一个json格式的数据
        """
        interface = self.case_vars.interface_info[self.__class__.__name__][sys._getframe().f_code.co_name]
        res = self.request(
            method=interface['method'],
            url=self.case_vars.domain[client] + interface['url'],
            params=interface['body'],
            headers=self.case_vars.interface_info['headers'][client],
            cookies=self.case_vars.get(client + '_cookie'),  # 登录后的cookie
            verify=False)
        return res.json()

    def get_one_bank_info(self, client, bank_code=None, city_code=None, bank_name=None):
        """
        @param client: 操作的端口，内管端或客户端，取值只能是agw或sp
        @param bank_code: 银行编码，不传默认取配置文件中的值
        @param city_code: 城市编码，不传默认取配置文件中的值
        @param bank_name: 银行名称，不传默认取配置文件中的值
        @return:
        """
        interface = self.case_vars.interface_info[self.__class__.__name__][sys._getframe().f_code.co_name]
        if bank_code is not None:
            interface['body']["bankCode"] = bank_code
        elif bank_code is not None:
            interface['body']["cityCode"] = city_code
        elif bank_name is not None:
            interface['body']["bankName"] = bank_name
        res = self.request(
            method=interface['method'],
            url=self.case_vars.domain[client] + interface['url'],
            params=interface['body'],
            headers=self.case_vars.interface_info['headers'][client],
            cookies=self.case_vars.get(client + '_cookie'),  # 登录后的cookie
            verify=False)
        return res.json()

    def add_bank_account(self, client, cust_id, account_name, account_no):
        """
        添加银行卡账户信息
        @param client: 操作的端口，内管端或客户端，取值只能是agw或sp
        @param cust_id: 客户id
        @param account_name: 账户名
        @param account_no: 银行卡号
        @return:
        """
        interface = self.case_vars.interface_info[self.__class__.__name__][sys._getframe().f_code.co_name]
        interface['body']["custId"] = cust_id
        interface['body']["accountName"] = account_name
        interface['body']["accountNo"] = account_no
        # interface['body']["custAccountBankBaseDTO"] = {
        #     "bankCode": "CCB",
        #     "bankCodeName": "中国建设银行",
        #     "bankBranchName": "中国建设银行股份有限公司深圳建设路支行",
        #     "bankBranchId": "105584000048",
        #     "bankProvName": "广东省",
        #     "bankProvCode": "440000",
        #     "bankCityName": "深圳市",
        #     "bankCityCode": "440300",
        #     "bankNo": "105584000048"
        # }
        res = self.request(
            method=interface['method'],
            url=self.case_vars.domain[client] + interface['url'],
            json=interface['body'],
            headers=self.case_vars.interface_info['headers'][client],
            cookies=self.case_vars.get(client + '_cookie'),  # 登录后的cookie
            verify=False)
        return res.json()

    def set_default_account_flag(self, client, bank_id):
        interface = self.case_vars.interface_info[self.__class__.__name__][sys._getframe().f_code.co_name]
        interface['body']["id"] = bank_id
        interface["body"]['flag'] =client
        res = self.request(
            method=interface['method'],
            url=self.case_vars.domain[client] + interface['url'],
            json=interface['body'],
            headers=self.case_vars.interface_info['headers'][client],
            cookies=self.case_vars.get(client + '_cookie'),  # 登录后的cookie
            verify=False)
        return res.json()


if __name__ == '__main__':
    from fixtures.fixture_env_vars import get_env_vars
    from services.gateway.login import LoginAgw, LoginSp


    class Vars:
        case_vars = get_env_vars()
        pass

    # 内管端调试
    # LoginAgw(Vars).login('agw')
    # Bank(Vars).get_bank_list('agw')
    # Bank(Vars).get_one_bank_info('agw', '140000')
    # Bank(Vars).add_bank_account('agw', cust_id='6525344382661519820', account_name='张三', account_no='8080808080808')
    # # 供应商端调试
    # LoginSp(Vars).login('sp')
    # Bank(Vars).add_bank_account('sp', cust_id='6525344382661519820', account_name='张三', account_no='9080808080808')
    # Bank(Vars).get_bank_list('sp')
