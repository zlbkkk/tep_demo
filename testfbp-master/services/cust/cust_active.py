#!/usr/bin/python
# encoding=utf-8

"""
# @File    : cust_active.py
# @Time    : 2023/5/6-18:56
# @Author  : wangxianglian
# @Email  : wangxianglian@linklogis.com
# @Team    : 质量管理团队
# @Project : MultiSTD
"""
import sys
from time import sleep

from loguru import logger
from tep.client import BaseRequest
from fixtures.fixture_env_vars import Vars, db
from services.gateway.login import loginSp


class ActiveCust(BaseRequest):
    # def create_cfca_contracts(self):
    #     """
    #     建档激活生成cfca合同协议
    #     """
    #     # 获取当前接口的初始化数据信息，从interface_info.yaml读取
    #     interface = self.case_vars.interface_info[self.__class__.__name__][sys._getframe().f_code.co_name]
    #     __url = self.case_vars.domain['sp'] + interface['url']
    #     res = self.request(
    #         method=interface['method'],
    #         url=__url,
    #         json={},
    #         headers=self.case_vars.interface_info['headers']['sp'],
    #         cookies=self.case_vars.get('sp_cookie'),
    #         verify=False)
    #     assert res.json()['message'] == "OK"
    #     assert res.json()['code'] == "200"
    #     self.case_vars.put('cfca_contracts', res.json()['data'])
    #     return res.json()
    #
    # def sign_cfca_contracts(self):
    #     """
    #     建档激活签署cfca协议
    #     """
    #     # 获取当前接口的初始化数据信息，从interface_info.yaml读取
    #     interface = self.case_vars.interface_info[self.__class__.__name__][sys._getframe().f_code.co_name]
    #     __url = self.case_vars.domain['sp'] + interface['url']
    #     self.create_cfca_contracts()
    #     res = self.request(
    #         method=interface['method'],
    #         url=__url,
    #         json=self.case_vars.get('cfca_contracts'),
    #         headers=self.case_vars.interface_info['headers']['sp'],
    #         cookies=self.case_vars.get('sp_cookie'),
    #         verify=False)
    #     assert res.json()['message'] == "OK"
    #     assert res.json()['code'] == "200"
    #     return res.json()
    def create_contracts(self, contract_type):

        """
        contract_type:只能传值cfca(cfca协议)、active（电子债权凭证产品及服务协议）
        建档激活生成合同协议
        """
        # 获取当前接口的初始化数据信息，从interface_info.yaml读取
        interface = self.case_vars.interface_info[self.__class__.__name__][sys._getframe().f_code.co_name]
        __url = self.case_vars.domain['sp'] + interface[contract_type]['url']
        res = self.request(
            method=interface['method'],
            url=__url,
            json={},
            headers=self.case_vars.interface_info['headers']['sp'],
            cookies=self.case_vars.get('sp_cookie'),
            verify=False)
        assert res.json()['message'] == "OK"
        assert res.json()['code'] == "200"
        self.case_vars.put(f'{contract_type}+_contracts', res.json()['data'])
        return res.json()

    def sign_contracts(self,contract_type):
        """
        contract_type:只能传值cfca(cfca协议)、active（电子债权凭证产品及服务协议）
        建档激活签署协议
        """
        # 获取当前接口的初始化数据信息，从interface_info.yaml读取
        interface = self.case_vars.interface_info[self.__class__.__name__][sys._getframe().f_code.co_name]
        __url = self.case_vars.domain['sp'] + interface[contract_type]['url']
        self.create_contracts(contract_type)
        res = self.request(
            method=interface['method'],
            url=__url,
            json=self.case_vars.get(f'{contract_type}+_contracts'),
            headers=self.case_vars.interface_info['headers']['sp'],
            cookies=self.case_vars.get('sp_cookie'),
            verify=False)
        assert res.json()['message'] == "OK"
        assert res.json()['code'] == "200"
        return res.json()

    def off_line_active(self,contract_type):
        """
        建档线下激活
        """
        # 获取当前接口的初始化数据信息，从interface_info.yaml读取
        interface = self.case_vars.interface_info[self.__class__.__name__][sys._getframe().f_code.co_name]
        __url = self.case_vars.domain['sp'] + interface['url']
        # self.create_contracts(contract_type)
        res = self.request(
            method=interface['method'],
            url=__url,
            # json=self.case_vars.get(f'{contract_type}+contracts'),
            headers=self.case_vars.interface_info['headers']['sp'],
            cookies=self.case_vars.get('sp_cookie'),
            verify=False)
        assert res.json()['message'] == "OK"
        assert res.json()['code'] == "200"
        return res.json()

    def active(self, build_type, cust_name, auth_user_phone, sign_mode="ON_LINE", ):
        if build_type == '内管开户':
            loginSp.login(username=auth_user_phone)
        elif build_type in ['客户开户', '自主注册']:
            loginSp.login(username=auth_user_phone, password='Aa@123456')
        if sign_mode == "ON_LINE":
            logger.info("******线上签署-激活账号-签署CFCA协议******")
            self.sign_contracts(contract_type='cfca')
            logger.info("******线上签署-激活账号-签署电子债权凭证产品及服务协议******")
            self.sign_contracts(contract_type='active')
            sleep(0.2)
        elif sign_mode == "OFF_LINE" and build_type == '内管开户':
            logger.info("******线下签署-激活账号******")
            self.off_line_active(contract_type='cfca')
        elif sign_mode == "OFF_LINE" and build_type in ['客户开户', '自主注册']:
            logger.info("客户开户且未开通CA，无需签署激活协议")
        sql2 = f"select status,cust_build_status from acflow_business_common.cust_company_info where cust_name ='{cust_name}'"
        res2 = db.execute_sql(sql2)
        assert res2[0][0] == '02'
        assert res2[0][1] == 'build_success'  # 开户成功


Active = ActiveCust(Vars)
if __name__ == '__main__':
    loginSp.login(username='15370842185', password='Aa@123456')
    sign_mode = 'OFF_LINE'
    cust_name = '重庆市市辖区昂歌信息传媒有限公司auto'
    auth_user_phone = '15370842185'
    Active.active('内管开户',cust_name=cust_name, auth_user_phone=auth_user_phone, sign_mode=sign_mode)

    # Active.create_contracts(contract_type='active')
