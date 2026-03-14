#!/usr/bin/python
# encoding=utf-8
""" 
@File : payment_confirm.py
@Time : 2023/4/23 12:08
@Author : liuna
@Email : liuna@linklogis.com
@Team : 标品产品质量管理团队
@project ：MultiSTD
"""
import sys
import random

from tep.client import BaseRequest
from utils.create_data import CreateData



class PaymentConfirm(BaseRequest):
    def page_bank(self):
        """
        查询银行列表
        @param client: 操作的端口类型，取值只能是‘agw’(内管端)或'sp'（客户端）
        @param: 其他为默认参数
        @return: 返回值是一个json格式的数据,返回值data.records[0]，作为为saveAccount新增账户接口的传参
        """
        # 获取当前接口的初始化数据信息--从interface.yaml读取相应的信息
        interface = self.case_vars.interface_info[self.__class__.__name__][sys._getframe().f_code.co_name]
        res = self.request(
            method=interface['method'],
            url=self.case_vars.domain['sp'] + interface['url'],
            json=interface['body'],
            headers=self.case_vars.interface_info['headers']['sp'],
            cookies=self.case_vars.get('sp_cookie'),  # 登录后的cookie
            verify=False)
        assert res.json()['code'] == '200'
        return res.json()

    def list_account(self, cust_id):
        """
        获取银行账户列表
        @param cust_id: 企业id
        @return: 返回值是一个json格式的数据,返回值data.records[0]，作为为saveAccount新增账户接口的传参
        """
        # 获取当前接口的初始化数据信息--从interface.yaml读取相应的信息
        interface = self.case_vars.interface_info[self.__class__.__name__][sys._getframe().f_code.co_name]
        interface['body']['custId'] = cust_id
        res = self.request(
            method=interface['method'],
            url=self.case_vars.domain['sp'] + interface['url'],
            json=interface['body'],
            headers=self.case_vars.interface_info['headers']['sp'],
            cookies=self.case_vars.get('sp_cookie'),  # 登录后的cookie
            verify=False)
        assert res.json()['message'] == "OK"
        assert res.json()['code'] == "200"
        return res.json()

    def get_cust_info(self, cust_id):
        """
        根据企业id获取企业名称
        @param client: 操作的端口类型，取值只能是‘agw’(内管端)或'sp'（客户端）
        @param custId: 企业id
        @return: 返回值data.custName 作为传参
        """
        # 获取当前接口的初始化数据信息--从interface.yaml读取相应的信息
        interface = self.case_vars.interface_info[self.__class__.__name__][sys._getframe().f_code.co_name]
        payload = interface['body']
        payload['custId'] = cust_id
        res = self.request(
            method=interface['method'],
            url=self.case_vars.domain['sp'] + interface['url'],
            params=payload,
            headers=self.case_vars.interface_info['headers']['sp'],
            cookies=self.case_vars.get('sp_cookie'),  # 登录后的cookie
            verify=False)
        assert res.json()['message'] == "OK"
        assert res.json()['code'] == "200"
        return res.json()['data']

    def save_account(self, cust_id):
        """
        新增账户
        @param client: 操作的端口类型，取值只能是‘agw’(内管端)或'sp'（客户端）
        @param custId: 企业id
        @param accountName: 账户名称，系统默认取当前企业名称，可编辑
        @param accountNo: 账户账号，由utiles.create_data.create_credit_card_number()自动生成
        @param :其他银行相关参数由page_bank()接口返回
        @return: 返回值是一个json格式的数据
        """
        # 获取当前接口的初始化数据信息--从interface.yaml读取相应的信息
        interface = self.case_vars.interface_info[self.__class__.__name__][sys._getframe().f_code.co_name]
        payload = interface['body']
        payload['custId'] = cust_id
        payload['accountName'] = self.get_cust_info(cust_id)['custName']
        payload['accountNo'] = CreateData().create_credit_card_number()
        bank_info = self.page_bank()['data']['records'][0]
        payload['bankCodeCn'] = "中国邮政储蓄银行"
        payload['bankCode'] = "PSBC"
        payload['bankLinkNo'] = "403127000014"
        payload['bankName'] = "中国邮政储蓄银行股份有限公司邯郸市创鑫支行"
        payload['bankNbr'] = "403"
        payload['cityCode'] = "130400"
        payload['bankProvinceName'] ="河北省"
        payload['bankProvinceCode'] = "130000"
        payload['bankCityName'] = "邯郸市"
        payload['bankCityCode'] = "130400"
        payload['bankBranchName'] = "中国邮政储蓄银行股份有限公司邯郸市创鑫支行"
        payload['bankBranchId'] = "403127000014"
        payload['bankCodeName'] = "中国邮政储蓄银行"
        payload['bankNo'] = "403127000014"
        payload['updateTime'] = "2023-03-22 05:38:52"
        res = self.request(
            method=interface['method'],
            url=self.case_vars.domain['sp'] + interface['url'],
            json=payload,
            headers=self.case_vars.interface_info['headers']['sp'],
            cookies=self.case_vars.get('sp_cookie'),  # 登录后的cookie
            verify=False)
        assert res.json()['message'] == "OK"
        assert res.json()['code'] == "200"
        return res.json()['data']['id']

    def payment_apply(self, account_id):
        """
        申请打款验证
        @param client: 操作的端口类型，取值只能是‘agw’(内管端)或'sp'（客户端）
        @return: 返回值是一个json格式的数据
        """
        # 获取当前接口的初始化数据信息--从interface.yaml读取相应的信息
        interface = self.case_vars.interface_info[self.__class__.__name__][sys._getframe().f_code.co_name]
        payload = interface['body']
        payload['id'] = account_id
        res = self.request(
            method=interface['method'],
            url=self.case_vars.domain['sp'] + interface['url'],
            params=payload,
            headers=self.case_vars.interface_info['headers']['sp'],
            cookies=self.case_vars.get('sp_cookie'),  # 登录后的cookie
            verify=False)
        assert res.json()['message'] == "OK"
        assert res.json()['code'] == "200"
        return res.json()

    def payment_result(self, account_id):
        """
        获取打款结果
        @param client: 操作的端口类型，取值只能是‘agw’(内管端)或'sp'（客户端）
        @return: 返回值是一个json格式的数据
        """
        # 获取当前接口的初始化数据信息--从interface.yaml读取相应的信息
        interface = self.case_vars.interface_info[self.__class__.__name__][sys._getframe().f_code.co_name]
        payload = interface['body']
        payload['id'] = account_id
        res = self.request(
            method=interface['method'],
            url=self.case_vars.domain['sp'] + interface['url'],
            params=payload,
            headers=self.case_vars.interface_info['headers']['sp'],
            cookies=self.case_vars.get('sp_cookie'),  # 登录后的cookie
            verify=False)
        assert res.json()['message'] == "OK"
        assert res.json()['code'] == "200"
        return res.json()

    def payment_confirm(self, account_id):
        """
        打款结果确认
        @param client: 操作的端口类型，取值只能是‘agw’(内管端)或'sp'（客户端）
        @return: 返回值是一个json格式的数据
        """
        # 获取当前接口的初始化数据信息--从interface.yaml读取相应的信息
        interface = self.case_vars.interface_info[self.__class__.__name__][sys._getframe().f_code.co_name]
        payload = interface['body']
        payload['id'] = account_id
        payload['amount'] = round(random.uniform(0.01, 0.99), 2)  # amount: 输入验证金额需要在0.01～0.99
        res = self.request(
            method=interface['method'],
            url=self.case_vars.domain['sp'] + interface['url'],
            params=payload,
            headers=self.case_vars.interface_info['headers']['sp'],
            cookies=self.case_vars.get('sp_cookie'),  # 登录后的cookie
            verify=False)
        assert res.json()['message'] == "OK"
        assert res.json()['code'] == "200"
        return res.json()

    def set_default_account(self, account_id):
        """
        设置为默认账户
        @param custId: 企业id
        @return: 返回值data.custName 作为传参
        """
        # 获取当前接口的初始化数据信息--从interface.yaml读取相应的信息
        interface = self.case_vars.interface_info[self.__class__.__name__][sys._getframe().f_code.co_name]
        payload = interface['body']
        payload['id'] = account_id
        res = self.request(
            method=interface['method'],
            url=self.case_vars.domain['sp'] + interface['url'],
            json=payload,
            headers=self.case_vars.interface_info['headers']['sp'],
            cookies=self.case_vars.get('sp_cookie'),  # 登录后的cookie
            verify=False)
        assert res.json()['message'] == "OK"
        assert res.json()['code'] == "200"
        return res.json()


if __name__ == '__main__':
    from fixtures.fixture_env_vars import Vars
    from services.gateway.login import LoginSp

    LoginSp(Vars).login()
    # PaymentConfirm(Vars).payment_apply('7055739612368470017')
    # PaymentConfirm(Vars).payment_result()
    # PaymentConfirm(Vars).payment_confirm()
    cust_id = '6051165455314004995'

    # a = PaymentConfirm(Vars).list_account(cust_id)
    # if 'data' not in str(a):
    #     account_id = PaymentConfirm(Vars).save_account(cust_id)
    #     PaymentConfirm(Vars).payment_apply(account_id)
    #     PaymentConfirm(Vars).payment_result(account_id)
    #     PaymentConfirm(Vars).payment_confirm(account_id)
    #     PaymentConfirm(Vars).set_default_account(account_id)
    # else:
    #     for i in range(len(a['data'])):
    #         if '初始化' in str(a['data'][i]['authState']):
    #             print('待验证账户：%s' % (a['data'][i]['accountName']))
    #             account_id = a['data'][i]['id']
    #             PaymentConfirm(Vars).payment_apply(account_id)
    #             PaymentConfirm(Vars).payment_result(account_id)
    #             PaymentConfirm(Vars).payment_confirm(account_id)
    #         elif '成功' in str(a['data'][i]['authState']):
    #             print('已验证账户：%s' % (a['data'][i]['accountName']))
    #             pass
    #         else:
    #             print("字段返回错误")
    a = PaymentConfirm(Vars).save_account(cust_id)
    print(a)
