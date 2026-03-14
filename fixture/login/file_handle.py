# -*- coding: utf-8 -*-
"""
@Time  ： 2022/12/30 10:37
@Auth  ： huangliyu
@Email :huangliyu@linklogis.com
@Team  : 标品产品开发团队
@project ：MultiSTD
@File ：file_handle.py
@IDE ：PyCharm
"""
import json
import os
import sys
import xlrd
# import yaml
from ruamel.yaml import YAML
from ruamel.yaml.scalarstring import DoubleQuotedScalarString
from typing import Union, List

from fixture.login.log import logger


def get_pro_path():
    # 当前文件在 fixture/login/file_handle.py
    # 需要向上3层到达项目根目录 tep_demo
    return os.path.dirname(os.path.dirname(os.path.dirname(os.path.realpath(__file__))))
    # """获取项目根路径，兼容打包环境"""
    # if getattr(sys, 'frozen', False):
    #     # 打包后：返回.exe文件所在目录
    #     return os.path.dirname(sys.executable)
    # else:
    #     # 开发环境：返回项目根目录
    #     return os.path.dirname(os.path.dirname(os.path.realpath(__file__)))

    # """获取支持更新的资源路径"""
    # if getattr(sys, 'frozen', False):
    #     # 程序运行在打包后的环境中
    #     base_path= sys._MEIPASS  # 这是内部临时解压目录
    #     external_path= os.path.dirname(os.path.dirname(sys.executable))
    #     logger.info(f"[DEBUG] 程序是打包后的可执行文件")
    #     logger.info(f"[DEBUG] 内部临时解压目录 (sys._MEIPASS): {base_path}")
    #     logger.info(f"[DEBUG] 期望的外部文件路径: {external_path}")
    #     logger.info(f"[DEBUG] 外部文件是否存在: {os.path.exists(external_path)}")
    #
    #     if os.path.exists(external_path):
    #         logger.info(f"[DEBUG] 使用外部文件: {external_path}")
    #         return external_path
    #     else:
    #         logger.info(f"[DEBUG] 外部文件不存在，使用内部打包文件: {base_path}")
    #         return base_path
    # else:
    #     return os.path.dirname(os.path.dirname(os.path.realpath(__file__)))


def is_json(str1):
    try:
        json.loads(str1)  # 字符串转化字典
    except ValueError:
        return False  # 不是json
    return True  # 是json


# 读取yaml\json文件
def read_config_data(file_path, file_type='yaml'):
    # 通过os模块获取项目的绝对路径，最终拼接文件名形成文件完整路径
    yaml = YAML()
    yaml.preserve_quotes = True
    yaml.width = 1000  # 设置足够的宽度避免换行
    yaml.indent(mapping=2, sequence=4, offset=2)
    absolute_file_path = os.path.join(get_pro_path(), file_path)
    with open(absolute_file_path, "r", encoding="utf-8") as f:
        if file_type == 'json':
            file_data = json.load(f)
        elif file_type == 'yaml':
            # file_data = yaml.load(f.read(), Loader=yaml.FullLoader)
            file_data = yaml.load(f.read())

    return file_data


# 修改yaml文件
def update_config_data(file_path, key_path: Union[str, List[str]], value):
    """更新 YAML 配置并保持原始格式"""
    yaml = YAML()
    yaml.preserve_quotes = True
    yaml.width = 1000  # 设置足够的宽度避免换行
    yaml.indent(mapping=2, sequence=4, offset=2)
    # 确保字符串值有双引号
    if isinstance(value, str):
        value = DoubleQuotedScalarString(value)
    # 规范化键路径为列表格式
    if isinstance(key_path, str):
        keys = key_path.split('.')
    else:
        keys = key_path
    # 通过os模块获取项目的绝对路径，最终拼接文件名形成文件完整路径
    absolute_file_path = os.path.join(get_pro_path(), file_path)
    config = read_config_data(absolute_file_path)
    # 遍历键路径，创建中间字典（如果需要）
    current = config
    # config[key] = value
    for i, key in enumerate(keys[:-1]):
        # 如果键不存在，创建新字典
        if key not in current:
            current[key] = {}
        # 如果键存在但不是字典，则抛出异常
        elif not isinstance(current[key], dict):
            raise ValueError(f"遇到非字典值，无法继续遍历!出错数据为： '{'.'.join(keys[:i + 1])}'")
        current = current[key]
    logger.warning(f"成功更新 {key_path} = {value}")
    # 设置最终键的值
    final_key = keys[-1]
    current[final_key] = value

    with open(absolute_file_path, "w", encoding="utf-8") as f:
        yaml.dump(config, f)


class GetExcelData:
    # 横向读取excel表格数据
    @staticmethod
    def get_excel_data_by_row(excel_dir, sheet_name, *args):
        """
        @param excel_dir:需要读取的excel表所在的目录相对路径,注意文件前面不加/
        @param sheet_name:需要读取的sheet表
        @param args: 需要读取的excel表的字段名，可以选择任意字段
        @return: 返回值是一个列表
        """
        res_list = []  # 存放表格数据结果
        real_excel_dir = os.path.join(get_pro_path(), excel_dir)
        work_book = xlrd.open_workbook(real_excel_dir, formatting_info=True)
        work_sheet = work_book.sheet_by_name(sheet_name)
        col_idex = []  # 存放需要获取列名对应的列
        for i in args:
            col_idex.append(work_sheet.row_values(0).index(i))  # 获取列名对应的下标
        col_data = work_sheet.col_values(colx=0, start_rowx=0)  # 获取第一列所有的数据

        rowx = 0  # 所读取表格行的初始值
        for one in col_data:  # 对第一列数据进行遍历
            row_data = []
            for num in col_idex:
                res = work_sheet.cell(rowx, num).value  # 获取所在行列的数值

                if is_json(res):
                    res = json.loads(work_sheet.cell(rowx, num).value)
                row_data.append(res)
            res_list.append(row_data)  # 获取所有符合要求的数据
            rowx += 1  # 行编号变化
        return res_list

    # 竖向读取excel表格数据
    @staticmethod
    def get_excel_data_by_col(excel_dir, sheet_name, *args):
        """
            @param excel_dir:需要读取的excel表所在的目录相对路径,注意文件前面不加/
            @param sheet_name:需要读取的sheet表
            @param args: 需要读取的excel表的字段名，可以选择任意字段
            @return: 返回值是一个字典
            """
        res_list = []  # 存放表格数据结果
        real_excel_dir = os.path.join(get_pro_path(), excel_dir)
        work_book = xlrd.open_workbook(real_excel_dir, formatting_info=True)
        work_sheet = work_book.sheet_by_name(sheet_name)
        col_idex = []  # 存放需要获取列名对应的列
        for i in args:
            col_idex.append(work_sheet.col_values(0).index(i))  # 获取列名对应的下标
        row_data = work_sheet.row_values(rowx=0, start_colx=1, )  # 获取第一行所有的数据
        col_key = work_sheet.col_values(colx=0, start_rowx=0, )  # 获取第一列所有的数据
        col = 1  # 所读取表格列的初始值
        for one in row_data:  # 对第一行数据进行遍历
            col_data = {}
            for num in col_idex:
                res = work_sheet.cell(num, col).value  # 获取所在行列的数值
                if res != '':  # 去掉为空的值
                    col_data[col_key[num]] = res
            if col_data != {}:
                res_list.append(col_data)  # 获取所有符合要求的数据
            col += 1  # 列编号变化
        return res_list


def get_excel_data(excel_dir, read_type, sheet_name, *args):
    global res
    excel = GetExcelData()
    if read_type == 'row':  # 横向读取excel数据
        res = excel.get_excel_data_by_row(excel_dir, sheet_name, *args)
    elif read_type == 'col':  # 竖向读取excel数据
        res = excel.get_excel_data_by_col(excel_dir, sheet_name, *args)
    return res


# 获取上传文件的路径
def upload_path(file_name):
    file_path = os.path.realpath(os.path.join(os.path.relpath(__file__),
                                              "../../files/" + file_name))
    return file_path


import os
import sys


def get_resource_dir(relative_dir):
    """
    获取资源目录的路径，优先使用外部目录，不存在则使用内部打包目录
    """
    try:
        # 判断是否在打包环境中
        is_frozen = getattr(sys, 'frozen', False)

        if is_frozen:
            # 打包环境：优先使用外部目录
            exe_dir = os.path.dirname(sys.executable)
            external_dir = os.path.join(exe_dir, relative_dir)

            if os.path.exists(external_dir):
                # logger.info(f"使用外部目录: {external_dir}")
                return external_dir
            else:
                # 外部目录不存在，使用内部打包目录
                internal_dir = os.path.join(sys._MEIPASS, relative_dir)
                # logger.info(f"使用内部目录: {internal_dir}")
                return internal_dir
        else:
            # 开发环境：使用基于当前文件位置的目录
            current_dir = os.path.dirname(os.path.abspath(__file__))
            project_root = os.path.dirname(current_dir)  # 上一级目录是项目根目录
            dev_dir = os.path.join(project_root, relative_dir)
            # logger.info(f"使用开发目录: {dev_dir}")
            return dev_dir

    except Exception as e:
        logger.info(f"获取资源目录时出错: {e}")


def get_exit_files(dir, file_name):
    """获取指定目录下与文件名匹配的文件列表"""
    # 获取正确的资源目录路径
    absolute_dir = get_resource_dir(dir)
    # logger.info(f"查找目录: {absolute_dir}")
    if os.path.exists(absolute_dir):
        files = os.listdir(absolute_dir)
        file_list = []
        for one in files:
            result = one.split('.')
            if file_name in result[0]:
                file_list.append(result[0] + '.' + result[1])
        # logger.info(f"目录中的文件: {files}")
        return file_list
    else:
        logger.error(f'目录 {dir} 不存在')
        return []



# def get_exit_files(dir, file_name):
#     """判断文件名是否存在"""
#     # 通过os模块获取项目的绝对路径，最终拼接文件名形成文件完整路径
#     """获取项目根路径，兼容打包环境"""
#     if getattr(sys, 'frozen', False):
#         # 打包后：返回.exe文件所在目录
#         exe_dir = os.path.dirname(sys.executable)
#         absolute_dir = os.path.join(exe_dir, dir)
#     else:
#         absolute_dir = os.path.join(get_pro_path(), dir)
#     if os.path.exists(absolute_dir):
#         files = os.listdir(absolute_dir)  # 列出当前目录下的所有文件信息
#         file_list = []
#         for one in files:
#             result = one.split('.')
#             if file_name in result[0]:
#                 file_list.append(result[0] + '.' + result[1])
#         return file_list
#     else:
#         logger.error(f'目录{dir}不存在')


if __name__ == '__main__':
    # data = read_config_data('env.yaml')
    # print(data)
    key = 'env'
    value = 'qa'
    # update_config_data('env.yaml', key, value)
    # update_config_data('configs/env_vars.yaml', key='user_edit', value=value)
    # print(data['uat']['login_info']['sp'])
    # res = get_excel_data_by_colum('./tool/data_config.xlsx', '企业开户', '企业角色','企业名称','开户方式', '开户状态', '统一社会信用代码', '关联母公司/挂靠企业', '法人姓名', '法人证件类型', '法人证件号码', '法人证件有效期', '法人手机号', '法人邮箱', '被授权人姓名', '被授权人手机号', '被授权人证件类型', '被授权人证件号码', '被授权人证件有效期', '被授权人邮箱')
    # res = get_excel_data('./tool/data_config.xlsx', 'col', '企业开户', '企业角色', '企业名称', '开户方式', '开户状态', '统一社会信用代码',
    #                      '关联母公司/挂靠企业', '法人姓名', '法人证件类型', '法人证件号码', '法人证件有效期', '法人手机号', '法人邮箱', '被授权人姓名',
    #                      '被授权人手机号', '被授权人证件类型', '被授权人证件号码', '被授权人证件有效期', '被授权人邮箱')
    # res = get_excel_data('./tool/data_config.xlsx', 'row', '企业开户', '字段名', '备注')
    # print(res)
    # res = upload_path('images/发票.png')
    # print(get_pro_path())
    # res = read_config_data('json', 'services/cust/cust.json')
    dir = 'files/images'
    file_name = '总公司'
    res = get_exit_files(dir, file_name)
    print(res)
