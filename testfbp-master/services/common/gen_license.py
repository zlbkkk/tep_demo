# -*- coding: utf-8 -*-
"""
@Time  ： 2025/4/17 18:52
@Auth  ： huangliyu
@Email :huangliyu@linklogis.com
@Team  : 产融平台
@project ：Fbp
"""
import datetime
import os
import random
import sys
from PIL import ImageFont

from services.common.gen_business_license import CreditIdentifier, generate_companyname, bl_generator
from services.common.gen_idcard3 import generate_id_card, generate_name, generator
from utils.bussiness_license_entity import BusinessLicense
from utils.create_data import CreateData
from utils.file_handle import get_pro_path
from utils.idcard_entity import IDCard

data = CreateData()
create_time = datetime.datetime.now().strftime('%Y%m%d')
original_dir = get_pro_path()


def get_save_path(filename=None, subdir='image_res', is_exe_add_cust="N"):
    """ 获取文件保存路径（适配打包环境） """
    if getattr(sys, 'frozen', False):
        if is_exe_add_cust == "Y":
            base_dir = get_pro_path()
        else:
            # 打包后：保存到.exe同级目录
            base_dir = os.path.dirname(sys.executable)
    else:
        # 开发环境：保存到当前脚本所在目录
        base_dir = original_dir
        # 创建子目录
    target_dir = os.path.join(base_dir, subdir)
    os.makedirs(target_dir, exist_ok=True)
    # 拼接完整路径
    if filename is not None:
        save_path = os.path.join(target_dir, filename)
    else:
        save_path = os.path.join(target_dir)
    return save_path


def create_busi_license(uscc=None, company_name=None, filename=None, subdir='image_res', is_exe_add_cust="N"):
    codeHelper = CreditIdentifier()
    # 生成一个16位的随机码
    random_number = codeHelper.generate_16_digit_random_number()
    if uscc is None:
        # 基于随机码生成统一社会信用代码
        uscc = codeHelper.getSocialCreditCode(random_number)
    if company_name is None:
        company_name = generate_companyname(company_basic_name='产融造数生成的企业')
    # Load font

    font_size = 43
    ch_font = ImageFont.truetype(f'{original_dir}/resource/font/simsun.ttf', font_size)  # 看不出上面的字体是啥，可根据需要自行切换
    scope_font = ImageFont.truetype(f'{original_dir}/resource/font/simsun.ttf', 35)
    bk_img_path = f'{original_dir}/resource/bkimg/bl_empty.jpg'
    if filename is None:
        filename = company_name + '_' + create_time + '_' + uscc + ".jpg"
    else:
        filename = filename
    save_path = get_save_path(filename, subdir, is_exe_add_cust=is_exe_add_cust)
    bl_info = BusinessLicense(
        corp_name=company_name,
        uscc=uscc,
        corp_type="有限责任公司(自然人投资或控股)",
        regist_number=None,
        addr=data.create_adress(),
        legal_rep=data.create_name(),
        regist_capital="人民币1757.8130万元整",
        establish_date="2024年12月19日",
        validate_for="2050年12月18日",
        business_scope="体育用品、化妆品的销售，商务信息咨询，从事网络科技领域，计算机科技专业领域内的技术开发"
                       + "，技术转让，技术咨询,技术服务，计算机系统服务、设计、制作、代理、发布各类广告，体育赛事"
                       + "的策划，电子商务，电信业务，从事货物及技术的进出口业务。",
        issue_date="2018-12-20"
    )
    bl_generator(bl_info, ch_font, scope_font, bk_img_path, save_path)


def create_idcard(input_name=None, input_idn=None, front_filename=None, back_filename=None, subdir='image_res',
                  is_exe_add_cust="N"):
    font_path = os.path.join(original_dir, 'resource', 'font', 'hei.ttf')
    name_font = ImageFont.truetype(font_path, 72)
    other_font = ImageFont.truetype(font_path, 60)
    bdate_font = ImageFont.truetype(os.path.join(original_dir, 'resource', 'font', 'fzhei.ttf'), 60)
    id_font = ImageFont.truetype(os.path.join(original_dir, 'resource', 'font', 'ocrb10bt.ttf'), 72)
    random_sex = random.randint(0, 1)  # 随机生成男(1)或女(0)
    if random_sex == "1":
        id = generate_id_card("M")
    else:
        id = generate_id_card("F")
    provinceName = "广东省"
    cityName = "深圳市"
    addr = data.create_adress()
    # 随机生成姓名
    name = generate_name()
    nation = "汉族"
    idcard = IDCard(name, nation, addr, id, provinceName, cityName)
    idcard_empty_path = os.path.join(original_dir, 'resource', 'bkimg', 'idcard_empty.png')
    idcard_photo_path = os.path.join(original_dir, 'resource', 'bkimg', 'idcard_avatar.png')
    bk_path = os.path.join(original_dir, 'resource', 'bkimg', 'black.jpg')
    idcard_save_dir = get_save_path(subdir=subdir, is_exe_add_cust=is_exe_add_cust)
    generator(idcard, name_font, other_font, bdate_font, id_font, idcard_empty_path,
              idcard_photo_path, idcard_save_dir, bk_path, input_name=input_name,
              input_idn=input_idn, front_filename=front_filename, back_filename=back_filename)
    card_info = {
        "name": input_name,
        "cardNo": input_idn,
    }

    # 确保文件完全写入
    if front_filename:
        front_path = os.path.join(idcard_save_dir, front_filename)
        if os.path.exists(front_path):
            try:
                with open(front_path, 'ab') as f:
                    f.flush()
                    os.fsync(f.fileno())
            except (OSError, AttributeError):
                # Windows环境下可能不支持fsync，忽略错误
                pass

    return card_info


if __name__ == "__main__":
    print(original_dir)
    # create_idcard(input_name=None, input_idn=None,front_filename='法定代表人证件(人像面).jpg', back_filename='法定代表人证件(国徽面).jpg', subdir='files/images')
    # create_idcard(input_name=None, input_idn=None,front_filename='操作人证件(人像面).jpg', back_filename='操作人证件(国徽面).jpg', subdir='files/images')
    # create_idcard(input_name='户好', input_idn='21010219830912783X', front_filename='户好.jpg', back_filename='户好2.jpg',
    #               subdir='files/images')
    create_idcard(input_name="何洁", input_idn="210102199406178473", front_filename='正面1.jpg', back_filename='反面1.jpg',
                  subdir='files/test')
    # create_idcard(input_name="吕保国", input_idn=None, front_filename='正面2.jpg', back_filename='反面2.jpg',
    #               subdir='files/test')
    # legal = create_idcard(input_name='张丽娜', input_idn='44030119880807133X', front_filename='张丽娜.jpg',
    #                       back_filename='张丽娜.jpg',
    #                       subdir='files/images')
    # print(legal['name'])
    create_idcard(input_name=None, input_idn=None, front_filename='正面1.jpg', back_filename='反面1.jpg',
                  subdir='files/test')

    create_busi_license(uscc='12540000MB0X83061P', company_name='ly的怡亚通非自主建档认证推授权书768', filename='营业执照测试.jpg',
                        subdir='files/test')
