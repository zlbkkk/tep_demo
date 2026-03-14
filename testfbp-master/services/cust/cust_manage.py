# -*- coding: utf-8 -*-
"""
@Time  ： 2023/3/21 15:39
@Auth  ： huangliyu
@Email :huangliyu@linklogis.com
@Team  : 标品产品开发团队
@project ：multiSTD
"""

import sys
import traceback
from urllib.parse import quote

from requests import RequestException
from fixtures.fixture_env_vars import Vars
import datetime
from services.common.business_common import BusinessCommon, business
from utils.public import process_data
from utils.log import logger


create_time = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')


class CustAgw(BusinessCommon):

    def get_all_product_by_cust_type(self, tenantCode, companyType):
        __url = self.case_vars.domain['agw'] + '/app-web/tenantProduct/allProductByCustType'
        headers = {
            **self.case_vars.req_headers['agw'],
            "Cookie": self.case_vars.get('agw_cookie'),
        }
        res = self.request(
            method='post',
            url=__url,
            params={
                "tenantCode": tenantCode,
                "companyType": companyType
            },
            headers=headers,
            verify=False).json()
        assert res['message'] == "OK"
        assert res['code'] == "200"
        return res["data"]

    def countData(self, **kwargs):
        __url = self.case_vars.domain[
                    'agw'] + '/metadata/bo/data/cust_company_info/1970429051592753154/view/cust_company_info_agw_page_lst/countData'
        headers = {
            **self.case_vars.req_headers['agw'],
            "Cookie": self.case_vars.get('agw_cookie'),
        }
        payload = {
            "refreshTable": False,
            "formQueryOption": False,
            "pageLoading": True,
            "pageRow": [],
            "agreed": False,
            "dataInited": False,
            "dataChangeSourceKey": None,
            "urlCount": 0,
            "verificationCodeTips": {
                "status": "",
                "text": ""
            },
            "name": kwargs.get("nameKeyword", "产融压测造数企业"),
            "custBuildStatus": "INIT",
            "queryCondition": {
                "name": kwargs.get("nameKeyword", "产融压测造数企业"),
                "custBuildStatus": kwargs.get("custBuildStatus", None)
            }
        }
        res = self.request(
            method='post',
            url=__url,
            json=payload,
            headers=headers,
            verify=False).json()
        assert res['message'] == "OK"
        assert res['code'] == "200"
        return res["data"]

    def page(self, **kwargs):
        __url = self.case_vars.domain[
                    'agw'] + '/metadata/bo/data/cust_company_info/1970429051592753154/view/cust_company_info_agw_page_lst/page'
        headers = {
            **self.case_vars.req_headers['agw'],
            "Cookie": self.case_vars.get('agw_cookie'),
        }
        payload = {
            "current": kwargs.get("page", 1),
            "size": kwargs.get("size", 10),
            "desc": [
                "updateTime"
            ],
            "queryCondition": {
                "name": kwargs.get("nameKeyword", "产融压测造数企业"),
                "custBuildStatus": kwargs.get("custBuildStatus", None)
            }
        }
        res = self.request(
            method='post',
            url=__url,
            json=payload,
            headers=headers,
            verify=False).json()
        assert res['message'] == "OK"
        assert res['code'] == "200"
        return res["data"]

    def get_finance_org_flag(self, financeOrgName):
        global financeOrgFlag
        __url = self.case_vars.domain['agw'] + '/cust-web/custInfo/getAllBankHead'
        headers = {
            **self.case_vars.req_headers['agw'],
            "Cookie": self.case_vars.get('agw_cookie'),
        }
        res = self.request(
            method='post',
            url=__url,
            json={},
            headers=headers,
            verify=False).json()
        assert res['message'] == "OK"
        assert res['code'] == "200"
        banks_list = res["data"]
        for bank in banks_list:
            if bank["bankCodeCn"] == financeOrgName:
                financeOrgFlag = bank["bankCode"]
                logger.info(f"查询到的金融机构身份标识为【{financeOrgFlag}】")
                break
        else:
            logger.error(f"金融机构身份标识【{financeOrgName}】在系统中不存在，请检查")
            financeOrgFlag = None

        return financeOrgFlag

    def submit_cust_info(self, Dbtenantcode: str, payload: dict = None, max_retries: int = 1) -> dict:
        """
        提交用户信息

        Args:
            Dbtenantcode: 租户代码
            payload: 请求体数据，默认为空字典
            max_retries: 最大重试次数，默认为3

        Returns:
            返回解析后的JSON响应数据

        Raises:
            RequestException: 当请求失败且达到最大重试次数时抛出
            ValueError: 当响应不符合预期时抛出
        """
        # 初始化payload
        payload = payload or {}

        # 获取接口配置信息
        interface_name = self.__class__.__name__
        method_name = sys._getframe().f_code.co_name
        interface = self.case_vars.interface_info[interface_name][method_name]

        # 构造请求URL和headers
        url = self.case_vars.domain['agw'] + interface['url']
        headers = {
            **self.case_vars.req_headers['agw'],
            "Cookie": self.case_vars.get('agw_cookie'),
            "Dbtenantcode": Dbtenantcode
        }

        # 重试逻辑
        last_exception = None
        for attempt in range(1, max_retries + 1):
            try:
                # 发送请求
                response = self.request(
                    method=interface['method'],
                    url=url,
                    json=payload,
                    headers=headers,
                    verify=False
                )
                res = response.json()
                if res['code'] != "200":
                    error_msg = (f"响应码错误: 期望200，实际{res['code']}，"
                                 f"响应内容: {res}")
                    logger.error(error_msg)
                    raise ValueError(error_msg)
                # 验证响应
                if response.status_code == 504:
                    raise TimeoutError("504 Gateway Timeout")
                response_data = response.json()

                return response_data

            except (TimeoutError, RequestException, ValueError) as e:
                last_exception = e
                logger.warning(f"请求失败 (尝试 {attempt}/{max_retries}): {str(e)}")

        # 所有重试都失败后的处理
        logger.error(f"达到最大重试次数({max_retries})，操作失败")
        raise RequestException(f"提交用户信息失败: {str(last_exception)}") from last_exception

    def ocr(self, filePath, type):
        interface = self.case_vars.interface_info[self.__class__.__name__][sys._getframe().f_code.co_name]
        __url = self.case_vars.domain['agw'] + interface['url']
        payload = interface['body']
        payload['filePath'] = filePath
        payload['type'] = type
        res = self.request(
            method=interface['method'],
            url=__url,
            json=payload,
            headers={
                'Cookie': self.case_vars.get('agw_cookie'),
                "Clienttype": "AGW"
            },
            verify=False)
        assert res.json()['message'] == "OK"
        assert res.json()['code'] == "200"
        return res.json()

    def fomat_chinese_to_pinyin(self, ch_text):
        interface = self.case_vars.interface_info[self.__class__.__name__][sys._getframe().f_code.co_name]
        __url = self.case_vars.domain['agw'] + interface['url']
        payload = interface['body']
        payload['chinese'] = ch_text
        res = self.request(
            method=interface['method'],
            url=__url,
            json=payload,
            headers={
                'Cookie': self.case_vars.get('agw_cookie'),
                "Clienttype": "AGW"
            },
            verify=False)
        assert res.json()['message'] == "OK"
        assert res.json()['code'] == "200"
        return res.json()

    def get_operation_list(self):
        interface = self.case_vars.interface_info[self.__class__.__name__][sys._getframe().f_code.co_name]
        __url = self.case_vars.domain['agw'] + interface['url']
        payload = interface['body']
        res = self.request(
            method=interface['method'],
            url=__url,
            json=payload,
            headers={
                'Cookie': self.case_vars.get('agw_cookie'),
                "Clienttype": "AGW"
            },
            verify=False).json()
        assert res['message'] == "OK"
        assert res['code'] == "200"
        return res["data"]

    def generateIds(self, size=3):

        __url = self.case_vars.domain['agw'] + '/metadata/bo/tool/generateIds'
        payload = {"size": size,
                   # "sizeEncrypt":"88d51e45f3958a9a73aa028355d849dfb786529da8e2657594bd992ac2dd9938"
                   }
        response = self.request(
            method='get',
            url=__url,
            params=payload,
            headers={
                'Cookie': self.case_vars.get('agw_cookie'),
                "Clienttype": "AGW"
            },
            verify=False)
        res = response.json()
        assert res['message'] == "OK"
        assert res['code'] == 200
        self.case_vars.put('id', res['data'])
        self.case_vars.put('sign_id', res['signData'])
        return res


class CustSp(BusinessCommon):
    def checkLogin(self):
        """
        检查登录状态并获取authcode
        
        ⚠️ 多线程安全：创建headers字典副本，避免修改共享配置
        """
        __url = self.case_vars.domain['sso'] + "/sso-web/checkLogin"
        # ⚠️ 关键修复：创建字典副本，避免修改共享的req_headers配置
        myheaders = dict(self.case_vars.req_headers['sp'])
        myheaders["Cookie"] = self.case_vars.get('sp_cookie')
        response = self.request(
            method="post",
            url=__url,
            json={},
            headers=myheaders,
            verify=False)
        res = response.json()
        assert res['code'] == '200'
        assert res['message'] == 'OK'
        authcode = res["data"]
        self.case_vars.put('authcode', authcode)
        return authcode

    def getCurrentUser(self):
        __url = self.case_vars.domain['sp'] + "/sys-web/userInfo/getCurrentUser"
        myheaders = self.case_vars.req_headers['sp']
        myheaders["Cookie"] = self.case_vars.get('sp_cookie')
        myheaders["authcode"] = self.case_vars.get('authcode')
        response = self.request(
            method="post",
            url=__url,
            headers=myheaders,
            verify=False)
        res = response.json()
        assert res['code'] == '200'
        assert res['message'] == 'OK'
        return res['data']

    def getCurrentCustList(self):
        __url = self.case_vars.domain['sp'] + "/sys-web/user/getCurrentCustList"
        myheaders = self.case_vars.req_headers['sp']
        myheaders["Cookie"] = self.case_vars.get('sp_cookie')
        myheaders["authcode"] = self.case_vars.get('authcode')
        response = self.request(
            method="post",
            url=__url,
            headers=myheaders,
            verify=False)
        res = response.json()
        assert res['code'] == '200'
        assert res['message'] == 'OK'
        return res

    def init(self):
        """
        初始化，获取init_cookie
        
        ⚠️ 多线程安全：使用局部变量，避免使用全局变量
        ⚠️ 关键修复：确保每个线程读取和写入的都是自己的数据
        """
        # ⚠️ 关键修复：在方法开始时立即获取sp_cookie，确保是当前线程的
        # 避免在方法执行过程中被其他线程修改
        current_sp_cookie = self.case_vars.get('sp_cookie')
        if not current_sp_cookie:
            raise ValueError("未找到sp_cookie，请先登录")
        
        # 1. 检查登录状态并获取authcode
        self.checkLogin()
        
        # ⚠️ 关键修复：再次获取authcode，确保是当前线程的
        current_authcode = self.case_vars.get('authcode')
        if not current_authcode:
            raise ValueError("未找到authcode，checkLogin失败")
        
        # 2. 构建请求头（创建字典副本，避免修改共享字典）
        url = self.case_vars.domain['sp'] + "/sys-web/user/init"
        headers = dict(self.case_vars.req_headers['sp'])
        headers.update({
            "Cookie": current_sp_cookie,  # 使用局部变量，确保是当前线程的
            "authcode": current_authcode,  # 使用局部变量，确保是当前线程的
            "Dbtenantcode": self.case_vars.get('db_tenant_code')
        })
        
        # 3. 发送请求
        response = self.request(method="post", url=url, json={}, headers=headers, verify=False)
        res = response.json()
        assert res['code'] == '200' and res['message'] == 'OK'
        
        # 4. 处理cookies：立即提取所有cookie值，避免多线程并发时相互覆盖
        # ⚠️ 关键修复：response.cookies是RequestsCookieJar对象，在多线程环境下可能不安全
        # 立即将所有cookie转换为字符串并存储到局部变量，确保线程安全
        cookies_list = []
        key_cookies = {}  # 存储关键cookie值：{name: value}
        
        # 定义需要提取的关键cookie名称
        key_cookie_names = {'fbpccid', 'fbpcccode', 'dbtenantCode', 'fbpcctype', 'fbpccname'}
        
        # ⚠️ 关键修复：立即将response.cookies转换为列表，避免在遍历过程中被修改
        # 使用list()强制立即计算所有cookie，确保在多线程环境下安全
        cookies_snapshot = list(response.cookies)
        
        # ⚠️ 关键修复：一次遍历完成所有操作，但使用快照确保线程安全
        for cookie in cookies_snapshot:
            # ⚠️ 关键修复：立即转换为字符串，确保值复制而不是引用
            # 在循环内部立即转换，避免cookie对象被其他线程修改
            cookie_name = str(cookie.name) if cookie.name else ""
            cookie_value = str(cookie.value) if cookie.value else ""
            
            # ⚠️ 关键修复：立即构建cookie字符串并添加到列表，避免引用问题
            if cookie_value:
                cookie_item = f"{cookie_name}={cookie_value}"
                cookies_list.append(cookie_item)
            else:
                cookies_list.append(cookie_name)
            
            # ⚠️ 关键修复：立即提取关键cookie值到局部变量（值复制，不是引用）
            # 使用字符串值，确保不会受到response.cookies后续变化的影响
            if cookie_name in key_cookie_names and cookie_value:
                key_cookies[cookie_name] = cookie_value  # 存储字符串值，不是cookie对象
        
        # ⚠️ 关键修复：使用局部变量current_sp_cookie，确保是当前线程的
        # 添加sp_cookie
        if current_sp_cookie:
            cookies_list.append(current_sp_cookie)
        
        # 构建最终的cookie字符串
        final_cookie = ";".join(cookies_list)
        
        # ⚠️ 关键验证：确保final_cookie中包含当前线程的sp_cookie
        if current_sp_cookie not in final_cookie:
            raise ValueError(
                f"final_cookie中不包含当前线程的sp_cookie，可能存在数据错乱。"
                f"sp_cookie: {current_sp_cookie[:50]}..., "
                f"final_cookie: {final_cookie[:100]}..."
            )
        
        # 5. 存储关键cookie值到case_vars（线程本地存储，自动线程安全）
        for cookie_name, cookie_value in key_cookies.items():
            if cookie_value:
                self.case_vars.put(cookie_name, f'{cookie_name}={cookie_value}')
        
        # 6. 存储最终的cookie字符串
        self.case_vars.put('init_cookie', final_cookie)
        
        return res, final_cookie

    def changeCompany(self, companyId, companyName, companyType):
        __url = self.case_vars.domain['sp'] + "/sys-web/user/changeCompany"
        # ⚠️ 关键修复：创建字典副本，避免修改共享的req_headers配置
        myheaders = dict(self.case_vars.req_headers['sp'])
        myheaders["Cookie"] = self.case_vars.get('sp_cookie')
        myheaders["authcode"] = self.case_vars.get('authcode')
        payload = {"companyId": companyId,
                   "companyType": companyType,
                   "companyName": companyName}
        response = self.request(
            method="post",
            url=__url,
            json=payload,
            headers=myheaders,
            verify=False)
        res = response.json()
        assert res['code'] == '200'
        assert res['message'] == 'OK'
        final_cookie = self.case_vars.get('dbtenantCode') + ";" + self.case_vars.get(
            'sp_cookie') + f";fbpccid={companyId};" + f"fbpcctype={companyType};" + f"fbpccname={quote(companyName)}"
        self.case_vars.put('init_cookie', f'{final_cookie}')
        return res

    def canInputProjectCode(self):
        __url = self.case_vars.domain['sp'] + "/cust-web/project/rel/canInputProjectCode"
        myheaders = self.case_vars.req_headers['sp']
        myheaders["Cookie"] = self.case_vars.get('init_cookie')
        myheaders["authcode"] = self.case_vars.get('authcode')
        response = self.request(
            method="post",
            url=__url,
            headers=myheaders,
            verify=False)
        res = response.json()
        assert res['code'] == '200'
        assert res['message'] == 'OK'
        return res

    def checkNeedCrossTenantSync(self):
        __url = self.case_vars.domain['sp'] + "/cust-web/custInfo/checkNeedCrossTenantSync"
        myheaders = self.case_vars.req_headers['sp']
        myheaders["Cookie"] = self.case_vars.get('init_cookie')
        myheaders["authcode"] = self.case_vars.get('authcode')
        response = self.request(
            method="post",
            url=__url,
            headers=myheaders,
            verify=False)
        res = response.json()
        assert res['code'] == '200'
        assert res['message'] == 'OK'
        return res

    def checkBuild(self):
        __url = self.case_vars.domain['sp'] + "/cust-web/custInfo/checkBuild"
        myheaders = self.case_vars.req_headers['sp']
        myheaders["Cookie"] = self.case_vars.get('init_cookie')
        myheaders["authcode"] = self.case_vars.get('authcode')
        response = self.request(
            method="post",
            url=__url,
            json={},
            headers=myheaders,
            verify=False)
        res = response.json()
        assert res['code'] == '200'
        assert res['message'] == 'OK'
        return res

    def needMiniAuth(self):
        __url = self.case_vars.domain['sp'] + "/cust-web/custInfo/needMiniAuth"
        myheaders = self.case_vars.req_headers['sp']
        myheaders["Cookie"] = self.case_vars.get('init_cookie')
        myheaders["authcode"] = self.case_vars.get('authcode')
        response = self.request(
            method="post",
            url=__url,
            headers=myheaders,
            verify=False)
        res = response.json()
        assert res['code'] == '200'
        assert res['message'] == 'OK'
        return res

    def isLogin(self):
        __url = self.case_vars.domain['sp'] + "/sys-web/user/isLogin"
        myheaders = self.case_vars.req_headers['sp']
        myheaders["Cookie"] = self.case_vars.get('sp_cookie')
        myheaders["authcode"] = self.case_vars.get('authcode')
        response = self.request(
            method="post",
            url=__url,
            json={},
            headers=myheaders,
            verify=False)
        res = response.json()
        assert res['code'] == '200'
        assert res['message'] == 'OK'
        return res

    def get_token(self, companyId, companyType):
        # self.checkLogin()
        # self.init()
        # self.canInputProjectCode()
        # self.checkNeedCrossTenantSync()
        # self.checkBuild()
        # self.needMiniAuth()
        # self.isGetDbTenantCode()
        __url = self.case_vars.domain['sp'] + "/cust-web/oper/get/token"
        payload = {"companyId": companyId,
                   "companyType": companyType,
                   }
        myheaders = self.case_vars.req_headers['sp']
        myheaders["Cookie"] = self.case_vars.get('sp_cookie')
        myheaders["Dbtenantcode"] = self.case_vars.get('Dbtenantcode')
        response = self.request(
            method="get",
            url=__url,
            params=payload,
            headers=myheaders,
            verify=False)
        res = response.json()
        assert res['code'] == '200'
        assert res['message'] == 'OK'
        self.case_vars.put('pc_token', f'{res["data"]}')
        return res

    def confirmRead(self, companyId):
        """确认CFCA协议"""
        __url = self.case_vars.domain['sp'] + "/doc-web/contractSignInfo/confirmRead"
        payload = {"businessId": companyId,
                   "businessType": "cust_company_info",
                   "serviceKey": "CFCA_Auth",
                   "system": companyId}

        myheaders = self.case_vars.req_headers['sp']
        myheaders["Cookie"] = self.case_vars.get('sp_cookie')
        myheaders["Dbtenantcode"] = self.case_vars.get('Dbtenantcode')
        response = self.request(
            method="post",
            url=__url,
            json=payload,
            headers=myheaders,
            verify=False)
        res = response.json()
        assert res['code'] == '200'
        assert res['message'] == 'OK'
        return res

    def previewDownload(self, companyId):
        """确认CFCA协议"""
        __url = self.case_vars.domain['sp'] + "/doc-web/contractSignInfo/previewDownload"
        payload = {"businessId": companyId,
                   "businessType": "cust_company_info",
                   "serviceKey": "CFCA_Auth",
                   "isDownload": False}

        myheaders = self.case_vars.req_headers['sp']
        myheaders["Cookie"] = self.case_vars.get('sp_cookie')
        myheaders["Dbtenantcode"] = self.case_vars.get('Dbtenantcode')
        response = self.request(
            method="get",
            url=__url,
            params=payload,
            headers=myheaders,
            verify=False)
        res = response.json()
        assert res['code'] == '200'
        assert res['message'] == 'OK'
        return res


class CustOPS(BusinessCommon):
    def index_company_info(self):
        __url = self.case_vars.domain['ops'] + "/operation-platform-web/external/cust/mp/index"
        params = {"clientType": "PC",
                  "token": self.case_vars.get('pc_token'),
                  }
        myheaders = {"Cookie": self.case_vars.get('sp_cookie')}
        response = self.request(
            method="post",
            url=__url,
            params=params,
            headers=myheaders,
            verify=False)
        res = response.json()
        assert res['code'] == '200'
        assert res['message'] == '成功'
        company_info = process_data(data=res["data"], replace_str="dictParam")
        self.case_vars.put('custEnterpriseDO', company_info["custEnterpriseDO"])
        self.case_vars.put('isHeadCompany', company_info["custEnterpriseDO"]["isHeadCompany"])
        self.case_vars.put('custEnterpriseUserDO', company_info["custEnterpriseUserDO"])
        self.case_vars.put('corpStatus', company_info["custCorpStatusDOList"])
        self.case_vars.put('authModel', company_info["custEnterpriseUserDO"]["authModel"])

        return company_info

    def checkHeadCompany(self):
        __url = self.case_vars.domain['ops'] + "/operation-platform-web/external/cust/mp/checkHeadCompany"
        params = {"isHeadCompany": self.case_vars.get('isHeadCompany'),
                  "token": self.case_vars.get('pc_token'),
                  }
        myheaders = {"Cookie": self.case_vars.get('sp_cookie')}
        response = self.request(
            method="post",
            url=__url,
            params=params,
            headers=myheaders,
            verify=False)
        res = response.json()
        assert res['code'] == '200'
        assert res['message'] == 'OK'
        # if isHeadCompany==Y:
        #     assert res['message'] == 'OK'
        # return company_info

    def update_head_company(self, isHeadCompany):
        __url = self.case_vars.domain['ops'] + "/operation-platform-web/external/cust/mp/updateIsHeadCompany"

        payload = {"isHeadCompany": isHeadCompany,
                   "token": self.case_vars.get('pc_token')
                   }
        myheaders = self.case_vars.req_headers['sp']
        myheaders["Cookie"] = self.case_vars.get('sp_cookie')
        response = self.request(
            method="post",
            url=__url,
            params=payload,
            headers=myheaders,
            verify=False)
        res = response.json()
        assert res['code'] == '200'
        assert res['message'] == '成功'
        return res["data"]

    def update_company_info(self, corp_status_id, taskDefKey):
        """客户端确认企业信息
        为总公司，taskDefKey传值
        第一步：上传企业信息，info
        第二步：添加收款账户，account
        第三步：确认被授权人，info
        第四步：被授权人人脸识别
        第五步：签署授权书
        非总公司，taskDefKey传值
        第一步：录入总公司，info
        第二步：录入分公司，info
        第三步：添加收款账户，account
        第四步：确认被授权人，info
        第五步：被授权人人脸识别
        第六步：签署授权书
        """
        __url = self.case_vars.domain['ops'] + "/operation-platform-web/external/cust/mp/update"
        custEnterpriseDO = self.case_vars.get('custEnterpriseDO')
        custEnterpriseUserDO = self.case_vars.get('custEnterpriseUserDO')
        payload = {"client": "PC",
                   "corpStatus": {"id": corp_status_id},
                   "custEnterpriseDO": custEnterpriseDO,
                   "custEnterpriseUserDO": custEnterpriseUserDO,
                   "taskDefKey": taskDefKey
                   }
        myheaders = self.case_vars.req_headers['sp']
        myheaders["Cookie"] = self.case_vars.get('sp_cookie')
        response = self.request(
            method="post",
            url=__url,
            params={"token": self.case_vars.get('pc_token')},
            json=payload,
            headers=myheaders,
            verify=False)
        res = response.json()
        assert res['code'] == '200' or res['code'] == '10200'
        assert res['message'] == '成功' or res['message'] == "该节点已处理完成，请刷新页面"
        return res

    def success(self, corp_status_id):
        """确认企业信息"""
        __url = self.case_vars.domain['ops'] + "/operation-platform-web/external/cust/mp/corp/success"
        params = {"token": self.case_vars.get('pc_token')}
        payload = {"corpStatus": {"id": corp_status_id}}
        myheaders = self.case_vars.req_headers['sp']
        myheaders["Cookie"] = self.case_vars.get('sp_cookie')
        response = self.request(
            method="post",
            url=__url,
            params=params,
            json=payload,
            headers=myheaders,
            verify=False)
        res = response.json()
        assert res['code'] == '200'
        return res

    def commitConfirmInfo(self, corp_status_id):
        """提交人脸识别结果"""
        __url = self.case_vars.domain['ops'] + "/operation-platform-web/external/cust/mp/commitConfirmInfo"
        params = {"token": self.case_vars.get('pc_token')}
        payload = {"checkStatus": "CUST_CHECK_PASS",
                   "corpStatus": {"id": corp_status_id},
                   "custEnterpriseUserDO": {"authModel": self.case_vars.get('authModel')}}
        myheaders = self.case_vars.req_headers['sp']
        myheaders["Cookie"] = self.case_vars.get('sp_cookie')
        response = self.request(
            method="post",
            url=__url,
            params=params,
            json=payload,
            headers=myheaders,
            verify=False)
        res = response.json()
        assert res['code'] == '200'
        return res

    def get_auth_type(self, corpId, name=None):
        __url = self.case_vars.domain['ops'] + "/operation-platform-web/external/cust/mp/getAuthType"
        identify_style = self.case_vars.get('identify_style')
        if name is None:
            if identify_style == "INVITE_AGW":
                name = "auth"
            elif identify_style == "INVITE":
                name = "user"
        else:
            name = name
        payload = {"name": name,
                   "corpId": corpId,
                   "token": self.case_vars.get('pc_token')
                   }
        myheaders = self.case_vars.req_headers['sp']
        myheaders["Cookie"] = self.case_vars.get('sp_cookie')
        response = self.request(
            method="post",
            url=__url,
            params=payload,
            headers=myheaders,
            verify=False)
        res = response.json()
        assert res['code'] == '200'
        assert res['message'] == '成功'
        return res

    def getAndSaveFaceVerifyResultNew(self, businessKey):
        __url = self.case_vars.domain[
                    'ops'] + "/operation-platform-web/external/verify/custFaceVerify/getAndSaveFaceVerifyResultNew"
        payload = {"businessKey": businessKey}
        myheaders = self.case_vars.req_headers['sp']
        myheaders["Cookie"] = f"token={self.case_vars.get('pc_token')}"
        response = self.request(
            method="post",
            url=__url,
            params=payload,
            headers=myheaders,
            verify=False)
        res = response.json()
        assert res['code'] == '200'
        assert res['message'] == '成功'
        return res

    def getAuthVerifyList(self):
        __url = self.case_vars.domain['ops'] + "/operation-platform-web/external/cust/auth/getAuthVerifyList"
        payload = {"token": self.case_vars.get('pc_token')}
        myheaders = self.case_vars.req_headers['sp']
        myheaders["Cookie"] = self.case_vars.get('sp_cookie')
        response = self.request(
            method="post",
            url=__url,
            params=payload,
            headers=myheaders,
            verify=False)
        res = response.json()
        assert res['code'] == '200'
        assert res['message'] == '成功'
        return res

    def updateAuthModel(self, authModel, corpId):
        __url = self.case_vars.domain['ops'] + "/operation-platform-web/external/cust/mp/updateAuthModel"
        params = {"token": self.case_vars.get('pc_token'),
                  "authModel": authModel,
                  "corpId": corpId
                  }
        myheaders = self.case_vars.req_headers['sp']
        myheaders["Cookie"] = self.case_vars.get('sp_cookie')
        response = self.request(
            method="post",
            url=__url,
            params=params,
            headers=myheaders,
            verify=False)
        res = response.json()
        assert res['code'] == '200'
        assert res['message'] == '成功'
        return res

    def preViewAuthFileList(self):
        __url = self.case_vars.domain['ops'] + "/operation-platform-web/external/cust/auth/preViewAuthFileList"
        params = {"token": self.case_vars.get('pc_token'),
                  "clientType": "PC",
                  }
        myheaders = self.case_vars.req_headers['sp']
        myheaders["Cookie"] = self.case_vars.get('sp_cookie')
        response = self.request(
            method="GET",
            url=__url,
            params=params,
            headers=myheaders,
            verify=False)
        res = response.json()
        assert res['code'] == '200'
        assert res['message'] == '成功'
        files = res["data"]
        return files

    def updateRead(self, fileName, corpStatusId):
        """fileName需传url后的值"""
        __url = self.case_vars.domain['ops'] + "/operation-platform-web/external/cust/auth/updateRead"
        params = {"token": self.case_vars.get('pc_token'),
                  "fileName": fileName,
                  "corpStatusId": corpStatusId
                  }
        myheaders = self.case_vars.req_headers['sp']
        myheaders["Cookie"] = self.case_vars.get('sp_cookie')
        response = self.request(
            method="post",
            url=__url,
            params=params,
            headers=myheaders,
            verify=False)
        res = response.json()
        assert res['code'] == '200'
        assert res['message'] == '成功'
        return res

    def updateLegalPersonVerifyType(self, verifyType):

        __url = self.case_vars.domain['ops'] + "/operation-platform-web/external/cust/mp/updateLegalPersonVerifyType"
        params = {"token": self.case_vars.get('pc_token'),
                  "verifyType": verifyType
                  }
        myheaders = self.case_vars.req_headers['sp']
        myheaders["Cookie"] = self.case_vars.get('sp_cookie')
        response = self.request(
            method="post",
            url=__url,
            params=params,
            headers=myheaders,
            verify=False)
        res = response.json()
        assert res['code'] == '200'
        assert res['message'] == '成功'
        return res

    def phoneSendCode(self):

        __url = self.case_vars.domain['ops'] + "/operation-platform-web/external/cust/mp/phoneSendCode"
        params = {"token": self.case_vars.get('pc_token'),
                  }
        myheaders = self.case_vars.req_headers['sp']
        myheaders["Cookie"] = self.case_vars.get('sp_cookie')
        response = self.request(
            method="post",
            url=__url,
            params=params,
            headers=myheaders,
            verify=False)
        res = response.json()
        assert res['code'] == '200'
        assert res['message'] == '成功'
        return res

    def phoneSendCodeCheck(self):

        __url = self.case_vars.domain['ops'] + "/operation-platform-web/external/cust/mp/phoneSendCodeCheck"
        params = {"token": self.case_vars.get('pc_token'),
                  "code": "123456"
                  }
        myheaders = self.case_vars.req_headers['sp']
        myheaders["Cookie"] = self.case_vars.get('sp_cookie')
        response = self.request(
            method="post",
            url=__url,
            params=params,
            headers=myheaders,
            verify=False)
        res = response.json()
        assert res['code'] == '200'
        assert res['message'] == '成功'
        return res


custAgw = CustAgw(Vars)
custSp = CustSp(Vars)
custOPS = CustOPS(Vars)

if __name__ == '__main__':
    from services.gateway.login_fbp import login
    from services.cust.cust_add import cust_confirm

    # login.login(client="agw", dbtenantName="联易融自营租户", username="huangliyu2", password="Aa@123457")
    # companyTypes = ["FINANCE"]
    # companyTypes = ["CORE"]
    # companyTypes = ["PROJECT_COMPANY"]
    companyTypes = ["SUPPLIER"]
    # companyTypes = ["DEALER"]
    # custAgw.get_finance_org_flag(financeOrgName="中国农业银行123")
    isHeadCompany = 'Y'
    dbtenantName = '联易融自营租户'
    company_name = "产融造数企业20250929135022113"
    login.login(client="pc", dbtenantName=dbtenantName, username="15137858800", password="Aa@123456")
    cust_info = business.get_company_info(company_name=company_name, tenant_name=dbtenantName)
    companyId = cust_info[0]
    print(companyId)
    # current_user = custSp.getCurrentUser()
    # current_company_id = current_user['companyId']
    # if companyId != current_company_id:
    #     custSp.changeCompany(companyId=companyId, companyName=company_name, companyType=companyTypes[0])
    #     logger.info(f"******************切换企业后查询当前企业信息******************")
    #     custSp.getCurrentUser()
    # else:
    #     logger.info(f"当前登录企业和建档企业一致，无需切换企业")

    # cust_confirm(companyId=companyId, companyType=companyTypes, isHeadCompany=isHeadCompany, authModel="on_auth",
    #              legal_verify_type="LEGAL_FACE_MISS")
