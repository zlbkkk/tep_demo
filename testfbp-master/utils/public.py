# -*- coding: utf-8 -*-
"""
@Time  ： 2025/5/27 12:54
@Auth  ： huangliyu
@Email :huangliyu@linklogis.com
@Team  : 产融平台
@project ：Fbp
"""
import json
import string
from datetime import datetime, timedelta
import re
import random
from pypinyin import pinyin, lazy_pinyin, Style


def chinese_to_pinyin(text, style='normal'):
    """
    将中文转换为拼音

    参数:
        text: 要转换的中文字符串
        style: 拼音风格，可选值:
            'normal' - 默认风格，不带声调(默认)
            'tone' - 带声调
            'initials' - 声母
            'first' - 首字母风格

    返回:
        拼音字符串或列表
    """
    if style == 'normal':
        return ''.join(lazy_pinyin(text))
    elif style == 'tone':
        return ''.join([''.join(item) for item in pinyin(text, style=Style.TONE)])
    elif style == 'initials':
        return ''.join([''.join(item) for item in pinyin(text, style=Style.INITIALS)])
    elif style == 'first':
        return ''.join([''.join(item) for item in pinyin(text, style=Style.FIRST_LETTER)])
    else:
        return ''.join(lazy_pinyin(text))


def calculate_id_validity(id_number):
    """根据身份证号码计算有效期"""
    # 验证身份证格式（18位）
    if not re.match(r'^\d{17}[\dXx]$', id_number):
        raise ValueError("无效的身份证号码格式")

    # 提取出生日期（第7-14位，格式YYYYMMDD）
    birth_date_str = id_number[6:14]
    try:
        birth_date = datetime.strptime(birth_date_str, "%Y%m%d")
    except ValueError:
        raise ValueError("身份证包含无效的出生日期")

    today = datetime.today()

    # 计算周岁年龄
    age = today.year - birth_date.year
    if (today.month, today.day) < (birth_date.month, birth_date.day):
        age -= 1

    # 设置有效期开始日期为今天
    today = datetime.now()
    start_date = today.strftime("%Y-%m-%d")

    # 根据年龄计算有效期
    if age < 16:
        end_date = (today + timedelta(days=5 * 365)).strftime("%Y-%m-%d")
        status = "NO"
    elif 16 <= age <= 25:
        end_date = (today + timedelta(days=10 * 365)).strftime("%Y-%m-%d")
        status = "NO"
    elif 26 <= age <= 45:
        end_date = (today + timedelta(days=20 * 365)).strftime("%Y-%m-%d")
        status = "NO"
    else:  # >46岁
        # start_date = "1900-01-01"
        end_date = "9999-12-31"  # 长期有效期
        # end_date = "长期"  # 长期有效期
        status = "YES"

    return {
        "status": status,
        "start": start_date,
        "end": end_date,
        "birth_date": str(birth_date.strftime("%Y-%m-%d"))
    }


def generate_random_key(letters, num):
    """生成6位小写字母+2位数字的随机组合（顺序随机）"""
    # 生成指定letters个小写字母和指定num个数字
    letters = random.choices(string.ascii_lowercase, k=letters)
    digits = random.choices(string.digits, k=num)
    # 合并并打乱顺序
    combined = letters + digits
    random.shuffle(combined)
    # 拼接为最终结果
    return ''.join(combined)


def deep_replace(data, old_value=None, new_value=None, key_target=None, key_value=None):
    """
    递归遍历并修改数据（合并 replace_id_in_json 和 replace_all_keys 的功能）
    :param data: 要处理的数据（dict/list）
    :param old_value: 要替换的旧值（字符串匹配）
    :param new_value: 替换的新值
    :param key_target: 要匹配的键名
    :param key_value: 键名匹配时的替换值
    """
    if isinstance(data, dict):
        for key, value in list(data.items()):
            # 处理键名匹配
            if key_target is not None and key == key_target:
                if key == 'key':
                    data[key] = 'f' + generate_random_key(letters=5, num=2)
                else:
                    data[key] = key_value

            # 处理值匹配（确保 old_value 不是 None）
            if isinstance(value, str):
                if old_value is not None and value == old_value:
                    data[key] = new_value
                elif key == "url" and old_value is not None and old_value in value:
                    data[key] = value.replace(old_value, new_value)

            # 递归处理子结构
            if isinstance(value, (dict, list)):
                deep_replace(value, old_value, new_value, key_target, key_value)

    elif isinstance(data, list):
        for item in data:
            if isinstance(item, (dict, list)):
                deep_replace(item, old_value, new_value, key_target, key_value)
    return data


def find_all_values_by_key(data, target_key):
    """
    递归查找字典或列表中所有匹配目标key的值
    :param data: 要搜索的数据(字典或列表)
    :param target_key: 要查找的key
    :return: 所有匹配值的列表
    """
    results = []

    if isinstance(data, dict):
        for key, value in data.items():
            if key == target_key:
                results.append(value)
            # 递归搜索value
            results.extend(find_all_values_by_key(value, target_key))
    elif isinstance(data, (list, tuple)):
        for item in data:
            results.extend(find_all_values_by_key(item, target_key))

    return results


def transform_value(value, replace_str):
    """转换包含replace_str的字符串值"""
    if isinstance(value, str):
        try:
            parsed = json.loads(value)
            if isinstance(parsed, dict) and replace_str in parsed:
                return parsed["dictParam"]
        except json.JSONDecodeError:
            pass
    return value


def process_data(data, replace_str):
    """递归处理JSON数据"""
    if isinstance(data, dict):
        return {key: process_data(transform_value(value, replace_str), replace_str) for key, value in data.items()}
    elif isinstance(data, list):
        return [process_data(item, replace_str) for item in data]
    return data


class SerialNumberGenerator:
    def __init__(self, digits=3, start=None):
        """
        初始化编号生成器
        :param digits: 编号位数
        :param start: 起始编号(可选)，不指定则随机生成
        """
        self.digits = digits
        if start is None:
            # 随机生成1到10^digits-1之间的数作为起始点
            self.current = random.randint(1, 10 ** digits - 1)
        else:
            self.current = start

    def next(self):
        """获取下一个编号"""
        num = self.current
        self.current += 1
        return f"{num:0{self.digits}d}"

    def peek(self):
        """查看当前编号但不递增"""
        return f"{self.current:0{self.digits}d}"


gen = SerialNumberGenerator(digits=3, start=0)
