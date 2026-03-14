# -*- coding: utf-8 -*-
"""
@Time  ： 2025/4/15 10:44
@Auth  ： huangliyu
@Email :huangliyu@linklogis.com
@Team  : 产融平台
@project ：TestFbp
"""
import sys
from fixtures.base_fixtrue import BaseRequest
from fixtures.fixture_env_vars import Vars
from services.cust.cust_manage import custAgw


class MediaFileTree(BaseRequest):
    def list_file_tree(self, client, model_code, busiKeyEncrypt=None,busi_key=None):
        """
        获取对应业务类型的影像树信息
        @param client:
        @param model_code: 影像树模型分类，取值只能是以下值：MA005（企业信息影像树）
        @param busi_key:
        @return: 返回对应影像模型的catgId信息
        """
        interface = self.case_vars.interface_info[self.__class__.__name__][sys._getframe().f_code.co_name]
        payload=interface['body']
        payload['modelCode'] = model_code
        payload['sysCode'] = 'OPT_SYSTEM'
        header = self.case_vars.req_headers[client]
        header['Cookie'] = self.case_vars.get(client + '_cookie')  # 请求头带上登录后的cookie
        # if busi_key is not None:
        payload['busiKey'] = busi_key
            # payload['busiKeyEncrypt'] = self.case_vars.get('cust_id_encrypt')
        payload['busiKeyEncrypt'] = busiKeyEncrypt
        res = self.request(
            method=interface['method'],
            url=self.case_vars.domain[client] + interface['url'],
            params=payload,
            headers=header,
            verify=False)
        assert res.json()['code'] == '200'
        assert res.json()['message'] == 'OK'
        catgId = {}
        for i in res.json()['data']:
            for j in i["children"]:
                if "children" in j:
                    for one in j["children"]:
                        k = one["catgId"]
                        v = one["catgName"]
                        catgId[v] = k
                else:
                    v = j["catgId"]
                    k = j["catgName"]
                    catgId[k] = v
        return catgId

media = MediaFileTree(Vars)
if __name__ == '__main__':
    from fixtures.fixture_env_vars import Vars
    from services.gateway.login_fbp import LoginAgw

    # 内管端影像树调试
    LoginAgw(Vars).login(client="agw",dbtenantName='联易融自营租户', username="huangliyu2", password="Aa@123457")
    custAgw.generateIds()
    # cust_id = '6' + data.create_random_num(18)
    # author_id = '6' + data.create_random_num(18)
    cust_id = custAgw.case_vars.get("cust_id")
    author_id = custAgw.case_vars.get("author_id")
    busiKeyEncrypt = custAgw.case_vars.get("cust_id_encrypt")
    media_tree = MediaFileTree(Vars).list_file_tree(client='agw', model_code='MA001', busi_key=cust_id, busiKeyEncrypt=busiKeyEncrypt)

    print(f'**************获取的影像信息为：\r\n{media_tree}')
    # # 客户端影像树调试
    # LoginSp(Vars).login('sp', '13600000006', 'Aa@123456')
    # media_tree= MediaFileTree(Vars).list_file_tree('sp', model_code='MG001')
    # print(f'**************获取的影像信息为：\r\n{media_tree}')
