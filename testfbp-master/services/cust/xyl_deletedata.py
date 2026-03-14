# -*- coding:utf-8 -*-
# 修改时间2021.11.19 by xiangdq
import xlrd
import sys
# sys.path.append(r"../../package")
# import base_function as bf
import pymysql

# 查询数据库-返回tuple元组第一个值
from utils.log import logger


def sql_query(dict_sql_conn, sql, input_value):
    conn = pymysql.connect(
        host=dict_sql_conn['host'],
        port=dict_sql_conn['port'],
        user=dict_sql_conn['user'],
        passwd=dict_sql_conn['passwd'],
        db=dict_sql_conn['db'],
        charset=dict_sql_conn['charset'])
    cur = conn.cursor()
    cur.execute(sql, input_value)
    output_value = cur.fetchone()
    output_value = output_value[0]
    cur.close()
    conn.close()
    return output_value


# 查询数据库-返回tuple整个元组-返回第一行数据
def sql_query_tuple(dict_sql_conn, sql, input_value):
    conn = pymysql.connect(
        host=dict_sql_conn['host'],
        port=dict_sql_conn['port'],
        user=dict_sql_conn['user'],
        passwd=dict_sql_conn['passwd'],
        db=dict_sql_conn['db'],
        charset=dict_sql_conn['charset'])
    cur = conn.cursor()
    cur.execute(sql, input_value)
    output_value = cur.fetchone()
    cur.close()
    conn.close()
    return output_value


# 修改/删除数据库数据
def sql_update(dict_sql_conn, sql, input_value):
    conn = pymysql.connect(
        host=dict_sql_conn['host'],
        port=dict_sql_conn['port'],
        user=dict_sql_conn['user'],
        passwd=dict_sql_conn['passwd'],
        db=dict_sql_conn['db'],
        charset=dict_sql_conn['charset'])
    cur = conn.cursor()
    cur.execute(sql, input_value)
    conn.commit()
    cur.close()
    conn.close()


# 数据库配置
def get_database(env):
    dict_sql_conn_wec_dev = {
        "host": "dev-mysql.lls.com",
        "port": 3370,
        "user": "root",
        "passwd": "123456",
        "db": "",
        "charset": "utf8"
    }
    dict_sql_conn_xyl_dev = {
        "host": "dev-mysql.lls.com",
        "port": 3450,
        "user": "root",
        "passwd": "123456",
        "db": "",
        "charset": "utf8"
    }
    dict_sql_conn_ams_dev = {
        "host": "dev-mysql.lls.com",
        "port": 3550,
        "user": "root",
        "passwd": "123456",
        "db": "",
        "charset": "utf8"
    }

    dict_sql_conn_zt_dev = {
        "host": "dev-mysql.lls.com",
        "port": 3330,
        "user": "root",
        "passwd": "123456",
        "db": "",
        "charset": "utf8"
    }

    # qa数据库配置
    dict_sql_conn_wec_qa = {
        "host": "mysql01.qa.lls.com",
        "port": 3370,
        "user": "lls",
        "passwd": "Llsxyc666!",
        "db": "",
        "charset": "utf8"
    }

    dict_sql_conn_xyl_qa = {
        "host": "qa-mysql.lls.com",
        "port": 3450,
        "user": "lls",
        "passwd": "Llsxyc666!",
        "db": "",
        "charset": "utf8"
    }

    dict_sql_conn_ams_qa = {
        "host": "qa-mysql.lls.com",
        "port": 3550,
        "user": "root",
        "passwd": "123456",
        "db": "",
        "charset": "utf8"
    }

    dict_sql_conn_zt_qa = {
        "host": "qa-mysql.lls.com",
        "port": 3330,
        "user": "root",
        "passwd": "123456",
        "db": "",
        "charset": "utf8"
    }

    # uat数据库配置
    dict_sql_conn_wec_uat = {
        "host": "uat-mysql.lls.com",
        "port": 3370,
        "user": "lls",
        "passwd": "Llsxyc666!",
        "db": "",
        "charset": "utf8"
    }

    dict_sql_conn_xyl_uat = {
        "host": "uat-mysql.lls.com",
        "port": 3450,
        "user": "lls",
        "passwd": "Llsxyc666!",
        "db": "",
        "charset": "utf8"
    }

    dict_sql_conn_ams_uat = {
        'host': 'uat-mysql.lls.com',
        'port': 3550,
        'user': 'root',
        'passwd': '123456',
        'db': '',
        'charset': 'utf8'
    }

    dict_sql_conn_zt_uat = {
        'host': 'uat-mysql.lls.com',
        'port': 3330,
        'user': 'root',
        'passwd': '123456',
        'db': '',
        'charset': 'utf8'
    }

    if env == 'dev':
        dict_sql_conn_wec = dict_sql_conn_wec_dev
        dict_sql_conn_xyl = dict_sql_conn_xyl_dev
        dict_sql_conn_ams = dict_sql_conn_ams_dev
        dict_sql_conn_zt = dict_sql_conn_zt_dev

    elif env == 'qa' or env == 'qa2':
        dict_sql_conn_wec = dict_sql_conn_wec_qa
        dict_sql_conn_xyl = dict_sql_conn_xyl_qa
        dict_sql_conn_ams = dict_sql_conn_ams_qa
        dict_sql_conn_zt = dict_sql_conn_zt_qa

    elif env == 'uat':
        dict_sql_conn_wec = dict_sql_conn_wec_uat
        dict_sql_conn_xyl = dict_sql_conn_xyl_uat
        dict_sql_conn_ams = dict_sql_conn_ams_uat
        dict_sql_conn_zt = dict_sql_conn_zt_uat

    return dict_sql_conn_wec, dict_sql_conn_xyl, dict_sql_conn_ams, dict_sql_conn_zt


# 删除企业-根据贴牌删
def delete_company_org(company_name, env, sys_name, company_type, logger=logger):
    dict_sql_conn = get_database(env)
    dict_sql_conn_wec = dict_sql_conn[0]
    dict_sql_conn_xyl = dict_sql_conn[1]
    dict_sql_conn_op = dict_sql_conn[2]
    dict_sql_conn_zt = dict_sql_conn[3]

    # 查询企业类型
    try:
        if company_type == '':
            company_type = 'spy'
        org = sql_query(dict_sql_conn_wec,
                        "SELECT data_isolate_tag FROM wec_local_customer.cust_project_model where system_name=%s",
                        sys_name)
        company_data = sql_query_tuple(dict_sql_conn_wec,
                                       "SELECT company_type,id FROM wec_local_customer.cust_company WHERE company_name= %s and org= %s and company_type=%s limit 1",
                                       (company_name, org, company_type))
        company_type = company_data[0]
        company_id = company_data[1]
        # company_id=7317821154401492992
    except Exception as e:
        print(e)
        logger.info("未找到企业，结束")
        return
    else:
        pass

    # 查询企业平台
    try:
        project_id = sql_query(dict_sql_conn_wec,
                               "SELECT project_id FROM wec_local_customer.cust_company_project_ref WHERE company_id= %s",
                               company_id)
        platform = sql_query(dict_sql_conn_wec,
                             "SELECT transaction_platform FROM wec_local_customer.cust_project  WHERE id in (%s)",
                             project_id)
    except Exception:
        logger.info("企业还未关联项目,直接删除企业信息，流程结束")
        # 删除企业
        sql_update(dict_sql_conn_wec, "delete from wec_local_customer.cust_company where id = %s limit 1", company_id)
        return
    else:
        pass

    # 查询联系人手机号
    try:
        cellphone = sql_query(dict_sql_conn_wec, "SELECT username FROM wec_local_system_scf.sys_user WHERE id in"
                                                 " (select operator_user_id from wec_local_customer.cust_company_user_ref "
                                                 "where company_id = %s) and type='USTY0102' limit 1", company_id)
    except Exception:
        logger.info("企业还未添加联系人")
    else:
        pass

    if platform == 'wec':
        try:
            # 冻结微企链账号
            sql_update(dict_sql_conn_zt, "update lls_sso_center.sso_user_system sus set sus.user_status ='FREEZE'"
                                         " where sso_id = (select ssu.sso_id from lls_sso_center.sso_user ssu where ssu.login_name = %s) "
                                         "and sus.user_sys_channel = 'wec_cust' limit 1", cellphone)
        except Exception:
            logger.info("被授权人数据还未写入sso库，冻结用户失败")
        else:
            logger.info("冻结用户成功")
    elif platform == 'beehive':
        try:
            # 冻结讯易链账号
            sql_update(dict_sql_conn_zt,
                       "update lls_sso_center.sso_user_system sus set sus.user_status ='FREEZE' where sso_id = "
                       "(select ssu.sso_id from lls_sso_center.sso_user ssu where ssu.login_name = %s) "
                       "and sus.user_sys_channel = 'wec_easy' limit 1", cellphone)
        except Exception:
            logger.info("被授权人数据还未写入sso库，冻结用户失败")
        else:
            logger.info("冻结用户成功")

        try:
            # 删除授权人-xyl
            sql_update(dict_sql_conn_xyl,
                       "delete from beehive_cust.cust_company_user where id in "
                       "(select user_id from beehive_cust.cust_company_user_ref "
                       "where company_id = %s and company_user_type = 'auth_person_only') limit 1",
                       company_id)
        except Exception:
            logger.info("讯易链删除联系人失败")
        else:
            logger.info("讯易链删除联系人成功")

        try:
            # 删除关联关系-xyl
            sql_update(dict_sql_conn_xyl, "delete from beehive_cust.cust_company_user_ref where company_id = %s",
                       company_id)
        except Exception:
            logger.info("讯易链删除企业、联系人关联关系失败")
        else:
            logger.info("讯易链删除企业、联系人关联关系成功")

        try:
            # 删除企业项目关联关系-xyl
            sql_update(dict_sql_conn_xyl, "delete FROM beehive_cust.cust_company_project_ref WHERE company_id = %s",
                       company_id)
        except Exception:
            logger.info("讯易链删除企业、项目关联关系失败")
        else:
            logger.info("讯易链删除企业、项目关联关系成功")

        try:
            # 删除企业-xyl
            sql_update(dict_sql_conn_xyl, "delete from beehive_cust.cust_company where id = %s and company_type = %s",
                       (company_id, company_type))
        except Exception:
            logger.info("讯易链还未创建企业")
        else:
            logger.info("讯易链删除企业成功")

    logger.info('开始删除微企链数据')
    try:
        user_id = sql_query(dict_sql_conn_wec,
                            "select operator_user_id from wec_local_customer.cust_company_user_ref where company_id = %s",
                            company_id)

        # 删除用户数据
        sql_update(dict_sql_conn_wec, "delete from wec_local_system_scf.sys_user where id in (%s) limit 2", user_id)

    except Exception:
        logger.info("微企链:企业还未添加联系人")
    else:
        logger.info("微企链删除联系人成功")

    try:
        # 删除授权人
        sql_update(dict_sql_conn_wec,
                   "delete from wec_local_customer.cust_company_user where id in (select user_id from wec_local_customer.cust_company_user_ref "
                   "where company_id = %s and company_user_type = 'auth_person_only') limit 1", company_id)
    except Exception:
        logger.info("微企链:企业还未添加联系人")
    else:
        logger.info("微企链删除联系人成功")

    try:
        # 删除企业用户关联关系
        sql_update(dict_sql_conn_wec, "delete from wec_local_customer.cust_company_user_ref where company_id = %s",
                   company_id)
    except Exception:
        logger.info("微企链:企业还未添加联系人")
    else:
        logger.info("微企链删除企业、联系人关联关系成功")

    try:
        # 删除企业项目关联关系
        sql_update(dict_sql_conn_wec,
                   "delete FROM wec_local_customer.cust_company_project_ref WHERE company_id in (%s) limit 1",
                   company_id)
    except Exception:
        logger.info("微企链:企业还未关联项目")
    else:
        logger.info("微企链删除企业、项目关联关系成功")

    try:
        # 删除企业
        sql_update(dict_sql_conn_wec, "delete from wec_local_customer.cust_company where id = %s", company_id)
    except Exception:
        logger.info("微企链:还未添加企业")
    else:
        logger.info("微企链删除企业成功")

    # 删除ams中企业相关数据
    try:
        sql_update(dict_sql_conn_op, "delete from operation_cust.cust_enterprise_user where company_id in (%s)",
                   company_id)
    except Exception:
        logger.info("中台:企业还未添加联系人")
    else:
        pass
    try:
        sql_update(dict_sql_conn_op, "delete from operation_cust.cust_enterprise where source_id in (%s)", company_id)
    except Exception:
        logger.info("中台企业还未添加")
    else:
        logger.info("\n企业数据删除成功")


# 删除企业
def delete_company(company_name, env, logger, ):
    dict_sql_conn = get_database(env)
    dict_sql_conn_wec = dict_sql_conn[0]
    dict_sql_conn_xyl = dict_sql_conn[1]
    dict_sql_conn_op = dict_sql_conn[2]
    dict_sql_conn_zt = dict_sql_conn[3]

    # 查询企业类型
    try:
        company_data = sql_query_tuple(dict_sql_conn_wec,
                                       "SELECT company_type,id FROM wec_local_customer.cust_company WHERE company_name= %s limit 1",
                                       company_name)
        logger.info("company_data:{}".format(company_data))
        company_type = company_data[0]
        company_id = company_data[1]
        # company_id=7317821154401492992
    except Exception:
        logger.info("未找到企业，结束")
        return
    else:
        pass

    # 查询企业平台
    try:
        project_id = sql_query(dict_sql_conn_wec,
                               "SELECT project_id FROM wec_local_customer.cust_company_project_ref WHERE company_id= %s",
                               company_id)
        platform = sql_query(dict_sql_conn_wec,
                             "SELECT transaction_platform FROM wec_local_customer.cust_project  WHERE id in (%s)",
                             project_id)
    except Exception:
        logger.info("企业还未关联项目,直接删除企业信息，流程结束")
        # 删除企业
        sql_update(dict_sql_conn_wec, "delete from wec_local_customer.cust_company where id = %s limit 1", company_id)
        return
    else:
        pass

    # 查询联系人手机号
    try:
        cellphone = sql_query(dict_sql_conn_wec, "SELECT username FROM wec_local_system_scf.sys_user WHERE id in"
                                                 " (select operator_user_id from wec_local_customer.cust_company_user_ref "
                                                 "where company_id = %s) and type='USTY0102' limit 1", company_id)
    except Exception:
        logger.info("企业还未添加联系人")
    else:
        pass

    if platform == 'wec':
        try:
            # 冻结微企链账号
            sql_update(dict_sql_conn_zt, "update lls_sso_center.sso_user_system sus set sus.user_status ='FREEZE'"
                                         " where sso_id = (select ssu.sso_id from lls_sso_center.sso_user ssu where ssu.login_name = %s) "
                                         "and sus.user_sys_channel = 'wec_cust' limit 1", cellphone)
        except Exception:
            logger.info("被授权人数据还未写入sso库，冻结用户失败")
        else:
            logger.info("冻结用户成功")
    elif platform == 'beehive':
        try:
            # 冻结讯易链账号
            sql_update(dict_sql_conn_zt,
                       "update lls_sso_center.sso_user_system sus set sus.user_status ='FREEZE' where sso_id = "
                       "(select ssu.sso_id from lls_sso_center.sso_user ssu where ssu.login_name = %s) "
                       "and sus.user_sys_channel = 'wec_easy' limit 1", cellphone)
        except Exception:
            logger.info("被授权人数据还未写入sso库，冻结用户失败")
        else:
            logger.info("冻结用户成功")

        try:
            # 删除授权人-xyl
            sql_update(dict_sql_conn_xyl,
                       "delete from beehive_cust.cust_company_user where id in "
                       "(select user_id from beehive_cust.cust_company_user_ref "
                       "where company_id = %s and company_user_type = 'auth_person_only') limit 1",
                       company_id)
        except Exception:
            logger.info("讯易链删除联系人失败")
        else:
            logger.info("讯易链删除联系人成功")

        try:
            # 删除关联关系-xyl
            sql_update(dict_sql_conn_xyl, "delete from beehive_cust.cust_company_user_ref where company_id = %s",
                       company_id)
        except Exception:
            logger.info("讯易链删除企业、联系人关联关系失败")
        else:
            logger.info("讯易链删除企业、联系人关联关系成功")

        try:
            # 删除企业项目关联关系-xyl
            sql_update(dict_sql_conn_xyl, "delete FROM beehive_cust.cust_company_project_ref WHERE company_id = %s",
                       company_id)
        except Exception:
            logger.info("讯易链删除企业、项目关联关系失败")
        else:
            logger.info("讯易链删除企业、项目关联关系成功")

        try:
            # 删除企业-xyl
            sql_update(dict_sql_conn_xyl, "delete from beehive_cust.cust_company where id = %s and company_type = %s",
                       (company_id, company_type))
        except Exception:
            logger.info("讯易链还未创建企业")
        else:
            logger.info("讯易链删除企业成功")

    logger.info('开始删除微企链数据')
    try:
        user_id = sql_query(dict_sql_conn_wec,
                            "select operator_user_id from wec_local_customer.cust_company_user_ref where company_id = %s",
                            company_id)

        # 删除用户数据
        sql_update(dict_sql_conn_wec, "delete from wec_local_system_scf.sys_user where id in (%s) limit 2", user_id)

    except Exception:
        logger.info("微企链:企业还未添加联系人")
    else:
        logger.info("微企链删除联系人成功")

    try:
        # 删除授权人
        sql_update(dict_sql_conn_wec,
                   "delete from wec_local_customer.cust_company_user where id in (select user_id from wec_local_customer.cust_company_user_ref "
                   "where company_id = %s and company_user_type = 'auth_person_only') limit 1", company_id)
    except Exception:
        logger.info("微企链:企业还未添加联系人")
    else:
        logger.info("微企链删除联系人成功")

    try:
        # 删除企业用户关联关系
        sql_update(dict_sql_conn_wec, "delete from wec_local_customer.cust_company_user_ref where company_id = %s",
                   company_id)
    except Exception:
        logger.info("微企链:企业还未添加联系人")
    else:
        logger.info("微企链删除企业、联系人关联关系成功")

    try:
        # 删除企业项目关联关系
        sql_update(dict_sql_conn_wec,
                   "delete FROM wec_local_customer.cust_company_project_ref WHERE company_id in (%s) limit 1",
                   company_id)
    except Exception:
        logger.info("微企链:企业还未关联项目")
    else:
        logger.info("微企链删除企业、项目关联关系成功")

    try:
        # 删除企业
        sql_update(dict_sql_conn_wec, "delete from wec_local_customer.cust_company where id = %s", company_id)
    except Exception:
        logger.info("微企链:还未添加企业")
    else:
        logger.info("微企链删除企业成功")

    # 删除ams中企业相关数据
    try:
        sql_update(dict_sql_conn_op, "delete from operation_cust.cust_enterprise_user where company_id in (%s)",
                   company_id)
    except Exception:
        logger.info("中台:企业还未添加联系人")
    else:
        pass
    try:
        sql_update(dict_sql_conn_op, "delete from operation_cust.cust_enterprise where source_id in (%s)", company_id)
    except Exception:
        logger.info("中台企业还未添加")
    else:
        logger.info("\n企业数据删除成功")


if __name__ == '__main__':
    try:
        # logger = bf.Log().Logger
        # companytype = {'供应商': 'spy', '核心企业': 'ce', '金融机构': 'cpt', '运营方': 'ope', '项目公司': 'proj'}
        delete_company_org(company_name='ly的天马测试核心900', env='qa', sys_name='深天马', company_type='CE')
        # delete_company(company_name='宁的企业四三菱', env='qa', logger=logger)
    except Exception as e:
        print("删除企业异常：{}".format(e))

    # finally:
    #     input("\n请输入任意字符退出")
