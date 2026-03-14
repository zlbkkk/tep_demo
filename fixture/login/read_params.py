# -*- coding: utf-8 -*-
"""
@Time    : 2023/5/25 11:30
@Author  : huangliyu
@Email   : huangliyu@linklogis.com
@Team  : 标品产品质量管理团队
@project ：MultiSTD
"""
import os
import sys

from fixture.login.file_handle import get_excel_data, read_config_data

params_ref = read_config_data('configs/params_ref.yaml')
run_dir = os.path.dirname(os.path.realpath(sys.argv[0]))
config_file = os.path.join(run_dir, 'data_config.xlsx')


def read_params(sheet_name, config_file=config_file):
    """读取表格入参并转化为英文参数"""
    params_ref_key = params_ref[sheet_name]['key']
    params_ref_value = params_ref[sheet_name]['value']
    params_key = tuple(params_ref_key.keys())

    # 从 Excel 读取数据
    params_list = get_excel_data(config_file, 'col', sheet_name, *params_key)

    def normalize_value(val):
        """
        规范化值：将 float 类型的整数转换为字符串
        例如：18045435411.0 -> '18045435411'
        """
        if val is None:
            return val
        # 如果是 float 类型且是整数（没有小数部分），转换为字符串去掉小数点
        if isinstance(val, float):
            if val.is_integer():
                return str(int(val))
            # 如果是小数，保持原样
            return val
        return val

    res = []
    for param in params_list:
        param_dict = {}
        for chinese_key, value in param.items():
            # 如果中文键不在映射表中，跳过（保持与原逻辑一致）
            if chinese_key not in params_ref_key:
                continue

            # 获取对应的英文键名
            english_key = params_ref_key[chinese_key]

            # 规范化值（处理 float 类型的整数）
            normalized_value = normalize_value(value)

            # 如果值在 value 映射表中，使用映射后的值
            # 注意：需要同时检查原始值和规范化后的值，因为映射表中可能是字符串
            if value in params_ref_value:
                param_dict[english_key] = params_ref_value[value]
            elif normalized_value in params_ref_value:
                param_dict[english_key] = params_ref_value[normalized_value]
            else:
                # 如果值不在映射表中，且不包含"传"字，直接使用原值
                # 将 value 转换为字符串进行检查，避免 float 类型报错
                if normalized_value is not None:
                    value_str = str(normalized_value)
                else:
                    value_str = ''
                if '传' not in value_str:
                    # 使用规范化后的值（去掉小数点）
                    param_dict[english_key] = normalized_value

        # 只有当 param_dict 不为空时才添加到结果中
        if param_dict:
            res.append(param_dict)

    return res


# if __name__ == '__main__':
#     data = read_params('企业建档')
#     print(f'读取的参数为:\r\n{data}')
#     print(f'总数为:\r\n{len(data)}')
#     assert data is not None
