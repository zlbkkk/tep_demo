# -*- coding: utf-8 -*-
"""
@Time  ： 2022/12/29 11:34
@Auth  ： huanngliyu
@Email :huangliyu@linklogis.com
@Team  : 标品产品开发团队
@project ：gjbl
@File ：time_stamp.py
@IDE ：PyCharm
"""
# !/usr/bin/python3
# -*- coding:utf-8 -*-

import time
import datetime
import uuid


class TimeStamp:
    @staticmethod
    def raw_time():
        raw_time = time.time()
        return raw_time  # 原始时间数据

    @staticmethod
    def sec_time():
        sec_time = int(time.time())
        return sec_time  # 秒级时间戳(10位)

    @staticmethod
    def ms_time():
        ms_time = int(round(time.time() * 1000))
        return ms_time  # 毫秒级时间戳(13位)

    @staticmethod
    def mic_time():
        mic_time = int(round(time.time() * 1000000))
        return mic_time  # 微秒级时间戳(16位)

    @staticmethod
    def str_time():
        str_time = datetime.datetime.now().strftime('%Y%m%d%H%M%S')
        return str_time  # 年月日时分秒时间格式

    @staticmethod
    def date_time():
        str_time = datetime.datetime.now().strftime('%Y%m%d')
        return str_time  # 年月日时间格式


if __name__ == '__main__':
    # print(datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
    # time=TimeStamp.raw_time()
    # from datetime import datetime
    # now = datetime.now()
    #
    # milliseconds = now.microsecond // 1000
    #
    # formatted_time = now.strftime("%Y-%m-%dT%H:%M:%S") + f".{milliseconds:03d}"

    print(TimeStamp.sec_time())