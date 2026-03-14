#!/usr/bin/python
# encoding=utf-8

import random
import string
import time


class RandomUser:
    """
    统一生成本次用例中需要用到的“用户信息”，保证一次用例运行内字段一致，
    但每次运行（或每条用例）都可以不一样。
    """

    def __init__(self) -> None:
        # 保证同一轮用例内的数据一致，只在 __init__ 里生成一次
        self.phone = self._gen_phone()
        self.username = self._gen_username()
        self.email = self._gen_email()
        self.name = self._gen_name()

    @staticmethod
    def _gen_phone(prefix: str = "187") -> str:
        """
        生成 11 位中国大陆手机号，支持配置号段前缀。
        """
        # prefix 已经占了若干位，这里补齐到 11 位
        remain = 11 - len(prefix)
        return prefix + "".join(random.choices("0123456789", k=remain))

    @staticmethod
    def _gen_username(prefix: str = "user") -> str:
        """
        生成 username，例如 user_20260313_x8f2
        """
        ts = time.strftime("%Y%m%d")
        rand = "".join(random.choices(string.ascii_lowercase + string.digits, k=4))
        return f"{prefix}_{ts}_{rand}"

    @staticmethod
    def _gen_email(domain: str = "example.com") -> str:
        """
        生成符合邮箱格式的字符串：xxx@example.com
        """
        ts = time.strftime("%Y%m%d")
        rand = "".join(random.choices(string.ascii_lowercase + string.digits, k=6))
        local = f"auto_{ts}_{rand}"
        return f"{local}@{domain}"

    @staticmethod
    def _gen_name() -> str:
        """
        简单模拟中文姓名（可按需替换/增强）。
        """
        last_names = ["张", "王", "李", "赵", "钱", "孙", "周", "吴", "郑", "冯"]
        first_names = ["测试", "监控", "自动化", "运维", "风控", "财务"]
        return random.choice(last_names) + random.choice(first_names)


