# -*- coding: utf-8 -*-
"""
@Time  ： 2025/9/5 15:04
@Auth  ： huangliyu
@Email :huangliyu@linklogis.com
@Team  : 产融平台
@project ：Fbp
"""
from services.common.business_common import BusinessCommon


class GrourMembers(BusinessCommon):
    def pageTodo(self):
        __url = self.case_vars.domain['sp'] + "/notice-web/notice/pageTodo"
        myheaders = self.case_vars.req_headers['sp']
        myheaders["Cookie"] = self.case_vars.get('pc_cookie')
        response = self.request(
            method="post",
            url=__url,
            json={"current": 1, "size": 50,
                  "queryCondition": {"noticeStatus": "0", "system": "pplatform", "productAppId": "pplatform"}},
            headers=myheaders,
            verify=False)
        res = response.json()
        assert res['code'] == '200'
        assert res['message'] == 'OK'
        return res["data"]["records"]

    def reject(self, groupId):
        __url = self.case_vars.domain['sp'] + "/cust-web/custGroupLicense/reject"
        myheaders = self.case_vars.req_headers['sp']
        myheaders["Cookie"] = self.case_vars.get('pc_cookie')
        response = self.request(
            method="post",
            url=__url,
            params={"groupId": groupId},
            headers=myheaders,
            verify=False)
        res = response.json()
        assert res['code'] == '200'
        assert res['message'] == 'OK'
        return res["data"]["records"]
