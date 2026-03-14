# coding=utf-8
'''
code for generate vehicle license
'''
from PIL import Image, ImageFont, ImageDraw
from utils.bussiness_license_entity import BusinessLicense
import random
from datetime import datetime
import datetime


# 生成营业执照
def bl_generator(bl_info, ch_font, scope_font, bk_img_path, save_path):
    im = Image.open(bk_img_path)  # 加载模板
    draw = ImageDraw.Draw(im)
    draw.text((1560, 1320), bl_info.get_uscc(), fill=(0, 0, 0), font=ch_font)
    draw.text((744, 1455), bl_info.get_corp_name(), fill=(49, 60, 80), font=ch_font)
    draw.text((744, 1550), bl_info.get_corp_type(), fill=(49, 60, 80), font=ch_font)
    draw.text((744, 1645), bl_info.get_addr(), fill=(49, 60, 80), font=ch_font)
    draw.text((744, 1740), bl_info.get_legal_rep(), fill=(49, 60, 80), font=ch_font)
    draw.text((744, 1835), bl_info.get_regist_capital(), fill=(49, 60, 80), font=ch_font)
    draw.text((744, 1930), bl_info.get_establish_date(), fill=(49, 60, 80), font=ch_font)
    draw.text((744, 2025), bl_info.get_business_term(), fill=(49, 60, 80), font=ch_font)
    start = 0
    loc = 2120
    business_scope = bl_info.get_business_scope()
    while start + 28 < len(business_scope):
        draw.text((744, loc), business_scope[start:start + 28], fill=(49, 60, 80), font=scope_font)
        start += 28
        loc += 60
    draw.text((744, loc), business_scope[start:], fill=(49, 60, 80), font=scope_font)
    year, month, day = bl_info.get_issue_date().split("-")
    draw.text((1543, 3040), year, fill=(49, 60, 80), font=ch_font)
    draw.text((1773, 3040), month, fill=(49, 60, 80), font=ch_font)
    draw.text((1962, 3040), day, fill=(49, 60, 80), font=ch_font)
    im.save(save_path, quality=95)


SOCIAL_CREDIT_CHECK_CODE_DICT = {
    '0': 0, '1': 1, '2': 2, '3': 3, '4': 4, '5': 5, '6': 6, '7': 7, '8': 8, '9': 9,
    'A': 10, 'B': 11, 'C': 12, 'D': 13, 'E': 14, 'F': 15, 'G': 16, 'H': 17, 'J': 18, 'K': 19, 'L': 20, 'M': 21, 'N': 22,
    'P': 23, 'Q': 24,
    'R': 25, 'T': 26, 'U': 27, 'W': 28, 'X': 29, 'Y': 30}

ORGANIZATION_CHECK_CODE_DICT = {
    '0': 0, '1': 1, '2': 2, '3': 3, '4': 4, '5': 5, '6': 6, '7': 7, '8': 8, '9': 9,
    'A': 10, 'B': 11, 'C': 12, 'D': 13, 'E': 14, 'F': 15, 'G': 16, 'H': 17, 'I': 18, 'J': 19, 'K': 20, 'L': 21, 'M': 22,
    'N': 23, 'O': 24, 'P': 25, 'Q': 26,
    'R': 27, 'S': 28, 'T': 29, 'U': 30, 'V': 31, 'W': 32, 'X': 33, 'Y': 34, 'Z': 35}


class CreditIdentifier(object):
    def CreateC9(self, code):
        # 第i位置上的加权因子
        weighting_factor = [3, 7, 9, 10, 5, 8, 4, 2]
        # 第9~17位为主体标识码(组织机构代码)
        organization_code = code[8:17]
        # 本体代码
        ontology_code = organization_code[0:8]
        # 生成校验码
        tmp_check_code = self.gen_check_code(
            weighting_factor, ontology_code, 11, ORGANIZATION_CHECK_CODE_DICT)
        return code[:16] + tmp_check_code

    def getSocialCreditCode(self, code):
        code = self.CreateC9(code[:16])
        # 第i位置上的加权因子
        weighting_factor = [1, 3, 9, 27, 19, 26, 16,
                            17, 20, 29, 25, 13, 8, 24, 10, 30, 28]
        # 本体代码
        ontology_code = code[0:17]
        # 计算校验码
        tmp_check_code = self.gen_check_code(
            weighting_factor, ontology_code, 31, SOCIAL_CREDIT_CHECK_CODE_DICT)
        return code[:17] + tmp_check_code

    def gen_check_code(self, weighting_factor, ontology_code, modulus, check_code_dict):
        total = 0
        for i in range(len(ontology_code)):
            if ontology_code[i].isdigit():
                total += int(ontology_code[i]) * weighting_factor[i]
            else:
                total += check_code_dict[ontology_code[i]
                         ] * weighting_factor[i]
        C9 = modulus - total % modulus
        C9 = 0 if C9 == 31 else C9
        C9 = list(check_code_dict.keys())[
            list(check_code_dict.values()).index(C9)]
        return C9

    def generate_16_digit_random_number(self):
        # 生成一个16位的随机数，其中剔除 I, O, Z, S, V 字符
        available_chars = '0123456789'
        first_char = random.choice(available_chars[:10])  # 第一个字符为数字
        remaining_chars = random.choices(available_chars, k=15)
        random_number = first_char + ''.join(remaining_chars)
        return random_number


def generate_companyname(company_basic_name='自动化测试生成的'):
    # 获取当前日期和时间
    now = datetime.datetime.now()

    # 格式化日期和时间
    formatted_timestamp = now.strftime("%Y%m%d%H%M%S")

    # 合成完整的企业名称
    companyname = f"{company_basic_name}{formatted_timestamp}"

    # 打印并返回企业名称
    print(companyname)
    return companyname


if __name__ == '__main__':
    codeHelper = CreditIdentifier()
    # 生成一个16位的随机码
    random_number = codeHelper.generate_16_digit_random_number()
    # 基于随机码生成统一社会信用代码
    social_credit_code = codeHelper.getSocialCreditCode(random_number)
    print(social_credit_code)
    # Load font
    font_size = 43
    ch_font = ImageFont.truetype('../../resource/font/simsun.ttf', font_size)  # 看不出上面的字体是啥，可根据需要自行切换
    scope_font = ImageFont.truetype('../../resource/font/simsun.ttf', 35)
    bk_img_path = "../../resource/bkimg/bl_empty.jpg"
    save_path = "../../files/templates/bl_res.jpg"
    bl_info = BusinessLicense(
        # 手动输入公司名称
        # corp_name="南京熊猫电子股份有限公司",
        # 手工填写统一社会信用代码
        # uscc="91320100134974572K",
        # 自动生成公司名称
        corp_name=generate_companyname(company_basic_name='丽玉的'),
        # 自动生成统一社会信用代码
        uscc=social_credit_code,
        corp_type="有限责任公司(自然人投资或控股)",
        regist_number=None,
        addr="广东省广州市天河区天河路123号",
        legal_rep="封兆宇",
        regist_capital="人民币1757.8130万元整",
        establish_date="2024年12月19日",
        validate_for="2050年12月18日",
        business_scope="体育用品、化妆品的销售，商务信息咨询，从事网络科技领域，计算机科技专业领域内的技术开发"
                       + "，技术转让，技术咨询,技术服务，计算机系统服务、设计、制作、代理、发布各类广告，体育赛事"
                       + "的策划，电子商务，电信业务，从事货物及技术的进出口业务。",
        issue_date="2018-12-20"
    )
    bl_generator(bl_info, ch_font, scope_font, bk_img_path, save_path)
