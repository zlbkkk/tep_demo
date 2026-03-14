# -*- coding: utf-8 -*-
"""
@Time  ： 2025/06/16 11:32
@Auth  ： huangliyu
@Email :huangliyu@linklogis.com
@Team  : 产融平台
@project ：Fbp
"""

from fixture.login.base_fixtrue import BaseRequest
from fixture.login.fixture_env_vars import db_fbp, Vars
from fixture.login.log import logger


class BusinessCommon(BaseRequest):

    def get_tenant_info_by_project(self, projectName):
        sql1 = f"SELECT id,db_tenant_code,product_id,platform_product_code FROM lowcode_pplatform.tenant_project ltp WHERE ltp.name='{projectName}'"
        sql_data = db_fbp.execute_sql(sql1)
        project_id = sql_data[0][0]
        db_tenant_code = sql_data[0][1]
        product_id = sql_data[0][2]
        platform_product_code = sql_data[0][3]
        tenant_info = {
            "project_id": project_id,
            "db_tenant_code": db_tenant_code,
            "product_id": product_id,
            "platform_product_code": platform_product_code
        }
        self.case_vars.put("tenant_info", tenant_info)
        self.case_vars.put("db_tenant_code", db_tenant_code)
        return tenant_info

    def get_tenant_info_by_name(self, tenant_name):
        sql1 = f"select lt.sso_tenant_chanel,lt.db_tenant_code,lt.dev_domain,lt.sit_domain,lt.uat_domain FROM lowcode_pplatform.tenant_setting_config lt WHERE lt.name='{tenant_name}'"
        logger.info(f"租户名称为：{tenant_name}")
        tenant_result = db_fbp.execute_sql(sql1)
        logger.info(f"查找的租户信息为：{tenant_result}")
        sso_tenant_chanel = tenant_result[0][0]
        db_tenant_code = tenant_result[0][1]
        dev_domain = tenant_result[0][2]
        sit_domain = tenant_result[0][3]
        uat_domain = tenant_result[0][4]
        tenant_info = {
            "sso_tenant_chanel": sso_tenant_chanel,
            "db_tenant_code": db_tenant_code,
            "dev_domain": dev_domain,
            "sit_domain": sit_domain,
            "uat_domain": uat_domain,
        }
        self.case_vars.put("dev_domain", uat_domain)
        self.case_vars.put("sit_domain", uat_domain)
        self.case_vars.put("uat_domain", uat_domain)
        self.case_vars.put("db_tenant_code", db_tenant_code)
        return tenant_info

    def get_company_info(self, company_name, tenant_name):
        """获取查询cust_company_info"""
        try:
            sql1 = f"select lt.db_tenant_code FROM lowcode_pplatform.tenant_setting_config lt WHERE lt.name='{tenant_name}'"
            db_tenant_code = db_fbp.execute_sql(sql1)[0][0]
            sql2 = f"SELECT id, code,cust_build_status,identify_style FROM lowcode_pplatform.cust_company_info WHERE name = '{company_name}' and db_tenant_code = '{db_tenant_code}'"
            company_info = db_fbp.execute_sql(sql2)[0]
            company_id = company_info[0]
            company_code = company_info[1]
            cust_build_status = company_info[2]
            identify_style = company_info[3]
            logger.info(f"company_info匹配到数据:{company_info}")
            sql2 = f"SELECT role_type FROM lowcode_pplatform.cust_role_info WHERE ref_cust_company_info = '{company_info[1]}'"
            company_role_info = db_fbp.execute_sql(sql2)
            logger.info(f"company_role_info匹配到数据:{company_role_info}")
            self.case_vars.put("db_tenant_code", db_tenant_code)
            self.case_vars.put("company_info", company_info)
            self.case_vars.put("company_id", company_id)
            self.case_vars.put("company_code", company_code)
            self.case_vars.put("company_role_info", company_role_info)
            self.case_vars.put("cust_build_status", cust_build_status)
            self.case_vars.put("identify_style", identify_style)
            return company_info
        except IndexError as e:
            logger.error(f"未匹配到数据:{e}")

    def getTenantSetting(self):
        __url = self.case_vars.domain['agw'] + "/sys-web/tenant/getTenantSetting"
        response = self.request(
            method="post",
            url=__url,
            headers={"Clienttype": "AGW"},
            json={},
            verify=False)
        res = response.json()
        assert res['code'] == '200'
        assert res['message'] == 'OK'
        return res["data"]["version"]

    def isGetDbTenantCode(self):
        __url = self.case_vars.domain['sp'] + "/sys-web/user/isGetDbTenantCode"
        response = self.request(
            method="post",
            url=__url,
            json={},
            verify=False)
        res = response.json()
        assert res['code'] == '200'
        assert res['message'] == 'OK'
        Dbtenantcode = res['data']
        self.case_vars.put('Dbtenantcode', Dbtenantcode)
        return Dbtenantcode


business = BusinessCommon(Vars)
if __name__ == '__main__':
    # from services.gateway.login import LoginAgw, loginSp
    #
    # res = business.get_tenant_info_by_name('LN1')
    # print(res)
    # business.getTenantSetting()
    business.isGetDbTenantCode()
    # business.get_company_info(company_name='多角色测试用', tenant_name='湖北联投')
