# -*- coding: utf-8 -*-
"""
@Time  ： 2025/4/2 15:20
@Auth  ： huangliyu
@Email :huangliyu@linklogis.com
@Team  : 产融平台
@project ：Fbp
"""


import requests




class AmsLogin:
    def __init__(self):
        # 获取验证码
        self.get_captcha = "https://sso-web.qhhrly.cn/sso-web/code/captchaImage"
        # 登录接口
        self.login_url = "https://sso-web.qhhrly.cn/sso-web/doLogin"
        # 默认验证码
        self.imgCode = '123456'
        self.Imageserialno = ""
        self.headers = {}

    def get_headers(self, username, password, sysChannel):
        res = requests.post(url=self.get_captcha,
                            json={'loginName': '',
                                  'sysChannel': sysChannel})
        self.Imageserialno = res.headers['Imageserialno']
        res = requests.post(url=self.login_url,
                            json={'encrypt': 'false',
                                  'ifRemember': 'false',
                                  'imageSerialNo': self.Imageserialno,
                                  'imgCode': self.imgCode,
                                  'loginName': username,
                                  'password': password,
                                  'publicKeySerialNo': "1398936501814956032",
                                  'sysChannel': sysChannel})
        # self.headers = {"Cookie": res.headers['Set-Cookie'].split(';')[0]}
        # return self.headers
        return res.cookies

    def get_h5_headers(self, username, password):
        res = requests.post(url=self.login_url,
                            json={'encrypt': 'false',
                                  'ifRemember': 'false',
                                  'imgCode': '',
                                  'loginName': username,
                                  'password': password,
                                  'sysChannel': "ams_supplier_mp"})
        self.headers = {"Cookie": res.headers['Set-Cookie'].split(';')[0]}
        return self.headers

    def get_Proj_headers(self, username, password):
        res = requests.post(url=self.get_captcha,
                            json={'loginName': '',
                                  'sysChannel': "ams_proj_pc"})
        self.Imageserialno = res.headers['Imageserialno']
        res = requests.post(url=self.login_url,
                            json={'encrypt': 'false',
                                  'ifRemember': 'false',
                                  'imageSerialNo': self.Imageserialno,
                                  'imgCode': self.imgCode,
                                  'loginName': username,
                                  'password': password,
                                  'publicKeySerialNo': "1431158889352663040",
                                  'sysChannel': "ams_proj_pc"})
        self.headers = {"Cookie": res.headers['Set-Cookie'].split(';')[0]}
        return self.headers

    def get_corp_headers(self, username, password):
        res = requests.post(url=self.get_captcha,
                            json={'loginName': '',
                                  'sysChannel': "ams_supplier_pc"})
        self.Imageserialno = res.headers['Imageserialno']
        res = requests.post(url=self.login_url,
                            json={'encrypt': 'false',
                                  'ifRemember': 'false',
                                  'imageSerialNo': self.Imageserialno,
                                  'imgCode': self.imgCode,
                                  'loginName': username,
                                  'password': password,
                                  'publicKeySerialNo': "1433337917211807744",
                                  'sysChannel': "ams_supplier_pc"})
        self.headers = {"Cookie": res.headers['Set-Cookie'].split(';')[0]}
        # print(self.headers)
        return self.headers


if __name__ == "__main__":
    login = AmsLogin()
    res = login.get_headers(username='huangliyu', password='Aa@123457', sysChannel='ams_inner')
    print(res)
