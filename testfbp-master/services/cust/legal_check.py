#!/usr/bin/python
# encoding=utf-8
""" 
@File : legal_check.py
@Time : 2023/5/5 16:16
@Author : liuna
@Email : liuna@linklogis.com
@Team : 标品产品质量管理团队
@project ：MultiSTD
"""
import sys
from tep.client import BaseRequest

import datetime

from utils.create_data import CreateData

data = CreateData()
create_time = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')


class LegalCheck(BaseRequest):
    def judge_need_checkCode(self, cust_id):
        """
        判断是否需要法人验证
         @param custId: 企业id
        """
        # 获取当前接口的初始化数据信息，从interface_info.yaml读取
        interface = self.case_vars.interface_info[self.__class__.__name__][sys._getframe().f_code.co_name]
        __url = self.case_vars.domain['sp'] + interface['url']
        interface['body']['custId'] = cust_id
        res = self.request(
            method=interface['method'],
            url=__url,
            json=interface['body'],
            headers=self.case_vars.interface_info['headers']['sp'],
            cookies=self.case_vars.get('sp_cookie'),
            verify=False)
        assert res.json()['message'] == "OK"
        assert res.json()['code'] == "200"
        return res.json()

    def send_to_legal(self):
        """
        给法人发送验证码
        """
        # 获取当前接口的初始化数据信息，从interface_info.yaml读取
        interface = self.case_vars.interface_info[self.__class__.__name__][sys._getframe().f_code.co_name]
        __url = self.case_vars.domain['sp'] + interface['url']
        res = self.request(
            method=interface['method'],
            url=__url,
            json=interface['body'],
            headers=self.case_vars.interface_info['headers']['sp'],
            cookies=self.case_vars.get('sp_cookie'),
            verify=False)
        assert res.json()['message'] == "OK"
        assert res.json()['code'] == "200"
        return res.json()

    def check_indentify_code(self, legal_phone):
        """
        校验验证码准确
        @param legalPhone: 法人手机号

        """
        # 获取当前接口的初始化数据信息，从interface_info.yaml读取
        interface = self.case_vars.interface_info[self.__class__.__name__][sys._getframe().f_code.co_name]
        interface['body']['indentifyChannel'] = legal_phone
        # 使用万能验证码
        interface['body']['indentifyCode'] = interface['body']['validateCodeField']['indentifyCode'] = '123456'
        __url = self.case_vars.domain['sp'] + interface['url']
        res = self.request(
            method=interface['method'],
            url=__url,
            json=interface['body'],
            headers=self.case_vars.interface_info['headers']['sp'],
            cookies=self.case_vars.get('sp_cookie'),
            verify=False)
        assert res.json()['message'] == "OK"
        assert res.json()['code'] == "200"
        return res.json()


if __name__ == '__main__':
    from fixtures.fixture_env_vars import Vars
    from services.gateway.login import LoginSp


    cust_id = '3976107996764592736'
    LoginSp(Vars).login()
    a = LegalCheck(Vars).judge_need_checkCode(cust_id)
    if a['data']['needLegalCheck'] == 'yes':  # 需要法人验证
        LegalCheck(Vars).send_to_legal()
        LegalCheck(Vars).check_indentify_code('13389146665')
    else:
        print('不需要法人验证')
