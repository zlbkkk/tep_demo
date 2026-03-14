# -*- coding: utf-8 -*-
"""
@Time    : 2025/4/5 10:48
@Author  : huangliyu
@Email   : huangliyu@linklogis.com
@Team  : 产融平台
@project ：TestFbp
"""
import os
import sys

project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if project_root not in sys.path:
    sys.path.insert(0, project_root)
import requests
from fixture.login.business_common import BusinessCommon, business
from fixture.login.file_handle import update_config_data
from fixture.login.log import logger
from fixture.login.fixture_env_vars import Vars, db_fbp, db_sys, refresh_all


def update_headers_version():
    """更新请求头中的版本号"""
    # 获取租户信息
    version = business.getTenantSetting()
    headers = business.case_vars.req_headers
    for i in ('agw', 'sp'):
        if headers[i]["appversion"] != version:
            update_config_data('configs/env_vars.yaml', key_path=f'headers.{i}.appversion', value=version)
            refresh_all()
        else:
            logger.warning(f'{i}当前已配置最新版本号【{version}】，跳过更新')


def update_sp_domains(tenant_name):
    """使用租户信息更新各环境下的SP域名"""
    # 环境到租户域名字段的映射
    ENV_MAPPING = {
        'qa': 'sit_domain',
        'qa2': 'sit_domain',
        'uat': 'uat_domain',
        'dev2': 'dev_domain',
        'dev': 'dev_domain',
        'qa-yace': 'sit_domain',
    }
    # 获取租户信息
    tenant_info = business.get_tenant_info_by_name(tenant_name)
    # 处理对应环境域名
    current_env = business.case_vars.env
    domain_key = ENV_MAPPING[current_env]
    new_sp_domain = tenant_info[domain_key]
    # 更新SP服务的URL
    if new_sp_domain == business.case_vars.domain_sp:
        logger.warning(f'当前已配置租户【{tenant_name}】的客户端域名:{new_sp_domain}，跳过更新')
    else:
        update_config_data('configs/env_vars.yaml', key_path=f'{current_env}.domain.sp', value=new_sp_domain)

        db_tenant_code = business.case_vars.get("db_tenant_code")
        headers = business.case_vars.req_headers
        if headers["sp"]["Dbtenantcode"] != db_tenant_code:
            update_config_data('configs/env_vars.yaml', key_path=f'headers.sp.Dbtenantcode',
                               value=db_tenant_code)
        else:
            logger.warning(f'客户端当前已配置所属租户的Dbtenantcode【{db_tenant_code}】，跳过更新')
        logger.info(f'************重新初始化环境变量信息************')
        # 刷新所有全局环境变量
        refresh_all()
        logger.info(f"************重新初始化的客户端url为：{Vars.case_vars.domain['sp']}************")


def require_update(func):
    """装饰器确保在login前执行租户更新"""

    def wrapper(self, *args, **kwargs):
        # 从参数中提取 dbtenantName 和 client
        # 获取函数的参数签名
        import inspect
        sig = inspect.signature(func)
        bound_args = sig.bind(self, *args, **kwargs)
        bound_args.apply_defaults()
        dbtenantName = bound_args.arguments.get('dbtenantName')
        client = bound_args.arguments.get('client', 'agw')  # 默认值为 'agw'
        if client == "pc":
            update_sp_domains(tenant_name=dbtenantName)
        update_headers_version()
        # 调用原始方法
        return func(self, *args, **kwargs)

    return wrapper


class LoginAgw(BusinessCommon):

    def __get_encrypt_type(self):
        """获取密码加密方式"""
        res = requests.post(
            url=self.case_vars.domain_agw + "/sys-web/user/getEncryptType",
            headers={"Clienttype": "AGW"},
            verify=False)
        if res.status_code == 200:
            self.case_vars.put('encrypt_type', res.json()['data'])
        else:
            logger.error(f"获取加密方式接口请求出错了，请检查!\n响应状态码为:{res.status_code}\n响应结果为:{res.text}")

    def __get_login_public_key(self, username):
        """获取登录加密公钥"""
        res = self.request(method='post',
                           url=self.case_vars.domain_sso + "/sso-web/code/getLoginPublicKey",
                           # headers={"Clienttype": "AGW"},
                           json={"loginName": username, "sysChannel": "scpr-pplatform-agw"},
                           verify=False)
        if res.status_code == 200:
            self.case_vars.put('public_login_key_agw', res.json()['data'])
            self.case_vars.put('publickeyserialno', res.headers['publickeyserialno'])
            return res.json()
        else:
            logger.error(f"获取登录公钥接口请求出错了，请检查!\n响应状态码为:{res.status_code}\n响应结果为:{res.text}")

    def __get_public_key(self):
        """获取密码加密公钥"""
        res = self.request(method='post',
                           url=self.case_vars.domain_agw + "/sys-web/user/getPublicKey",
                           headers={"Clienttype": "AGW"},
                           verify=False)
        if res.status_code == 200:
            self.case_vars.put('public_key_agw', res.json()['data'])
            return res.json()
        else:
            logger.error(f"获取公钥接口请求出错了，请检查!\n响应状态码为:{res.status_code}\n响应结果为:{res.text}")

    def __get_first_validate(self):
        """获取行为验证码"""
        res = self.request(method='post',
                           url=self.case_vars.domain_agw + "/sso-web/code/firstValidate",
                           # headers={"Clienttype": "AGW"},
                           json={"appId": "wec_easy_pc", "riskType": 1},
                           verify=False)
        if res.status_code == 200:
            self.case_vars.put('challenge', res.json()['data']["challenge"])
            return res.json()
        else:
            logger.error(f"获取行为验证码出错了，请检查!\n响应状态码为:{res.status_code}\n响应结果为:{res.text}")

    def __get_image_code(self, client, dbtenanant):
        """获取图片验证码"""
        payload = {"sysChannel": "scpr-pplatform-agw"}
        if client == "pc":
            sql1 = f"select lt.sso_tenant_chanel FROM lowcode_pplatform.tenant_setting_config lt WHERE lt.name='{dbtenanant}'"
            sso_tenant_chanel = db_fbp.execute_sql(sql1)[0][0]
            payload["sysChannel"] = sso_tenant_chanel
        res = self.request(method='post',
                           url=self.case_vars.domain_agw + "/sso-web/code/captchaImage",
                           json=payload,
                           verify=False)
        if res.status_code == 200:
            self.case_vars.put(f'Imageserialno_{client}', res.headers['Imageserialno'])
        return res.headers['Imageserialno']
        # else:
        #     logger.error(f"获取行为验证码出错了，请检查!\n响应状态码为:{res.status_code}\n响应结果为:{res.text}")

    def __init_pwd(self, sysChannel, user_name, pwd='Aa@123456'):
        # 对初始化的密码加密
        __url = self.case_vars.domain_sso + "/sso-web/opera/forgetPasswd"
        payload = {"encrypt": False,
                   "loginName": user_name,
                   "password": pwd,
                   "confirmPassword": pwd,
                   "phoneCode": "123456",
                   "sysChannel": sysChannel,
                   "publicKeySerialNo": self.case_vars.get('publickeyserialno')}

        response = self.request(
            method='post',
            url=__url,
            json=payload,
            verify=False)
        res = response.json()
        print(f"forgetPasswd接口返回的结果是{res}")
        assert res['code'] == '200' or res['code'] == '20905'
        return pwd

    def sendVerifyCode(self, username, sysChannel, dbtenantcode, scenesType="resetpassword"):
        """发送验证码"""
        __url = self.case_vars.domain_sp + "/sys-web/user/sendVerifyCode"
        payload = {"businessId": username,
                   "scenesType": scenesType,
                   "businessType": sysChannel}
        res = self.request(method='post',
                           url=__url,
                           headers={"dbtenantcode": dbtenantcode},
                           json=payload,
                           verify=False)

        return res.json()

    @require_update
    def login(self, dbtenantName, username, password, client="agw"):
        """client固定传agw（内管端登录）或pc(客户端登录)"""
        global sso_tenant_chanel
        __url = self.case_vars.domain_sso + "/sso-web/doLogin"
        self.__get_login_public_key(username)
        if client != "agw":
            # 查询数据库的租户信息
            sql1 = f"select lt.sso_tenant_chanel,lt.db_tenant_code FROM lowcode_pplatform.tenant_setting_config lt WHERE lt.name='{dbtenantName}'"
            tenant_result = db_fbp.execute_sql(sql1)
            sso_tenant_chanel = tenant_result[0][0]
            db_tenant_code = tenant_result[0][1]
            # 查询sys库，判断用户是否首次登录，如果是需要重置密码后登录
            sql2 = f"SELECT ss.cas_version FROM lls_sys.sys_user ss WHERE user_name='{username}' AND tenant_code='{db_tenant_code}'"
            sys_result = db_sys.execute_sql(sql2)[0][0]
            if sys_result == 0 or sys_result == 1:  # cas_version=0表示新用户首次登录，需要重置密码,简易认证的企业默认为1也需要重置密码
                logger.warning(f"*************用户首次登录，初始化密码为：{password}  *************")
                self.sendVerifyCode(username=username, sysChannel=sso_tenant_chanel, dbtenantcode=db_tenant_code,
                                    scenesType="resetpassword")
                self.__init_pwd(sysChannel=sso_tenant_chanel, user_name=username, pwd=password)
            else:
                logger.warning(f"*************用户已有密码，直接登录*************")
        # 获取行为验证码
        # self.__get_first_validate()
        # 获取图形验证码
        self.__get_image_code(client, dbtenantName)
        # self.__get_captcha_code()
        # self.__get_public_key()
        # self.__get_encrypt_type()
        self.__get_login_public_key(username)
        if 'hrlyit' in __url:
            imgCode = "09959"
        else:
            imgCode = "1234"
        payload = {
            "encrypt": False,
            "ifRemember": False,
            "imageSerialNo": self.case_vars.get(f'Imageserialno_{client}'),
            "imgCode": imgCode,
            "loginName": username,
            "password": password,
            "publicKeySerialNo": self.case_vars.get('publickeyserialno'),
            "validate": "707eee6322de11741c0144cfefa1dda8",
            "sysChannel": "scpr-pplatform-agw"  # 内管端登录
        }
        if client == "pc":
            payload["sysChannel"] = sso_tenant_chanel
        response = self.request(
            method='post',
            url=__url,
            json=payload,
            verify=False)
        res = response.json()
        assert res['code'] == '200'
        if response.status_code == 200 and res['code'] == '200':
            # 使用put_persistent方法确保cookie在配置更新后仍然可用
            if hasattr(self, 'put_persistent'):
                self.put_persistent(f'{client}_cookie', f'lls_sso_sessionid={response.cookies.get("lls_sso_sessionid")}')
                self.put_persistent(f'{client}_session', f'Secure;SESSION={response.cookies.get("SESSION")}')
            else:
                self.case_vars.put(f'{client}_cookie', f'lls_sso_sessionid={response.cookies.get("lls_sso_sessionid")}')
                self.case_vars.put(f'{client}_session', f'Secure;SESSION={response.cookies.get("SESSION")}')
            logger.warning(f'获取的cookie为:lls_sso_sessionid={response.cookies.get("lls_sso_sessionid")}')
            return response.cookies
        else:
            logger.error(f"内管登录请求出错了，请检查!\n响应状态码为:{response.status_code}\n响应结果为:{response.text}")
            return None



login = LoginAgw(Vars)

if __name__ == '__main__':
    # res1 = login.login(client="pc", dbtenantName='深天马', username="15196228109", password="Aa@123456")  # qa客户端
    res1 = login.login(client="pc", dbtenantName='联易融自营租户', username="18680674921", password="1")  # qa客户端
    print(res1)
    # res2 = login.login(client="pc", username="18902345566", password="Aa@123456")   # uat客户端
    # res2 = login.login(client="agw", dbtenantName='联易融自营租户', username="zhoulubin", password="131539Zlb!")
    # logger.info(LoginAgw(Vars).case_vars.get('pc_cookie'))
    # logger.info(LoginAgw(Vars).case_vars.get('agw_cookie'))
    # res2 = login.test()
    # print(res2)
    # LoginSp(Vars).login()
    # LoginSp(Vars).register()
    # loginSp.login()
