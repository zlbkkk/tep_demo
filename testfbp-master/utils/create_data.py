#!/usr/bin/python
# encoding=utf-8
import string

from faker import Faker
import random


class CreateData:
    def __init__(self):
        self.fake = Faker(locale='zh_CN')

    # 手机号
    def create_phone(self):
        phone = self.fake.phone_number()
        return phone

    # 身份证号
    def create_id_card(self):
        id_card = self.fake.ssn(min_age=18, max_age=90)
        return id_card

    # 姓名
    def create_name(self):
        name = self.fake.name()
        return name

    # 地址
    def create_adress(self):
        address = self.fake.address()
        return address

    # 邮箱
    def create_email(self):
        email = self.fake.company_email()

        return email

    # # 公司名称
    def create_company_name(self):
        city_list = ['合肥市', '芜湖市', '蚌埠市', '淮南市', '马鞍山市', '淮北市', '铜陵市', '安庆市', '黄山市', '滁州市', '阜阳市', '宿州市', '六安市', '亳州市',
                     '池州市', '宣城市', '澳门', '北京市市辖区', '重庆市市辖区', '福州市', '厦门市', '莆田市', '三明市', '泉州市', '漳州市', '南平市', '龙岩市',
                     '宁德市', '兰州市', '嘉峪关市', '金昌市', '白银市', '天水市', '武威市', '张掖市', '平凉市', '酒泉市', '庆阳市', '定西市', '陇南市',
                     '临夏回族自治州', '甘南藏族自治州', '广州市', '韶关市', '深圳市', '珠海市', '汕头市', '佛山市', '江门市', '湛江市', '茂名市', '肇庆市', '惠州市',
                     '梅州市', '汕尾市', '河源市', '阳江市', '清远市', '东莞市', '中山市', '潮州市', '揭阳市', '云浮市', '南宁市', '柳州市', '桂林市', '梧州市',
                     '北海市', '防城港市', '钦州市', '贵港市', '玉林市', '百色市', '贺州市', '河池市', '来宾市', '崇左市', '贵阳市', '六盘水市', '遵义市', '安顺市',
                     '毕节市', '铜仁市', '黔西南布依族苗族自治州', '黔东南苗族侗族自治州', '黔南布依族苗族自治州']
        while True:
            company_name = random.choice(city_list) + self.fake.company()
            for s in company_name:  # 判断公司名称是否包含数字
                if s.isdigit():
                    continue
            else:
                break
        return company_name

    # 银行卡卡号
    def create_credit_card_number(self):
        credit_card_number = self.fake.credit_card_number(card_type=None)
        return credit_card_number

    BASE_CODE_ARRAY = list("0123456789ABCDEFGHJKLMNPQRTUWXY")

    def get_check_code_char(self, check_code):
        if not (0 <= check_code < len(self.BASE_CODE_ARRAY)):
            raise ValueError(f"Invalid check code: {check_code}")
        return self.BASE_CODE_ARRAY[check_code]

    def calculate_check_code(self, base_code):
        # 权重因子（GB 32100-2015 标准）
        weights = [1, 3, 9, 27, 19, 26, 16, 17, 20, 29, 25, 13, 8, 24, 10, 30, 28]

        # 字符映射表（0-9对应0-9，A-Z对应10-35，排除I、O、S、V、Z）
        char_map = {}
        idx = 0
        for c in (string.digits + string.ascii_uppercase):
            if c in {'I', 'O', 'S', 'V', 'Z'}:
                continue
            char_map[c] = idx
            idx += 1

        total = 0
        for i, char in enumerate(base_code):
            total += char_map[char] * weights[i]

        check_code = 31 - (total % 31)
        if check_code == 31:
            check_code = 0  # 确保check_code在有效范围内
        return self.get_check_code_char(check_code)

        # 统一信用代码

    def generate_usci(self, cust_tp="B"):
        """
        cust_tp:P-个人,B-企业,G-个体工商户
        """
        # 第1位：登记管理部门代码（1-9）
        # first_char = str(random.randint(1, 9))
        first_char = "9"
        # 第2位：机构类别代码（1-9）
        # second_char = str(random.randint(1, 9))
        if cust_tp == "B":
            second_char = "1"
        elif cust_tp == "G":
            second_char = "2"
        else:
            second_char = str(random.randint(1, 9))
        # 第3-8位：行政区划码（6位数字）
        area_code = ''.join(random.choices(string.digits, k=6))

        # 第9-17位：主体标识码（9位，排除I、O、S、V、Z）
        valid_chars = (string.digits +
                       string.ascii_uppercase.replace('I', '')
                       .replace('O', '')
                       .replace('S', '')
                       .replace('V', '')
                       .replace('Z', ''))
        main_code = ''.join(random.choices(valid_chars, k=9))

        base_code = first_char + second_char + area_code + main_code
        check_code = self.calculate_check_code(base_code)
        return base_code + check_code

    # 生成指定位数的随机数字
    def create_random_num(self, n):
        return ''.join([str(random.randint(0, 9)) for _ in range(n)])

    def create_cert_passport(self):
        # 生成中国护照，其护照号码由1个字母和8位数字组成，其中字母为E或G，数字为随机生成
        letters = ['E', 'G']
        passport_number = random.choice(letters) + str(random.randint(10000000, 99999999))
        return passport_number

    def create_cert_taiwan(self):
        # 台胞证号码由一个字母和11位数字组成，其中字母为X或者Y，数字为随机生成
        letters = ['X', 'Y']
        taiwan_resident_number = random.choice(letters) + str(random.randint(10000000000, 99999999999))
        return taiwan_resident_number

    def create_cert_HK_and_macau_pass(self):
        # 港澳通行证号码由一个字母和10位数字组成，其中字母为H、M或者L，数字为随机生成。
        letters = ['H', 'M', 'L']
        hk_mc_pass_number = random.choice(letters) + str(random.randint(100000000, 999999999))
        return hk_mc_pass_number

    def create_cert_green_card(self):
        # 外国人永久居住证号码由一个字母和10位数字组成，其中字母为A、B、C、D、E、F、G、H、J、K、L、N、P、R、S、T、W、X、Y或者Z，数字为随机生成
        letters = ['A', 'B', 'C', 'D', 'E', 'F', 'G', 'H', 'J', 'K', 'L', 'N', 'P', 'R', 'S', 'T', 'W', 'X', 'Y', 'Z']
        foreigner_permanent_residence_number = random.choice(letters) + str(random.randint(1000000000, 9999999999))
        return foreigner_permanent_residence_number


data = CreateData()
if __name__ == '__main__':
    u = CreateData()
    # res = u.create_adress()
    # res = 'f'+u.create_random_num_letters(num=2, letters=5)
    # print(res)
    # res = u.create_cert_HK_and_macau_pass()
    res = u.generate_usci(cust_tp="G")
    print(res)
    # 批量获取手机号
    # def get_phone(num):
    #     i = 0
    #     phone_list = []
    #     while True:
    #         phone = u.create_phone()
    #         phone_list.append(phone)
    #         i += 1
    #         if i==100:
    #             break
    #     return phone_list
    # phone_list = get_phone(101)
    # phone_string='，'.join(str(num) for num in phone_list)
    # print(phone_string)

    # 批量获取邮箱账号
    # def get_email(num):
    #     i = 0
    #     email_list = []
    #     while True:
    #         email = u.create_email()
    #         email_list.append(email)
    #         i += 1
    #         if i==100:
    #             break
    #     return email_list
    # email_list = get_email(101)
    # email_string='，'.join(str(num) for num in email_list)
    # print(email_string)
