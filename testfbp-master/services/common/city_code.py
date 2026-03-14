#!/usr/bin/python
# encoding=utf-8
""" 
@File : city_code.py
@Time : 2023/4/17 10:22
@Author : huangliyu
@Email : huangliyu@linklogis.com
@Team : 标品产品质量管理团队
@project ：MultiSTD
"""
import random
import sys
from tep.client import BaseRequest


class GetCityCode(BaseRequest):
    def query_province_code(self, client):
        """
        获取省代码公共方法，不需要传参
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
        assert res.json()['message'] == "OK"
        assert res.json()['code'] == "200"
        return res.json()

    def query_city_code(self, client):
        """
        获取city code 和 city name代码公共方法
        @param parentCode: 省代码，从query_province_code接口响应获取
        @return: 返回值是一个json格式的数据
        """
        parentCode = random.choice(self.query_province_code(client)['data']['aglist'])['code']
        interface = self.case_vars.interface_info[self.__class__.__name__][sys._getframe().f_code.co_name]
        payload = interface['body']
        payload['parentCode'] = parentCode
        res = self.request(
            method=interface['method'],
            url=self.case_vars.domain[client] + interface['url'],
            params=payload,
            headers=self.case_vars.interface_info['headers'][client],
            cookies=self.case_vars.get(client + '_cookie'),  # 登录后的cookie
            verify=False)
        assert res.json()['message'] == "OK"
        assert res.json()['code'] == "200"
        return res.json()['data'][0]['id']


if __name__ == '__main__':
    from fixtures.fixture_env_vars import get_env_vars
    from services.gateway.login import LoginAgw, LoginSp


    class Vars:
        case_vars = get_env_vars()
        pass


    # 内管端调试
    # LoginAgw(Vars).login('agw')
    # # GetCityCode(Vars).query_province_code('agw')
    # GetCityCode(Vars).query_city_code('agw', '140000')
    # # 供应商端调试
    LoginSp(Vars).login('sp')
    # GetCityCode(Vars).query_province_code('sp')
    GetCityCode(Vars).query_city_code('sp')
