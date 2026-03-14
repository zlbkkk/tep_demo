# -*- coding: utf-8 -*-
# """
# @Time  ： 2025/4/2 14:55
# @Auth  ： huangliyu
# @Email :huangliyu@linklogis.com
# @Team  : 研发二部
# @project ：Fbp
# """

import os
import sys
import traceback

from services.gateway.login_fbp import login

run_dir = os.path.dirname(os.path.realpath(sys.argv[0]))
# run_dir = os.path.dirname(os.path.dirname(os.path.realpath(sys.argv[0])))
if run_dir not in sys.path:
    sys.path.insert(0, run_dir)
from tool.business.create_cust import create_company
from tool.business.create_transaction import create_transaction
from tool.business.create_license import create_license
from tool.read_params import read_params
from utils.log import logger
from fixtures.fixture_env_vars import Vars

config_file = os.path.join(run_dir, 'data_config.xlsx')


def make_data():
    try:
        make_params = read_params('全局配置', config_file=config_file)[0]
        businessType = make_params['businessType']
        agw_login_name = make_params['agw_login_name']
        agw_login_pwd = make_params['agw_login_pwd']
        Vars.case_vars.put("agw_login_name", agw_login_name)
        Vars.case_vars.put("agw_login_pwd", agw_login_pwd)
        
        logger.info(f"开始执行业务类型: {businessType}")
        
        if businessType == "生成证件照":
            create_license(config_file)
        elif businessType == "交e保服务费交易造数":
            create_transaction(config_file)
        elif businessType == "企业建档":
            login.login(client="agw",
                        dbtenantName='联易融自营租户',
                        username=Vars.case_vars.get("agw_login_name"),
                        password=Vars.case_vars.get("agw_login_pwd"))
            logger.info("登录成功")
            create_company(config_file)
        else:
            logger.error('业务类型输入错误，支持的类型: 生成证件照、交e保服务费交易造数、企业建档')
            
    except Exception as e:
        logger.error(f"程序初始化出错: {str(e)}")
        traceback.print_exc()
    finally:
        input('程序执行完成，按任意键退出')


if __name__ == '__main__':
    # sys.stdout = Logger(sys.stdout)  # 将输出记录到log
    # sys.stderr = Logger(sys.stderr)  # 将错误信息记录到log
    make_data()
    # print(run_dir)
