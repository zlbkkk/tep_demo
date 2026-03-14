# -*- coding: utf-8 -*-
"""
@Time  ： 2023/4/21 14:55
@Auth  ： huangliyu
@Email :huangliyu@linklogis.com
@Team  : 标品产品开发团队
@project ：MultiSTD
"""
import os
import sys
import traceback

from fixtures.fixture_env_vars import Vars
from utils.public import SerialNumberGenerator

project_root = os.path.dirname(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if project_root not in sys.path:
    sys.path.insert(0, project_root)
from utils.log import logger
from services.cust.cust_add import cust_add
from utils.create_data import data
from tool.read_params import read_params
from utils.time_stamp import TimeStamp
from services.gateway.login_fbp import login


def create_company(config_file):
    global company_info, cust_name
    cust_params = read_params('企业建档', config_file=config_file, )
    logger.info(f"读取的企业参数为：{cust_params}")
    logger.info(f"共{len(cust_params)}个企业")
    count = 0
    success_count = 0
    failed_count = 0
    # 添加错误信息收集列表
    error_messages = []
    gen = SerialNumberGenerator(digits=3)
    for param in cust_params:
        count += 1
        try:
            cust_status = param["custStatus"]
            display_name = cust_status['display_name']
            buildStatus = cust_status['status']
            logger.info(f"创建第{count}个企业信息，开户状态为：{display_name}")
            # 从param中获取cust_name和cust_cert_no
            cust_name = param.get("custName")
            cust_cert_no = param.get("certificationNo")
            isUsedCustNameAsprefix = param.get("isUsedCustNameAsprefix")
            # 根据param中是否存在对应键来决定使用param中的值还是自动生成的值
            user_info = {
                "author_name": param.get("author_name", data.create_name()),
                "author_card_no": param.get("author_card_no", data.create_id_card()),
                "author_phone": param.get("author_phone", data.create_phone()),
                "author_email": param.get("author_email", data.create_email()),
                "legal_name": param.get("legal_name", data.create_name()),
                "legal_card_no": param.get("legal_card_no", data.create_id_card()),
                "legal_phone": param.get("legal_phone", data.create_phone()),
                "legal_email": param.get("legal_email", data.create_email()),
            }
            # 根据需求逻辑处理cust_info
            if cust_name is None and cust_cert_no is None:
                cust_info = None
            else:
                if isUsedCustNameAsprefix and isUsedCustNameAsprefix == "Y":
                    CustNameAsprefix = cust_name
                else:
                    CustNameAsprefix = "产融造数企业"
                # 其中一个或两个有值，需要自动赋值缺失的值
                cust_info = {
                    "cust_name": (cust_name if cust_name is not None and isUsedCustNameAsprefix == "N"
                                  else CustNameAsprefix + TimeStamp.str_time() + gen.next()),
                    "cust_cert_no": (cust_cert_no if cust_cert_no is not None
                                     else data.generate_usci())
                }
            # 从param中移除已处理的参数，避免重复传递
            exclude_info_keys = ["author_name", "author_card_no", "author_phone", "author_email",
                                 "legal_name", "legal_card_no", "legal_phone", "legal_email", "cust_status",
                                 "custName", "certificationNo", "isUsedCustNameAsprefix"]
            for key in exclude_info_keys:
                param.pop(key, None)
            company_info = cust_add(
                company_info=cust_info,
                user_info=user_info,
                buildStatus=buildStatus,
                **param
            )

            logger.info(f"第{count}个企业造数成功")
            success_count += 1

        except Exception as e:
            logger.error(f"第{count}个企业造数出错: {str(e)}，跳过第{count}个企业，继续处理下一个企业")
            # 将错误信息保存到列表中，而不是直接打印
            error_info = f"第{count}个企业【{cust_name}】错误详情：\n{traceback.format_exc()}"
            error_messages.append(error_info)
            failed_count += 1
            # 继续处理下一个企业，不中断整个流程
            continue

    # 输出最终统计信息
    logger.info(f"企业建档完成！成功: {success_count}个，失败: {failed_count}个")
    if failed_count > 0:
        logger.warning(f"有{failed_count}个企业建档失败，请检查日志了解具体原因")
        # 输出所有保存的错误信息
        logger.error("=" * 50 + " 详细错误信息 " + "=" * 50)
        for i, error_msg in enumerate(error_messages, 1):
            logger.error(f"错误 {i}:")
            logger.error(error_msg)
            logger.error("-" * 30)
        logger.error("=" * 50 + " 错误信息结束 " + "=" * 50)


if __name__ == "__main__":
    run_dir = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
    print(run_dir)
    config_file = os.path.join(run_dir, 'data_config.xlsx')
    login.login(client="agw",
                dbtenantName='联易融自营租户',
                username="huangliyu2",
                password="Aa@123457")
    create_company(config_file)
