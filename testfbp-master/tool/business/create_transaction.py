# -*- coding: utf-8 -*-
"""
@Time  ： 2025/4/2 14:55
@Auth  ： huangliyu
@Email :huangliyu@linklogis.com
@Team  : 研发二部
@project ：Fbp
"""
import datetime
import traceback

from fixtures.fixture_env_vars import db_fbp
from services.platformfee.platfee import Fee
from utils.log import logger
from tool.read_params import read_params
from services.gateway.login_fbp import login
create_time = datetime.datetime.now().strftime('%Y%m%d')


def create_transaction(config_file):
    transaction_params = read_params('交e保服务费交易造数', config_file=config_file)
    if transaction_params:
        count = 0
        success_count = 0
        failed_count = 0
        
        for param in transaction_params:
            count += 1
            try:
                supCustName = param['supCustName']
                supPhone = param['supPhone']
                password = param['password']
                projectName = param['projectName']
                sql1 = f"SELECT db_tenant_code FROM lowcode_pplatform.tenant_project ltp WHERE ltp.name='{projectName}'"
                dbTenantCode = db_fbp.execute_sql(sql1)[0][0]
                sql2 = f"select lt.name FROM lowcode_pplatform.tenant_setting_config lt WHERE lt.db_tenant_code='{dbTenantCode}'"
                dbtenanant = db_fbp.execute_sql(sql2)[0][0]
                if 'amount' in param.keys():
                    amount = param['amount']
                else:
                    amount = None
                txtType = param['txtType']
                login.login(client="pc", dbtenantName=dbtenanant, username=supPhone, password=password)
                if txtType == 'freeze':
                    Fee.freeze(custName=supCustName, amount=amount, projectName=projectName)

                elif txtType == 'pay':
                    Fee.pay(custName=supCustName, amount=amount, projectName=projectName)
                elif txtType == 'refund':
                    Fee.refund(custName=supCustName, amount=amount, projectName=projectName)
                logger.info(f"第{count}个交易成功生成，交易类型为：{txtType}")
                success_count += 1

            except Exception as e:
                logger.error(f"第{count}个交易处理出错: {str(e)},跳过第{count}个交易，继续处理下一个交易")
                failed_count += 1
                traceback.print_exc()
                continue
        
        # 输出最终统计信息
        logger.info(f"交易造数完成！成功: {success_count}个，失败: {failed_count}个")
        if failed_count > 0:
            logger.warning(f"有{failed_count}个交易处理失败，请检查日志了解具体原因")

    else:
        logger.error("请将必填信息填写完整")



if __name__ == "__main__":
    import os
    run_dir = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
    # print(original_dir)
    config_file = os.path.join(run_dir, 'data_config.xlsx')
    # create_license(config_file)
    # # create_busi_license()
    create_transaction(config_file)
    # pat = os.path.abspath(sys.argv[0])
