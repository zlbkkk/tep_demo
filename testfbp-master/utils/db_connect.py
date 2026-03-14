#!/usr/bin/python3
# -*- coding:utf-8 -*-
import pymysql
from loguru import logger


class DBConnect:
    def __init__(self, ip, user, passwd, database=None, port=3306):
        self.__ip = ip
        self.__user = user
        self.__passwd = passwd
        self.__database = database
        self.__port = port



    def __connect(self):
        try:
            connect = pymysql.connect(host=self.__ip, port=self.__port, user=self.__user, passwd=self.__passwd,
                                      database=self.__database)
            return connect
        except pymysql.Error as e:
            logger.error(f'DATABASE ERROR:{e}')
        return None

    def execute_sql(self, sql):
        connection = self.__connect()
        if connection is None:
            return None

        cursor = connection.cursor()
        try:
            cursor.execute(sql)
            result = list(cursor.fetchall())
            connection.commit()
            return result
        except pymysql.Error as e:
            logger.error(f'DATABASE ERROR:{e}')
            logger.info(f"sql:{sql}")
            connection.rollback()
            return None
        finally:
            cursor.close()
            connection.close()


if __name__ == '__main__':
    from fixtures.fixture_env_vars import get_env_vars

    mysql_engine_fbp = get_env_vars().mysql_engine_fbp
    mysql_engine_fee = get_env_vars().mysql_engine_fee
    db_fbp = DBConnect(ip=mysql_engine_fbp['host'],
                       user=mysql_engine_fbp['username'],
                       passwd=mysql_engine_fbp['password'],
                       port=mysql_engine_fbp['port'])
    db_fee = DBConnect(ip=mysql_engine_fee['host'],
                       user=mysql_engine_fee['username'],
                       passwd=mysql_engine_fee['password'],
                       port=mysql_engine_fee['port'])
    # select_sql = "SELECT id,db_tenant_code FROM lowcode_pplatform.tenant_project ltp WHERE ltp.name='ly的自营租户交e保测试项目'"
    # update_sql = "update acflow_business_common.param_config set config_id = 'faceVerifyQuery',business_key= 'faceVerifyQuery' where config_id like 'faceVerifyQuery%'"

    fee_sql = "select cust_name FROM platform_fee.bocom_account where rgsn_book_id in ('31006907901320976153944904723'," \
              "'31006907901320976153993445040','31006907901320976153930412277','31006907901320976153923356642'," \
              "'31006907901320976153952638775','31006907901320976153901019421','31006907901320976153997116233'," \
              "'31006907901320976153988057220') "
    fee_result = db_fee.execute_sql(fee_sql)
    cust_list = []
    for i in fee_result:
        cust_list.append(i[0])
    # print(cust_list)
    fbp_sql = f"select cci.id from lowcode_pplatform.cust_company_info cci where cci.name in {tuple(cust_list)}"
    fbp_result = db_fbp.execute_sql(fbp_sql)
    print(fbp_result)

    file_path = "D:/项目资料/17-产融平台/性能测试/压测脚本"


    def get_cust_id(file_name):
        with open(file_name, 'r+', encoding='utf-8') as f:
            f.truncate()

            for one in fbp_result:
                cust_id = one[0]
                f.write(str(cust_id) + ','+'\n')
            f.close()


    get_cust_id(file_name=fr'{file_path}/rsg_book_id.txt')
