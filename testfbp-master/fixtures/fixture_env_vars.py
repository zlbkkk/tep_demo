#!/usr/bin/python
# encoding=utf-8
import sys
import os
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if project_root not in sys.path:
    sys.path.insert(0, project_root)
from fixtures.base_fixtrue import TepVars
from tool.read_params import read_params, config_file
from utils.db_connect import DBConnect
from utils.file_handle import read_config_data, update_config_data

# *******造数工具打包专用*******
if getattr(sys, 'frozen', False):
    from utils.log import logger

    global_config = read_params('全局配置', config_file=config_file)[0]
    logger.info(f"读取的用户配置信息为{global_config}")
    env_value = global_config['env']
    # 修改环境配置
    update_config_data('env.yaml', key_path='env', value=env_value)


# *****以上造数工具打包专用*******


# 初始化环境信息
def get_env_vars():
    class Clazz(TepVars):
        env = read_config_data(file_path='env.yaml')['env']
        get_yaml_data = read_config_data(file_path='configs/env_vars.yaml')
        req_headers = get_yaml_data["headers"]
        env_vars = get_yaml_data[env]  # 获取环境变量
        # 定义类属性，敲代码时会有智能提示
        domain = env_vars['domain']
        domain_agw = domain['agw']
        domain_sp = domain['sp']
        domain_beehive = domain['beehive']
        domain_sso = domain['sso']
        domain_ops = domain['ops']
        domain_face = domain['face']
        mysql_engine_fee = env_vars["mysql_engine_fee"]
        mysql_engine_fbp = env_vars["mysql_engine_fbp"]
        mysql_engine_sys = env_vars["mysql_engine_sys"]
        mysql_engine_xyl = env_vars["mysql_engine_xyl"]
        mysql_engine_ops = env_vars["mysql_engine_ops"]
        # login_info = env_vars['login_info']
        interface_info = read_config_data(file_path='configs/interface_info.yaml')

    return Clazz()


def get_current_env_vars():
    return get_env_vars()


class VarsObj:
    def __init__(self):
        self._case_vars = None
        self.refresh()

    def refresh(self):
        """刷新环境变量"""
        self._case_vars = get_current_env_vars()

    @property
    def case_vars(self):
        """获取最新的环境变量"""
        return self._case_vars

    pass


# 创建全局实例
Vars = VarsObj()


# 提供db_fbp等其它可能需要刷新的对象
def refresh_all():
    """刷新所有全局对象"""
    Vars.refresh()


# Vars = vars_instance

mysql_engine_fee = Vars.case_vars.mysql_engine_fee
db_fee = DBConnect(ip=mysql_engine_fee['host'],
                   user=mysql_engine_fee['username'],
                   passwd=mysql_engine_fee['password'],
                   port=mysql_engine_fee['port'])
mysql_engine_fbp = Vars.case_vars.mysql_engine_fbp

db_fbp = DBConnect(ip=mysql_engine_fbp['host'],
                   user=mysql_engine_fbp['username'],
                   passwd=mysql_engine_fbp['password'],
                   port=mysql_engine_fbp['port'])
mysql_engine_sys = Vars.case_vars.mysql_engine_sys
db_sys = DBConnect(ip=mysql_engine_sys['host'],
                   user=mysql_engine_sys['username'],
                   passwd=mysql_engine_sys['password'],
                   port=mysql_engine_sys['port'])
mysql_engine_xyl = Vars.case_vars.mysql_engine_xyl
db_xyl = DBConnect(ip=mysql_engine_xyl['host'],
                   user=mysql_engine_xyl['username'],
                   passwd=mysql_engine_xyl['password'],
                   port=mysql_engine_xyl['port'])
mysql_engine_ops = Vars.case_vars.mysql_engine_ops
db_ops = DBConnect(ip=mysql_engine_ops['host'],
                   user=mysql_engine_ops['username'],
                   passwd=mysql_engine_ops['password'],
                   port=mysql_engine_ops['port'])
if __name__ == "__main__":
    # var = get_env_vars().interface_info['Workflow']['approve_type']['cust']
    # print(var)
    # sql = "SELECT id,db_tenant_code FROM lowcode_pplatform.tenant_project ltp WHERE ltp.name='ly的自营租户交e保测试项目'"
    # projectCode = db_fbp.execute_sql(sql)[0][0]
    # print(projectCode)
    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    print(project_root)