import sys
import os
project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if project_root not in sys.path:
    sys.path.insert(0, project_root)
from fixtures.fixture_env_vars import db_fbp, db_sys
from services.common.business_common import business
from services.cust.xyl_deletedata import delete_company_org
from utils.file_handle import read_config_data
from utils.log import logger


class FBPDelete:
    def __init__(self, company_name, tenant_name, mobile=None):
        business.get_company_info(company_name=company_name, tenant_name=tenant_name)
        company_info = business.case_vars.get("company_info")
        company_id = company_info[0]
        company_code = company_info[1]
        self.company_id = company_id
        self.company_code = company_code
        self.tenant_code = business.case_vars.get("db_tenant_code")
        self.mobile = mobile

    def delete_cust_company_info(self):
        """删除企业信息及关联表，根据企业名称和租户数据隔离标识确定要删除的企业"""
        # 构建删除 SQL
        sql = f"DELETE FROM lowcode_pplatform.cust_company_info WHERE id = '{self.company_id}'"
        res = db_fbp.execute_sql(sql)
        logger.info("成功删除产融cust_company_info表的数据")
        return res

    def delete_cust_role_info(self):
        """删除关联企业角色关联关系"""
        sql = f"DELETE FROM lowcode_pplatform.cust_role_info WHERE ref_cust_company_info = '{self.company_code}'"
        res = db_fbp.execute_sql(sql)
        logger.info("成功删除产融cust_role_info表的数据")
        return res

    def delete_cust_person_info(self):
        """删除关联企业用户关联关系"""
        sql = f"DELETE FROM lowcode_pplatform.cust_person_info WHERE ref_cust_company_info = '{self.company_code}'"
        res = db_fbp.execute_sql(sql)
        logger.info("成功删除产融cust_person_info表的数据")
        return res

    def delete_cust_project_rel(self):
        """删除关联企业项目关联信息"""
        sql = f"DELETE FROM lowcode_pplatform.cust_project_rel WHERE ref_cust_project_rel_cust_company_info = '{self.company_code}'"
        res = db_fbp.execute_sql(sql)
        logger.info("成功删除产融cust_project_rel表的数据")
        return res

    def delete_sys_cust_user_rel(self):
        """删除用户权限中心用户关联关系信息"""
        sql = f"DELETE FROM lls_sys.sys_cust_user_rel where cust_id = '{self.company_id}'"
        res = db_sys.execute_sql(sql)
        logger.info("成功删除用户权限sys_cust_user_rel表的数据")
        return res

    def delete_sys_user(self):
        """删除用户权限中心用户数据，同一租户下被授权人手机号关联多个企业时勿删"""
        try:
            sql = f"DELETE FROM lls_sys.sys_user where mobile = '{self.mobile}' AND tenant_code = '{self.tenant_code}'"
            res = db_sys.execute_sql(sql)
            logger.info("成功删除用户权限sys_user表的数据")
            return res
        except Exception as e:
            logger.error(f"用户权限sys_user表的数据删除失败：{e}")


def delete_company(company_name, tenant_name, company_type, mobile=None, is_delete_sys_user="N"):
    try:
        logger.warning("********开始删除产融关联表信息********")
        fbp_delete = FBPDelete(company_name=company_name, tenant_name=tenant_name, mobile=mobile)
        # 删除企业信息表
        fbp_delete.delete_cust_company_info()
        # 删除权限中心数据
        fbp_delete.delete_sys_cust_user_rel()
        # 删除关联表（从表）
        fbp_delete.delete_cust_person_info()
        fbp_delete.delete_cust_project_rel()
        fbp_delete.delete_cust_role_info()
        logger.warning("********开始删除讯易链关联表信息********")
        env = read_config_data(file_path='env.yaml')['env']
        delete_company_org(company_name=company_name, env=env, sys_name=tenant_name, company_type=company_type)
        if is_delete_sys_user == "Y":
            fbp_delete.delete_sys_user()
        else:
            pass
    except Exception as e:
        logger.error("删除企业异常：{}".format(e))


if __name__ == "__main__":
    # 怡亚通：eascs.beehive-scf.qhhrly.cn 天合光能：ISOLATE_TAG_trinasolar  赢合科技:ISOLATE_TAG_YINHEKEJI
    # companytype = {'供应商': 'spy', '核心企业': 'ce', '金融机构': 'cpt', '运营方': 'ope', '项目公司': 'proj'}
    # is_delete_sys_user = "Y"表示删除用户权限数据表信息，如果同一租户下一个手机号关联多个企业不能删除，为Y时，mobile须填写被授权人手机号
    # delete_company(company_name='北方华创核心企业', tenant_name='联易融自营租户', company_type='spy', is_delete_sys_user="N",
    #                mobile="16890236611")
    sql="SELECT cci.name FROM lowcode_pplatform.cust_company_info cci LEFT JOIN lowcode_pplatform.cust_account_info cai ON cci.code = cai.ref_cust_company_info WHERE cai.ref_cust_company_info IS null and cci.name like '%产融压测造数企业勿动%';"
    result=db_fbp.execute_sql(sql)
    for company_name in result:
        delete_company(company_name=company_name[0], tenant_name='联易融自营租户', company_type='spy', is_delete_sys_user="N",
                       mobile="16890236611")
