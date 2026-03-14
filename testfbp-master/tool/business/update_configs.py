# -*- coding: utf-8 -*-
"""
@Time  ： 2025/8/19 10:14
@Auth  ： huangliyu
@Email :huangliyu@linklogis.com
@Team  : 产融平台
@project ：Fbp
"""
from services.gateway.login_fbp import update_sp_domains, update_headers_version
from tool.read_params import read_params
from utils.log import logger


def update_configs(config_file):
    try:
        config_params = read_params('根据租户更新客户端域名', config_file=config_file)
        if config_params:
            logger.info(f"填写的租户信息为：{config_params}")
            dbTenantName = config_params[0]['dbTenantName']
            update_sp_domains(dbTenantName)
            update_headers_version()
            pass
        else:
            logger.error(f"请将必填信息填写完整")
    except Exception as e:
        logger.error(f"运行出错，请检查:{e}")


if __name__ == "__main__":
    import os

    run_dir = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
    # print(original_dir)
    config_file = os.path.join(run_dir, 'data_config.xlsx')
    update_configs(config_file)
