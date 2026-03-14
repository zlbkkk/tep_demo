# -*- coding: utf-8 -*-
"""
@Time  ： 2025/4/3 10:04
@Auth  ： huangliyu
@Email :huangliyu@linklogis.com
@Team  : 产融平台
@project ：Fbp
"""
import datetime
import json
import random
import sys

from fixtures.fixture_env_vars import Vars, db_fbp
from services.common.business_common import BusinessCommon

from utils.create_data import CreateData
from utils.log import logger
from utils.public import gen
from utils.time_stamp import TimeStamp
from datetime import datetime


class platFee(BusinessCommon):
    def freeze(self, custName, projectName, amount=None):
        """
        冻结接口
        """
        # 获取当前接口的初始化数据信息，从interface_info.yaml读取
        interface = self.case_vars.interface_info[self.__class__.__name__][sys._getframe().f_code.co_name]
        # logger.info(interface)
        __url = self.case_vars.domain['beehive'] + interface['url']
        now = datetime.now()
        payload = interface['body']
        orderNo = CreateData().create_random_num(19)
        payload['businessNo'] = orderNo
        self.get_tenant_info_by_project(projectName)
        tenant_info = self.case_vars.get("tenant_info")
        projectCode = tenant_info["project_id"]
        dbTenantCode = tenant_info["db_tenant_code"]
        productCode = tenant_info["platform_product_code"]
        sql2 = f"select id from lowcode_pplatform.cust_company_info cci where cci.name ='{custName}' and cci.db_tenant_code='{dbTenantCode}'"
        custId = db_fbp.execute_sql(sql2)[0][0]
        payload["data"]["custId"] = custId
        if amount is None:
            amount = round(random.uniform(0.01, 0.05), 2)
        payload["data"]["orderAmt"] = amount
        payload["data"]["orderNo"] = orderNo
        payload["data"]["payOrderNo"] = CreateData().create_random_num(19)
        payload["data"]["platBsnOrderNo"] = orderNo
        if productCode == 'ACFLOW':
            busi_sys = 'auto讯易链服务费'
            raw_assetNo = "XYL-"+TimeStamp.str_time()+gen.next()
        else:
            busi_sys = 'auto线上保理服务费'
            raw_assetNo = "BL-"+TimeStamp.str_time()

        payload["data"]["busiSumry"] = f'{busi_sys}-{raw_assetNo}-{orderNo}'
        req = "bee-bocomE" + TimeStamp.str_time()
        payload["data"]["serNo"] = req
        payload["data"]["projectName"] = projectName
        payload["data"]["projectCode"] = projectCode
        milliseconds = now.microsecond // 1000
        formatted_time = now.strftime("%Y-%m-%dT%H:%M:%S") + f".{milliseconds:03d}"
        payload["data"]["txdSendTime"] = formatted_time
        payload["data"]["txnDate"] = now.strftime("%Y-%m-%d")
        payload["dbTenantCode"] = dbTenantCode
        payload["reqSn"] = req
        payload["productCode"] = productCode
        res = self.request(
            method=interface['method'],
            url=__url,
            json=payload,
            headers={'Cookie': self.case_vars.get('pc_cookie')},
            verify=False)
        assert res.json()['data']['msg'] == "成功"
        assert res.json()['data']['code'] == "200"
        return payload

    def pay(self, custName, projectName, amount=None, freeze_data=None,is_auto_freeze='Y'):
        """
        付款接口
        """
        # 获取当前接口的初始化数据信息，从interface_info.yaml读取
        interface = self.case_vars.interface_info[self.__class__.__name__][sys._getframe().f_code.co_name]
        # logger.info(interface)
        __url = self.case_vars.domain['beehive'] + interface['url']
        now = datetime.now()
        if is_auto_freeze == 'Y':
            freeze_data = self.freeze(custName=custName, amount=amount, projectName=projectName)
        else:
            freeze_data = freeze_data
        payload = interface['body']
        payload['businessNo'] = freeze_data["data"]["orderNo"]
        payload["data"]["bsnSumry"] = freeze_data["data"]["busiSumry"]
        payload["data"]["custId"] = freeze_data["data"]["custId"]
        payload["data"]["payOrderNo"] = freeze_data["data"]["payOrderNo"]
        orderNo = freeze_data["data"]["orderNo"]
        payload["data"]["platBsnOrderNo"] = orderNo
        payload["data"]["txnInf"]["orderNo"] = orderNo
        payload["data"]["txnInf"]["ordrAmt"] = freeze_data["data"]["orderAmt"]
        payload["data"]["projectName"] = freeze_data["data"]["projectName"]
        payload["data"]["projectCode"] = freeze_data["data"]["projectCode"]
        payload["dbTenantCode"] = freeze_data["dbTenantCode"]
        req = "bee-bocomE" + TimeStamp.str_time()
        payload["data"]["serNo"] = req
        payload["reqSn"] = req
        payload["productCode"] = freeze_data["productCode"]
        milliseconds = now.microsecond // 1000
        formatted_time = now.strftime("%Y-%m-%dT%H:%M:%S") + f".{milliseconds:03d}"
        payload["data"]["txnSendTme"] = formatted_time
        payload["data"]["txnDt"] = now.strftime("%Y-%m-%d")
        res = self.request(
            method=interface['method'],
            url=__url,
            json=payload,
            headers={'Cookie': self.case_vars.get('pc_cookie')},
            verify=False)
        assert res.json()['data']['msg'] == "成功"
        assert res.json()['data']['code'] == "200"
        return res.json()

    #
    def refund(self, custName, projectName, amount=None, freeze_data=None,is_auto_freeze='Y'):
        """
        退款接口
        """
        # 获取当前接口的初始化数据信息，从interface_info.yaml读取
        interface = self.case_vars.interface_info[self.__class__.__name__][sys._getframe().f_code.co_name]
        __url = self.case_vars.domain['beehive'] + interface['url']
        print(__url)
        if is_auto_freeze == 'Y':
            freeze_data = self.freeze(custName=custName, amount=amount, projectName=projectName)
        else:
            freeze_data = freeze_data
        payload = freeze_data
        del payload["data"]["orderAmt"]
        del payload["data"]["txnCcy"]
        now = datetime.now()
        milliseconds = now.microsecond // 1000
        formatted_time = now.strftime("%Y-%m-%dT%H:%M:%S") + f".{milliseconds:03d}"
        payload["data"]["txdSendTme"] = formatted_time
        payload["data"]["txnDt"] = now.strftime("%Y-%m-%d")
        req = "bee-bocomE" + TimeStamp.str_time()
        payload["data"]["serNo"] = req
        payload["reqSn"] = req
        payload["productCode"] = freeze_data["productCode"]
        res = self.request(
            method=interface['method'],
            url=__url,
            json=payload,
            headers={'Cookie': self.case_vars.get('pc_cookie')},
            verify=False)
        return res.text


Fee = platFee(Vars)
if __name__ == '__main__':
    from services.gateway.login_fbp import login

    login.login(client="pc", dbtenanantName='联易融自营租户', username="18902345589", password="Aa@123456")
    # res2 = Fee.freeze(custName='玉的交e保贴牌测试供应', amount=None, projectName='ly的测试项目（产融新建）1112')
    # 线上保理
    # res2 = Fee.pay(custName='玉的交e保贴牌测试供应', projectName='ly的测试项目（产融新建）1112', is_auto_freeze="Y")
    # 讯易链
    res2 = Fee.pay(custName='玉的交e保贴牌测试供应', projectName='ly的自营租户交e保测试项目', is_auto_freeze="Y")
    # res2 = Fee.refund(custName='玉的交e保贴牌测试供应', projectName='ly的测试项目（产融新建）1112', is_auto_freeze="Y")
    # uat
    # res2 = Fee.pay(custName='交e保贴牌测试供应', projectName='ly的贴牌交e保测试项目', is_auto_freeze="Y")
    logger.info(res2)

    file_path = "D:/项目资料/17-产融平台/性能测试/压测脚本"


    def get_freeze_data(num, file_name):
        with open(file_name, 'r+', encoding='utf-8') as f:
            f.truncate()
            count = 0
            while count < num:
                count += 1
                freeze_data = Fee.freeze(custName='交e保变更测试供应二', projectName='ly的交e保测试项目【修改】需重算服务费')
                orderNo = freeze_data["data"]["orderNo"]
                payOrderNo = freeze_data["data"]["payOrderNo"]
                orderAmt = freeze_data["data"]["orderAmt"]
                f.write(str(orderNo) + ',' + str(payOrderNo) + ',' + str(orderAmt) + '\n')
            f.close()

    # get_freeze_data(num=20, file_name=fr'{file_path}/freeze_data.txt')
