# -*- coding: utf-8 -*-
"""
@Time  ： 2025/4/2 14:55
@Auth  ： huangliyu
@Email :huangliyu@linklogis.com
@Team  : 研发二部
@project ：Fbp
"""
import datetime
import os
import traceback

from services.common.gen_license import create_busi_license, create_idcard
from utils.create_data import CreateData
from utils.log import logger
from tool.read_params import read_params

data = CreateData()
create_time = datetime.datetime.now().strftime('%Y%m%d')


def create_license(config_file):
    global social_credit_code, cust_name
    license_params = read_params('生成证件照', config_file=config_file)
    if license_params:
        count = 0
        success_count = 0
        failed_count = 0
        
        for param in license_params:
            count += 1
            try:
                cust_name = param.get('custName', None)
                input_name = param.get('authorName', None)
                input_idn = param.get('authorNum', None)
                social_credit_code = param.get('socialCreditCode', None)
                is_gen_busi_license = param['isGenBsinessLicense']
                is_gen_idCard_license = param['isGenIDCardLicense']
                
                if is_gen_busi_license == 'yes':
                    create_busi_license(uscc=social_credit_code, company_name=cust_name)
                    logger.info(f"第{count}个营业执照成功生成")
                if is_gen_idCard_license == 'yes':
                    create_idcard(input_name=input_name, input_idn=input_idn)
                    logger.info(f"第{count}个身份证成功生成")
                
                success_count += 1

            except Exception as e:
                logger.error(f"第{count}个证件处理出错: {str(e)}，跳过第{count}个证件，继续处理下一个证件")
                failed_count += 1
                traceback.print_exc()
                continue
        
        # 输出最终统计信息
        logger.info(f"证件照生成完成！成功: {success_count}个，失败: {failed_count}个")
        if failed_count > 0:
            logger.warning(f"有{failed_count}个证件生成失败，请检查日志了解具体原因")


    else:
        try:
            create_busi_license()
            create_idcard()
            logger.info("证件照成功生成")
        except Exception as e:
            logger.error(f"默认证件照生成失败: {str(e)}")
            traceback.print_exc()


if __name__ == "__main__":
    run_dir = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
    # print(original_dir)
    # config_file = os.path.join(run_dir, 'data_config.xlsx')
    # create_license(config_file)
    # # create_busi_license()
    create_idcard()
    # pat = os.path.abspath(sys.argv[0])
