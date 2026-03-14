# -*- coding: utf-8 -*-
"""
@Time  ： 2025/5/30 14:06
@Auth  ： huangliyu
@Email :huangliyu@linklogis.com
@Team  : 产融平台
@project ：Fbp
"""
import json
import uuid

from fixtures.base_fixtrue import BaseRequest
from fixtures.fixture_env_vars import Vars


class Clearing(BaseRequest):
    def withdrawal(self, payload):
        """
        冻结接口
        """
        # 获取当前接口的初始化数据信息，从interface_info.yaml读取
        __url = self.case_vars.domain['sp'] + '/clearing-web//bocom/withdrawal/withdrawal'
        payload["serialNumber"] = uuid.uuid4().__str__()
        res = self.request(
            method='post',
            url=__url,
            json=payload,
            headers={'Cookie': self.case_vars.get('pc_cookie'),
                     "Appcode": "8b14698cb8ca4320b440689dd174b8f5",
                     "Clienttype": "ACCOUNT_PRODUCT",
                     "Projectcode": "75bd8802dd474f15b72b0fddb26b6fb7",
                     "Tenantcode": "DEFAULT_TENANT_CODE",
                     "authCode": "251137001465856020_00e662fa6ffd487394d86a8062ced773",
                     "x-auth-user":"%7B%22userId%22:%221925113700836843522%22,%22userName%22:%2218902345763%22,%22realName%22:%22%E6%9D%8E%E6%98%8A%22,%22companyId%22:%221925112955435692034%22,%22companyCode%22:%225c03b7749d5d4867a694a8be20db06fe%22,%22companyName%22:%22%E4%BA%A4e%E4%BF%9D%E6%B8%85%E5%88%86%E6%B5%8B%E8%AF%95%E6%A0%B8%E5%BF%83%22,%22companyType%22:%22CORE%22,%22clientType%22:%22ACCOUNT_PRODUCT%22,%22token%22:%221925113700146585602_1748588211742%22,%22id%22:%221925113700836843522%22%7D"
                     },
            verify=False)
        assert res.json()['data']['msg'] == "成功"
        assert res.json()['data']['code'] == "200"
        return payload


clearing = Clearing(Vars)
if __name__ == '__main__':
    from services.gateway.login_fbp import login

    login.login(client="pc", dbtenanantName="讯易链通用", username="18902345763", password="1")
    payload = {"serialNumber": "7c2e16e4-5ca8-4b8e-8387-ac32d414574b", "mshpCustId": "PT15688000006779",
               "rgsnBookId": "31006907901320976153932095437", "rgsnBookAcctNme": "交e保清分测试核心",
               "bindAcctNo": "559870987907097", "bindAcctNoAcctNme": "交e保清分测试核心", "bindAcctBankNo": "103304362104",
               "bindAcctOthrBankFlg": "1", "plfmBsnId": "31020250142", "withdrawalAmount": "5",
               "scenesType": "CLEAR_WITHDRAWAL_AUTH", "indentifyWay": "PHONE", "indentifyChannel": "18902345763",
               "verifyCode": "123456", "feeCalculated": True, "lastCalculatedWithdrawalAmount": 5}
    clearing.withdrawal(payload=payload)
