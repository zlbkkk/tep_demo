# -*- coding: utf-8 -*-
"""
@Time  ： 2025/5/11 14:25
@Auth  ： huangliyu
@Email :huangliyu@linklogis.com
@Team  : 研发二部
@project ：TestFbp
"""
import logging
from datetime import datetime
import random
from services.common.gen_license import create_idcard, create_busi_license
from utils.public import deep_replace, calculate_id_validity, chinese_to_pinyin
from utils.create_data import data
from utils.file_handle import read_config_data
from utils.time_stamp import TimeStamp

create_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')


def gen_cust_info(step, build_type, companyTypes: list, company_info: dict = None, user_info: dict = None,
                  is_head_company="Y",
                  **kwargs):
    """
    自动生成企业信息
    @param step: 生成企业信息的节点
    @param companyTypes: 企业角色类型，需要传入一个列表对象
    @param is_head_company: 是否总公司，在第二步填写企业资料信息时，总分公司传参不同
    @return:
    """
    if step == 1:
        # 第一步生成企业基本信息：
        # 读取初始数据（只解析一次）
        if build_type == "简易认证":
            company_info1 = read_config_data(file_type='json', file_path='services/cust/init_cust_info_simple.json')
        else:
            company_info1 = read_config_data(file_type='json', file_path='services/cust/init_cust_info1.json')
        # 对一些必要参数做自动化处理
        if user_info is None:
            user_info = {
                "author_name": data.create_name(),
                "author_card_no": data.create_id_card(),
                "author_phone": data.create_phone(),
                "author_email": data.create_email(),
                "legal_name": data.create_name(),
                "legal_card_no": data.create_id_card(),
                "legal_phone": data.create_phone(),
                "legal_email": data.create_email(),
            }
        if company_info is None:
            company_info = {
                "cust_name": "产融造数企业" + TimeStamp.str_time(),
                "cust_cert_no": data.generate_usci(),
            }
        legal_card_info = create_idcard(input_name=user_info["legal_name"], input_idn=user_info["legal_card_no"],
                                        front_filename='法定代表人证件(人像面).jpg',
                                        back_filename='法定代表人证件(国徽面).jpg',
                                        subdir='files/images',
                                        is_exe_add_cust="Y"
                                        )
        author_card_info = create_idcard(input_name=user_info["author_name"], input_idn=user_info["author_card_no"],
                                         front_filename='操作人证件(人像面).jpg',
                                         back_filename='操作人证件(国徽面).jpg',
                                         subdir='files/images',
                                         is_exe_add_cust="Y"
                                         )
        create_busi_license(uscc=company_info["cust_cert_no"], filename='营业执照.jpg',
                            company_name=company_info["cust_name"], subdir='files/images',
                            is_exe_add_cust="Y"
                            )
        # 单次递归完成所有替换
        deep_replace(company_info1, old_value='cust_name', new_value=company_info["cust_name"])
        deep_replace(company_info1, old_value='cust_cert_no', new_value=company_info["cust_cert_no"])
        deep_replace(company_info1, old_value='author_name', new_value=author_card_info['name'])
        deep_replace(company_info1, old_value='author_phone', new_value=user_info["author_phone"])
        deep_replace(company_info1, old_value='author_email', new_value=user_info["author_email"])
        deep_replace(company_info1, old_value='author_card_no', new_value=author_card_info["cardNo"])
        certificationExpire = calculate_id_validity(author_card_info["cardNo"])
        author_birth_date = certificationExpire["birth_date"]
        del certificationExpire["birth_date"]
        deep_replace(company_info1, key_target='certificationExpire', key_value=certificationExpire)  # 修改被授权人身份证有效期
        deep_replace(company_info1, key_target='enName', key_value=chinese_to_pinyin(user_info["author_name"][0]))
        deep_replace(company_info1, key_target='enNameEnd', key_value=chinese_to_pinyin(user_info["author_name"][1:]))
        deep_replace(company_info1, key_target='birthDate', key_value=author_birth_date)
        deep_replace(company_info1, key_target='custCompanyType', key_value=companyTypes)
        deep_replace(company_info1, key_target='companyType', key_value=companyTypes[0])
        deep_replace(company_info1, key_target='legalName', key_value=legal_card_info['name'])
        deep_replace(company_info1, key_target='legalCertificationNo', key_value=legal_card_info['cardNo'])
        legalTimePermanent = calculate_id_validity(legal_card_info['cardNo'])
        leagal_birth_date = legalTimePermanent["birth_date"]
        del legalTimePermanent["birth_date"]
        deep_replace(company_info1, key_target='legalTimePermanent', key_value=legalTimePermanent)  # 修改法人身份证有效期
        deep_replace(company_info1, key_target='legalPhone', key_value=user_info["legal_phone"])
        deep_replace(company_info1, key_target='legalEmail', key_value=user_info["legal_email"])
        deep_replace(company_info1, key_target='legalBirthDate', key_value=leagal_birth_date)
        deep_replace(company_info1, key_target='legalNameEnglish',
                     key_value=chinese_to_pinyin(user_info["legal_name"][0]))
        deep_replace(company_info1, key_target='legalNameEnglishEnd',
                     key_value=chinese_to_pinyin(user_info["legal_name"][1:]))
        deep_replace(company_info1, key_target='headCompany', key_value=is_head_company)
        bizCustType = ['国有企业', '集体企业', '联营企业', '有限责任公司', '股份有限公司', '股份合作制企业', '个体户合伙企业']
        deep_replace(company_info1, key_target='bizCustType', key_value=random.choice(bizCustType))

        # # 解包传入的参数转化为字典，用传入的参数覆盖掉预先设置的参数值
        exclude_key_list = ["buildType", ""]
        for k, v in kwargs.items():
            if k not in exclude_key_list:
                company_info1 = deep_replace(company_info1, key_target=k, key_value=v)
        return company_info1
    elif step == 2:
        """
        第二步时，is_head_company必传,Y表示总公司，N表示分公司
        """
        if is_head_company == "Y":
            # 第二步生成企业资料信息(总公司)：
            # 读取初始数据
            company_info2 = read_config_data(file_type='json', file_path='services/cust/init_cust_info2_zong.json')
        else:
            # 第二步生成企业资料信息(分公司)：
            # 读取初始数据
            company_info2 = read_config_data(file_type='json', file_path='services/cust/init_cust_info2_fen.json')
            head_company_name = "产融造数总公司" + TimeStamp.str_time()
            head_cust_cert_no = data.generate_usci()
            create_busi_license(uscc=head_cust_cert_no, filename='总公司营业执照.jpg', company_name=head_company_name,
                                subdir='files/images',
                                is_exe_add_cust="Y"
            )
            head_id_number = data.create_id_card()
            head_legal_card_info = create_idcard(input_name=data.create_name(), input_idn=head_id_number,
                                                 front_filename='总公司法定代表人证件(人像面).jpg',
                                                 back_filename='总公司法定代表人证件(国徽面).jpg',
                                                 subdir='files/images',
                                                 is_exe_add_cust="Y"
                                                 )
            deep_replace(company_info2, key_target='name', key_value=head_company_name)
            deep_replace(company_info2, key_target='certificationNo', key_value=head_cust_cert_no)
            deep_replace(company_info2, key_target='custEnglishName', key_value=head_company_name)
            deep_replace(company_info2, key_target='custShortName', key_value=chinese_to_pinyin(head_company_name))
            deep_replace(company_info2, key_target='custEnglishShortName',
                         key_value=chinese_to_pinyin(head_company_name))
            deep_replace(company_info2, key_target='legalName', key_value=head_legal_card_info['name'])
            deep_replace(company_info2, key_target='legalPhone', key_value=data.create_phone())
            deep_replace(company_info2, key_target='legalCertificationNo', key_value=head_id_number)
            head_legal_TimePermanent = calculate_id_validity(head_id_number)
            birth_date = head_legal_TimePermanent["birth_date"]
            del head_legal_TimePermanent["birth_date"]
            deep_replace(company_info2, key_target='legalTimePermanent',
                         key_value=head_legal_TimePermanent)  # 修改总公司法人身份证有效期
            deep_replace(company_info2, key_target='legalEnglishFirstName',
                         key_value=chinese_to_pinyin(head_legal_card_info['name'][0]))
            deep_replace(company_info2, key_target='legalEnglishSecName',
                         key_value=chinese_to_pinyin(head_legal_card_info['name'][1:]))
            deep_replace(company_info2, key_target='legalBirthDate', key_value=birth_date)
        return company_info2
    elif step == 3:
        # 第三步步生成银行账号信息：
        # 读取初始数据
        company_info3 = read_config_data(file_type='json', file_path='services/cust/init_cust_info3.json')
        company_info3 = deep_replace(company_info3, key_target='accountNo',
                                     key_value=data.create_credit_card_number())
        return company_info3
    elif step == 4:
        # 第四步步生成银行账号信息：
        # 读取初始数据
        company_info4 = read_config_data(file_type='json', file_path='services/cust/init_cust_info4.json')
        return company_info4
    else:
        logging.warning(f"不存在的step:{step},请检查")


if __name__ == '__main__':
    # LoginAgw(Vars).login()
    companyTypes = ["SUPPLIER"]
    res = gen_cust_info(step=1, companyTypes=companyTypes)
    print(res)
