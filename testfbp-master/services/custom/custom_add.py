# -*- coding: utf-8 -*-
"""
@Time  ： 2025/8/1 17:06
@Auth  ： huangliyu
@Email :huangliyu@linklogis.com
@Team  : 产融平台
@project ：Fbp
"""
from fixtures.fixture_env_vars import Vars
from services.common.business_common import BusinessCommon
from services.cust.cust_add import data
from utils.log import logger
from utils.time_stamp import TimeStamp


class standarBuild(BusinessCommon):
    def crypto(self, payload):
        """报文加密接口"""
        __url = self.case_vars.domain['sp'] + "/openapi/mock/crypto"
        # __url = "https://beehive-scf.qhhrly.cn" + "/openapi/mock/crypto"
        response = self.request(
            method="post",
            url=__url,
            json=payload,
            verify=False)
        res = response.json()
        assert response.status_code == 200
        return res

    def uncrypto(self, payload):
        """报文解密接口"""
        __url = self.case_vars.domain['sp'] + "/openapi/mock/uncrypto"
        # __url = "https://beehive-scf.qhhrly.cn" + "/openapi/mock/uncrypto"

        response = self.request(
            method="post",
            url=__url,
            json=payload,
            verify=False)
        res = response.json()
        assert response.status_code == 200
        return res

    def independent(self, payload: dict, channel,is_upload_file="Y", is_encry="Y"):
        """自主建档标准接口,影像件必填"""
        __url = self.case_vars.domain['cloudpc'] + "/weccloud/cloud/std/cust/importCompanyInfo"
        if is_encry == "Y":
            if is_upload_file == "Y" and ("mediaFileList" not in payload.keys() or payload["mediaFileList"] == []):
                # 怡亚通：eascs  # 天合光能：trinasolar  赢合科技：yhkj  美团：app_bosc_shtl  深天马：tianma
                if channel == "eascs":
                    payload["mediaFileList"] = [
                        {
                            "fileName": "法人正面.png",
                            "filePath": "/upload/company/法人正面.png",
                            "fileType": "LEGAL_FRONT"
                        },
                        {
                            "fileName": "法人反面.png",
                            "filePath": "/upload/company/法人反面.png",
                            "fileType": "LEGAL_BACK"
                        },
                        {
                            "fileName": "联系人正面.png",
                            "filePath": "/upload/company/联系人正面.png",
                            "fileType": "AUTHORIZER_FRONT"
                        },
                        {
                            "fileName": "联系人反面.png",
                            "filePath": "/upload/company/联系人反面.png",
                            "fileType": "AUTHORIZER_BACK"
                        },
                        {
                            "fileName": "营业执照.png",
                            "filePath": "/upload/company/营业执照.png",
                            "fileType": "BUSINESS_LICENSE"
                        },
                        {
                            "fileName": "授权书.pdf",
                            "filePath": "/upload/company/授权书.pdf",
                            "fileType": "AUTHORIZATION_CERTIFICATE"
                        }
                    ]
                elif channel == "trinasolar":
                    payload["mediaFileList"] = [
                        {
                            "fileName": "法定代表人证件(人像面).jpg",
                            "filePath": "/upload/company/法定代表人证件(人像面).jpg",
                            "fileType": "LEGAL_FRONT"
                        },
                        {
                            "fileName": "法定代表人证件(国徽面).jpg",
                            "filePath": "/upload/company/法定代表人证件(国徽面).jpg",
                            "fileType": "LEGAL_BACK"
                        },
                        {
                            "fileName": "操作人证件(人像面).jpg",
                            "filePath": "/upload/company/操作人证件(人像面).jpg",
                            "fileType": "AUTHORIZER_FRONT"
                        },
                        {
                            "fileName": "操作人证件(国徽面).jpg",
                            "filePath": "/upload/company/操作人证件(国徽面).jpg",
                            "fileType": "AUTHORIZER_BACK"
                        },
                        {
                            "fileName": "营业执照.jpg",
                            "filePath": "/upload/company/营业执照.jpg",
                            "fileType": "BUSINESS_LICENSE"
                        },
                        {
                            "fileName": "shouquanshu.zip",
                            "filePath": "/upload/company/shouquanshu.zip",
                            "fileType": "AUTHORIZATION_CERTIFICATE"
                        },
                    ]
                elif channel == "app_bosc_shtl":
                    payload["mediaFileList"] = [{
                        "fileName": "法人正面.jpg",
                        "filePath": "/upload/company/法人正面.jpg",
                        "fileType": "LEGAL_FRONT"
                    },
                        {
                            "fileName": "法人反面.jpg",
                            "filePath": "/upload/company/法人反面.jpg",
                            "fileType": "LEGAL_BACK"
                        },
                        {
                            "fileName": "联系人正面.jpg",
                            "filePath": "/upload/company/联系人正面.jpg",
                            "fileType": "AUTHORIZER_FRONT"
                        },
                        {
                            "fileName": "联系人反面.jpg",
                            "filePath": "/upload/company/联系人反面.jpg",
                            "fileType": "AUTHORIZER_BACK"
                        },
                        {
                            "fileName": "bl_res.jpg",
                            "filePath": "/upload/company/营业执照.jpg",
                            "fileType": "BUSINESS_LICENSE"
                        },
                        {
                            "fileName": "授权书.pdf",
                            "filePath": "/upload/company/授权书.pdf",
                            "fileType": "AUTHORIZATION_CERTIFICATE"
                        }
                    ]
            encry_payload = self.crypto(payload)
        else:
            encry_payload = payload
        response = self.request(
            method="post",
            url=__url,
            json=encry_payload,
            verify=False)
        res = response.json()
        uncry_res = self.uncrypto(res)
        assert response.status_code == 200
        return uncry_res

    def importNonIndependentCompanyInfo(self, payload, channel, is_encry="Y"):
        """非自主建档标准接口"""
        __url = self.case_vars.domain['cloudpc'] + "/weccloud/cloud/std/cust/importNonIndependentCompanyInfo"
        if is_encry == "Y":
            if "mediaFileList" not in payload.keys() or payload["mediaFileList"] == []:
                # 怡亚通非自主建档影像件
                # 怡亚通：eascs  # 天合光能：trinasolar  赢合科技：yhkj  美团：app_bosc_shtl  深天马：tianma
                if channel == "eascs":
                    payload["mediaFileList"] = [
                        {
                            "fileName": "法人正面.png",
                            "filePath": "/upload/company/法人正面.png",
                            "fileType": "LEGAL_FRONT"
                        },
                        {
                            "fileName": "法人反面.png",
                            "filePath": "/upload/company/法人反面.png",
                            "fileType": "LEGAL_BACK"
                        },
                        {
                            "fileName": "联系人正面.png",
                            "filePath": "/upload/company/联系人正面.png",
                            "fileType": "AUTHORIZER_FRONT"
                        },
                        {
                            "fileName": "联系人反面.png",
                            "filePath": "/upload/company/联系人反面.png",
                            "fileType": "AUTHORIZER_BACK"
                        },
                        {
                            "fileName": "营业执照.png",
                            "filePath": "/upload/company/营业执照.png",
                            "fileType": "BUSINESS_LICENSE"
                        },
                        {
                            "fileName": "授权书.pdf",
                            "filePath": "/upload/company/授权书.pdf",
                            "fileType": "AUTHORIZATION_CERTIFICATE"
                        }
                    ]
                # 美团非自主建档影像件
                elif channel == "app_bosc_shtl":
                    payload["mediaFileList"] = [{
                        "fileName": "法人正面.jpg",
                        "filePath": "/upload/company/法人正面.jpg",
                        "fileType": "LEGAL_FRONT"
                    },
                        {
                            "fileName": "法人反面.jpg",
                            "filePath": "/upload/company/法人反面.jpg",
                            "fileType": "LEGAL_BACK"
                        },
                        {
                            "fileName": "联系人正面.jpg",
                            "filePath": "/upload/company/联系人正面.jpg",
                            "fileType": "AUTHORIZER_FRONT"
                        },
                        {
                            "fileName": "联系人反面.jpg",
                            "filePath": "/upload/company/联系人反面.jpg",
                            "fileType": "AUTHORIZER_BACK"
                        },
                        {
                            "fileName": "bl_res.jpg",
                            "filePath": "/upload/company/营业执照.jpg",
                            "fileType": "BUSINESS_LICENSE"
                        },
                        {
                            "fileName": "授权书.pdf",
                            "filePath": "/upload/company/授权书.pdf",
                            "fileType": "AUTHORIZATION_CERTIFICATE"
                        }
                    ]
                elif channel == "trinasolar":
                    payload["mediaFileList"] = [
                        {
                            "fileName": "法定代表人证件(人像面).jpg",
                            "filePath": "/upload/company/法定代表人证件(人像面).jpg",
                            "fileType": "LEGAL_FRONT"
                        },
                        {
                            "fileName": "法定代表人证件(国徽面).jpg",
                            "filePath": "/upload/company/法定代表人证件(国徽面).jpg",
                            "fileType": "LEGAL_BACK"
                        },
                        {
                            "fileName": "操作人证件(人像面).jpg",
                            "filePath": "/upload/company/操作人证件(人像面).jpg",
                            "fileType": "AUTHORIZER_FRONT"
                        },
                        {
                            "fileName": "操作人证件(国徽面).jpg",
                            "filePath": "/upload/company/操作人证件(国徽面).jpg",
                            "fileType": "AUTHORIZER_BACK"
                        },
                        {
                            "fileName": "营业执照.jpg",
                            "filePath": "/upload/company/营业执照.jpg",
                            "fileType": "BUSINESS_LICENSE"
                        },
                        {
                            "fileName": "企业授权及确认书.pdf",
                            "filePath": "/upload/company/企业授权及确认书.pdf",
                            "fileType": "AUTHORIZATION_CERTIFICATE"
                        },
                    ]
                else:
                    logger.error(f"暂无不支持该{channel}的非自主建档")
            encry_payload = self.crypto(payload)
        else:
            encry_payload = payload
        response = self.request(
            method="post",
            url=__url,
            json=encry_payload,
            verify=False)
        res = response.json()
        uncry_res = self.uncrypto(res)
        assert response.status_code == 200
        return uncry_res

    def queryCompanyStatus(self, payload, is_encry="Y"):
        """建档状态查询标准接口"""
        __url = self.case_vars.domain['cloudpc'] + "/weccloud/cloud/std/cust/queryCompanyStatus"
        if is_encry == "Y":
            encry_payload = self.crypto(payload)
        else:
            encry_payload = payload
        response = self.request(
            method="post",
            url=__url,
            json=encry_payload,
            verify=False)
        res = response.json()
        uncry_res = self.uncrypto(res)
        assert response.status_code == 200
        return uncry_res

    def batchQueryCompanyStatus(self, payload, is_encry="Y"):
        """批量建档状态查询标准接口"""
        __url = self.case_vars.domain['cloudpc'] + "/weccloud/cloud/std/cust/batchQueryCompanyStatus"
        if is_encry == "Y":
            encry_payload = self.crypto(payload)
        else:
            encry_payload = payload
        response = self.request(
            method="post",
            url=__url,
            json=encry_payload,
            verify=False)
        res = response.json()
        uncry_res = self.uncrypto(res)
        assert response.status_code == 200
        return uncry_res

    def companyArchive(self, payload, is_encry="Y"):
        """深天马建档推送接口"""
        __url = self.case_vars.domain['cloudpc'] + "/cloudpc-web/tianma/companyArchive"
        # __url = "https://beehive-cloudpc.hrlyit.com" + "/tianma/companyArchive"
        if is_encry == "Y":
            encry_payload = self.crypto(payload)
        else:
            encry_payload = payload
        response = self.request(
            method="post",
            url=__url,
            json=encry_payload,
            verify=False)
        res = response.json()
        uncry_res = self.uncrypto(res)
        assert response.status_code == 200
        return uncry_res

    def companyArchiveDetail(self, payload):
        """深天马建档推送接口"""
        # __url = self.case_vars.domain['cloudpc'] + "/gateway-web/xunYiLian/companyArchiveDetail"
        # __url = "https://b2b.tianma.cn:18081/b2b-test/b2b/LYRService/xunYiLian" + "/gateway-web/xunYiLian/companyArchiveDetail"
        __url = "https://b2b.tianma.cn:18081/b2b-test/b2b/LYRService/xunYiLian" + "/companyArchiveDetail"
        # if is_encry == "Y":
        #     encry_payload = self.crypto(payload)
        # else:
        #     encry_payload = payload
        response = self.request(
            method="post",
            url=__url,
            json=payload,
            verify=False)
        res = response.json()
        # uncry_res = self.uncrypto(res)
        assert response.status_code == 200
        return res


Build = standarBuild(Vars)
if __name__ == '__main__':
    from utils.public import SerialNumberGenerator, calculate_id_validity, chinese_to_pinyin

    gen = SerialNumberGenerator(digits=3)
    # 供应商：SPY
    # 核心企业：CE
    # 金融机构：CPT
    # 怡亚通：eascs  # 天合光能：trinasolar  赢合科技：yhkj  美团：app_bosc_shtl  深天马：tianma
    # companyName = "ly的美团自主建档供应推授权书" + gen.next()
    # companyName = "ly的怡亚通自主建档认证" + gen.next()
    companyName = "ly的天合光能自主建档推授权书" + gen.next()
    # companyName = "ly的赢合科技自主建档供应" + gen.next()
    socialUnifiedCode = data.generate_usci(cust_tp="B")
    # companyName = "ly的天马测试供应508"
    # socialUnifiedCode = "9160827880TTU0G595"
    companyType = "SPY"
    channel = "trinasolar"
    legalPersonName = data.create_name()
    legalPersonIdentifyIdNo = data.create_id_card()
    legal_date = calculate_id_validity(legalPersonIdentifyIdNo)
    legalPersonIdentifyExpireDate = legal_date["end"]
    legalPersonCellphone = data.create_phone()
    authorizerPersonName = data.create_name()
    authorizerPersonIdentifyIdNo = data.create_id_card()
    author_date = calculate_id_validity(legalPersonIdentifyIdNo)
    authorizerPersonIdentifyExpireDate = author_date["end"]
    authorizerPersonCellphone = data.create_phone()
    input_payload1 = {
        # "authStatus": "1",  # 仅天合光能需要传
        "projectName": "",
        "channel": channel,
        "companyType": companyType,
        "coreCompanyName": "ly的怡亚通核心",
        "coreSocialUnifiedCode": "91134145TXWC4CWA02",
        "companyName": companyName,
        "socialUnifiedCode": socialUnifiedCode,
        "busiLicenseExpireDate": "2060-01-01",
        "regAddr": "中国广东",
        "foundedDate": "2010-01-01",
        "regCity": "深圳市",
        "regProvince": "广东省",
        "legalPersonName": legalPersonName,
        "legalPersonIdentifyType": "CRTP0001",
        "legalPersonIdentifyIdNo": legalPersonIdentifyIdNo,
        "legalPersonIdentifyExpireDate": legalPersonIdentifyExpireDate,
        "legalPersonCellphone": legalPersonCellphone,
        "authorizerPersonName": authorizerPersonName,
        "authorizerPersonIdentifyIdNo": authorizerPersonIdentifyIdNo,
        "authorizerPersonIdentifyExpireDate": authorizerPersonIdentifyExpireDate,
        "authorizerPersonCellphone": authorizerPersonCellphone,
        "authorizerPersonEmail": data.create_email(),
        "bankAccountName": "怡亚通银行卡",
        "bankAccountNo": "551060413044163578",
        "unitedBankNumber": "103224031227",
    }
    # input_payload1={"authorizerPersonCellphone":"19123225957","authorizerPersonEmail":"19123225957@qq.com","authorizerPersonIdentifyExpireDate":1786032000000,"authorizerPersonIdentifyIdNo":"410400194607030057","authorizerPersonIdentifyType":"CRTP0001","authorizerPersonName":"李四","bankAccountName":"深圳前海微企区块链科技有限公司","bankAccountNo":"755937149210401","busiLicenseExpireDate":1786032000000,"channel":"eascs","companyFormerName":"怡亚通项目测试57","companyName":"怡亚通项目测试57","companyType":"CE","coreCompanyName":"怡亚通项目测试57","coreSocialUnifiedCode":"91440300279398406U","englishCompanyName":"yytTest57","foundedDate":1753977600000,"id":242,"legalPersonCellphone":"19123225957","legalPersonIdentifyExpireDate":1786032000000,"legalPersonIdentifyIdNo":"410400194607030057","legalPersonIdentifyType":"CRTP0001","legalPersonName":"李四","mediaFileList":[{"fileName":"abb73b74dd2a491dbd1879ead5baf022.png","filePath":"/upload/company/2025-08-11/abb73b74dd2a491dbd1879ead5baf022.png","fileType":"AUTHORIZATION_CERTIFICATE"},{"fileName":"b7331ac34d2e46eeb477c0d6dcd7cea3.png","filePath":"/upload/company/2025-08-11/b7331ac34d2e46eeb477c0d6dcd7cea3.png","fileType":"BUSINESS_LICENSE"},{"fileName":"a58cca7805694590a2ff525c56b87e43.png","filePath":"/upload/company/2025-08-11/a58cca7805694590a2ff525c56b87e43.png","fileType":"LEGAL_FRONT"},{"fileName":"8e22c525438743c1b5138ff3333c8262.png","filePath":"/upload/company/2025-08-11/8e22c525438743c1b5138ff3333c8262.png","fileType":"LEGAL_BACK"},{"fileName":"58cf606bb2b14d8584525e0d67cd05a5.png","filePath":"/upload/company/2025-08-11/58cf606bb2b14d8584525e0d67cd05a5.png","fileType":"AUTHORIZER_FRONT"},{"fileName":"060e1c8d139f407cb42effa59a2c1f4e.png","filePath":"/upload/company/2025-08-11/060e1c8d139f407cb42effa59a2c1f4e.png","fileType":"AUTHORIZER_BACK"}],"projectName":"怡亚通项目ly","regAddr":"XXX地址","regCity":"北京市","regProvince":"北京市","socialUnifiedCode":"410400194607030057","unitedBankNumber":"308584001032"}
    authorizerPersonEmail = data.create_email()
    authorizerPersonEnglishName = chinese_to_pinyin(authorizerPersonName)
    legalPersonEnglishName = chinese_to_pinyin(legalPersonName)
    englishCompanyName = chinese_to_pinyin(companyName)
    companyName_tianma = "hst的天马测试供应" + gen.next()
    # companyName_tianma = "ly的天马测试供应406"
    shentianma = {
        # "projectName": "",
        # "projectName": "讯易链通用001-44",
        "coreSocialUnifiedCode": "914403001921834459",  # qa核心企业统一社会信用代码
        "specifityCptSocialUnifiedCode": "91564192W0ALDYW5KQ",  # qa非中信银行资金方统一社会信用代码
        # "specifityCptSocialUnifiedCode": "112233445566778888",             # qa中信银行资金方统一社会信用代码
        # "projectName": "深天马--迅易链项目",
        # "coreSocialUnifiedCode": "569729838157195417",  # uat核心企业统一社会信用代码
        # "specifityCptSocialUnifiedCode": "91440300X191179543",             # uat非中信资金方统一社会信用代码
        "companyName": companyName_tianma,
        "socialUnifiedCode": socialUnifiedCode,
        "companyType": companyType,
        "authorizerPersonCellphone": authorizerPersonCellphone,
        # "authorizerPersonCellphone": "13271883075",
        "authorizerPersonEmail": authorizerPersonEmail,
        "authorizerPersonEnglishName": authorizerPersonEnglishName,
        "authorizerPersonIdentifyExpireDate": authorizerPersonIdentifyExpireDate,
        "authorizerPersonIdentifyIdNo": authorizerPersonIdentifyIdNo,
        "authorizerPersonIdentifyType": "CRTP0001",
        "authorizerPersonName": authorizerPersonName,
        "legalPersonCellphone": legalPersonCellphone,
        "legalPersonEnglishName": legalPersonEnglishName,
        "legalPersonIdentifyExpireDate": legalPersonIdentifyExpireDate,
        "legalPersonIdentifyIdNo": legalPersonIdentifyIdNo,
        "legalPersonIdentifyType": "CRTP0001",
        "legalPersonName": legalPersonName,
        "bankAccountName": companyName_tianma,
        "bankAccountNo": data.create_credit_card_number(),
        "busiLicenseExpireDate": "2050-08-25",
        "cityCode": "25",
        "companyFormerName": companyName_tianma,
        "englishCompanyName": englishCompanyName,
        "foundedCountry": "中国",
        "foundedCountryEn": "china",
        "foundedDate": "2025-06-25",
        "interestRate": "0.2",
        "provinceCode": "440000",
        "regAddr": data.create_adress(),
        "regCity": "深圳市",
        "regProvince": "广东省",
        "serialNo": TimeStamp.str_time(),
        "shortName": "dd",
        "unitedBankNumber": "103224031227",
        "channel": "tianma"
    }

    # res = Build.crypto(payload=payload)
    if channel == 'trinasolar':
        input_payload1["authStatus"] = "1"
    uncrypto = {"data": "cgLL2iKDnDxGvsYONezeG0LctIevof75UzOhAxlSwrpTw16yybX8LjNAGi7FN9U+",
                "signature": "nCdETwTxQ1eKuvaBOja7X/rsyC2qBbN2x5STW9RNyGH7EP8e7e9A6Eq1XR+eYzEvWpkpQX1cd46DfgJUhCP6U7TlMITjRV/udXvCwXcpwYTW+gDBJo38gfjExbuCoyODJj6r51eU9UpCmO/1pgsqYM4u9SKqn+C23ZII0KnX488=",
                "channel": "yhkj", "version": "1.0.0",
                "key": "nlqNmMtfxx4EicYIb40S5Qsvd9FGxgUJLku4XHt/bolPbi6OhTwAT/tmpGtFoVTNIjx3GgEFVSUik+5/vl/00/OQRhiVbOFcGi+Ge585pvnHeC/YmWiPDk6zjTfO0AcqzIjo8YjdW/m6ZGqnQk9O/29KWqrlQ3MCf/GJeNe5SK4=",
                "timestamp": "20250811110247", "serialNo": "3d5fc416-f542-4c5c-86a1-c1b5bc901074"}
    # res2 = Build.uncrypto(payload=uncrypto)
    # 标准接口（怡亚通、天合光能、赢合科技）自主建档
    # input2 = {
    #     "data": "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",
    #     "signature": "nMUw2ZqtyNKkT3y6v9X8R0/9Fdi76YB3BzWXbBoOPjiCGFi7cDxJhnGt4reM6YCn4O1M9ZAqGn3SwG2gNup+dUlZ9AMpdnD6xlvqEudE6DSEzts/iRk6Nv1vdfzo5RRu+Bv+g7zmymogx3Edj06Nujyhtc4EfVM71hzBR2P+CRU=",
    #     "channel": "trinasolar", "version": "1.0.0",
    #     "key": "S5r2sb1VQVhhiUuDlwb/Ago8Vqij8vicOR7ZdhDy4OTtajwwNGUdALgG06t+VljLjSxcfh0QV6ifTTlTnUXVanEGpLltOVpft6ZcB7aBgEMnp7XZ8KJsoP4u+pQzt1Sn85s4MlWSsu5D1+thXd8v1vh9TXTeAv6CQ75kJ0lD91k=",
    #     "timestamp": "20250811113243", "serialNo": "52ab8b0d-d1c8-4f0e-bef4-1e8071f3ca4d"}
    # res3 = Build.independent(payload=input2, is_upload_file="N")
    res3 = Build.independent(payload=input_payload1, channel=channel,is_upload_file="Y")
    # 标准接口（怡亚通、天合光能、赢合科技）非自主建档
    # res3 = Build.importNonIndependentCompanyInfo(payload=input_payload1, channel=channel)
    # 深天马定制化建档接口
    # res3 = Build.companyArchive(payload=shentianma,is_encry="Y")

    shentianma_detail = {
        "data": "{\"authorizerPersonCellphone\":\"15629122716\",\"authorizerPersonEmail\":\"sunyanquan@linklogis.com\",\"authorizerPersonEnglishName\":\"Li\",\"authorizerPersonIdentifyExpireDate\":\"9999-12-31\",\"authorizerPersonIdentifyIdNo\":\"150124196012073271\",\"authorizerPersonIdentifyType\":\"CRET_ID\",\"authorizerPersonName\":\"李思敏\",\"bankAccountName\":\"有研亿金新材料有限公司\",\"bankAccountNo\":\"89709787970797\",\"busiLicenseExpireDate\":\"2050-12-18\",\"companyFormerName\":\"\",\"companyName\":\"有研亿金新材料有限公司\",\"englishCompanyName\":\"You Yan Yi Jin Xin Cai Liao You Xian Gong Si\",\"foundedCountry\":\"中国\",\"foundedCountryEn\":\"china\",\"foundedDate\":\"2024-12-19\",\"legalPersonCellphone\":\"18023456800\",\"legalPersonEnglishName\":\"Lv\",\"legalPersonIdentifyExpireDate\":\"2045-08-16\",\"legalPersonIdentifyIdNo\":\"338340198907101043\",\"legalPersonIdentifyType\":\"CRTP0001\",\"legalPersonName\":\"吕保国\",\"mediaFileList\":[{\"fileName\":\"download/20250821/有研亿金新材料有限公司_法人身份证正面_202508211516024864544.jpg\",\"filePath\":\"/tmp/fbp/91110000722661900N/20250821152325/202508211516024864544.jpg\",\"fileType\":\"LEGAL_FRONT\"},{\"fileName\":\"download/20250821/有研亿金新材料有限公司_法人身份证反面_202508211516071856662.jpg\",\"filePath\":\"/tmp/fbp/91110000722661900N/20250821152325/202508211516071856662.jpg\",\"fileType\":\"LEGAL_BACK\"},{\"fileName\":\"download/20250821/有研亿金新材料有限公司_联系人身份证正面_202508211518104068725.jpg\",\"filePath\":\"/tmp/fbp/91110000722661900N/20250821152325/202508211518104068725.jpg\",\"fileType\":\"AUTHORIZER_FRONT\"},{\"fileName\":\"download/20250821/有研亿金新材料有限公司_联系人身份证反面_202508211518198587206.jpg\",\"filePath\":\"/tmp/fbp/91110000722661900N/20250821152325/202508211518198587206.jpg\",\"fileType\":\"AUTHORIZER_BACK\"},{\"fileName\":\"download/20250821/有研亿金新材料有限公司_企业授权及确认书_202508211521072141064.pdf\",\"filePath\":\"/tmp/fbp/91110000722661900N/20250821152325/202508211521072141064.pdf\",\"fileType\":\"AUTHORIZATION_CERTIFICATE\"}],\"projectName\":\"深天马--迅易链项目\",\"provinceCode\":\"440000\",\"regAddr\":\"内蒙古自治区凤兰县沈北新长春街N座184792\",\"regCity\":\"深圳市\",\"regProvince\":\"广东省\",\"respMsg\":\"\",\"socialUnifiedCode\":\"91110000722661900N\",\"status\":\"pass\",\"unitedBankNumber\":\"103\"}",
        "dataType": "JSON", "fromSystemCode": "101LYR", "ouZone": "OU_TMSH", "requestTime": "2025-08-21 15:23:25",
        "serviceInterfaceCode": "ESBLYR_W0001", "toInterfaceCode": "LYR_W0001",
        "url": "companyArchiveDetail?appId=app_XunYiLian_20220222&signature=c08287dcda4f81ee5da5204b40a3cdd6c502d49776867e3b85b32eb3f910498f×tamp=1755761005936&nonce=1755761005936"}
    # res3 = Build.companyArchiveDetail(payload=shentianma_detail)
    companyName2 = "ly的天马测试供应508"
    socialUnifiedCode2 = "9160827880TTU0G595"
    query_payload = {
        "channel": channel,
        "companyType": "SPY",
        "companyName": companyName2,
        "socialUnifiedCode": socialUnifiedCode2
    }
    # 单个建档查询
    # res4 = Build.queryCompanyStatus(payload=query_payload)
    channel2 = channel
    # batch_query_payload = {
    #     "channel": channel,
    #     "data": [
    #         {
    #             "channel": channel,
    #             "companyType": "SPY",
    #             "companyName": "广州益机机械设备有限公司",
    #             "socialUnifiedCode": "91440101070165871X"
    #         },
    #         {
    #             "channel": channel,
    #             "companyType": "SPY",
    #             "companyName": "广州市茂鑫五金塑料制造有限公司",
    #             "socialUnifiedCode": "91440101MA5AM1UQ1D"
    #         }
    #     ]
    # }
    # batch_query_payload ={"data":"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","signature":"X/L3hQG7ZMgq3EVf/JVFVNkQtsd+7tF+Y5rprihKkNjXp1jf/HXZXidhM8Xfa/gbwEfGh0gn3lRFM4lXCA4ax40XcxzYs675rl2xyBBmWK/+pZupGLAMZx/9BTvyuvFbkpG9+CWKkFukyj9X96hoC/JT36m/p5RGKCkfvKmKkXc=","channel":"yhkj","version":"1.0.0","key":"p49/uR3DLGN3AExPYKkHoioJHu5MQj3i2mZFa98C/Q2ZdkvFpnQSxZ2Wj5XJXaRxahQnaUt5jCMJazR0f/IrBTOTq0SO018BP6SGN1MzODycC5yj3kUvFlKghs1CEPTtwwFduDIsyB3A+unBR+/arUFkVupW5ln46GhwQBTprV0=","timestamp":"20250812115148","serialNo":"b11add7e-c256-4f16-9229-72d807abb979"}
    batch_query_payload = [
        {
            "channel": channel,
            "companyType": "SPY",
            "companyName": "广州益机机械设备有限公司",
            "socialUnifiedCode": "91440101070165871X"
        },
        {
            "channel": channel,
            "companyType": "SPY",
            "companyName": "广州市茂鑫五金塑料制造有限公司",
            "socialUnifiedCode": "91440101MA5AM1UQ1D"
        }
    ]
    # 批量建档查询
    # res5 = Build.batchQueryCompanyStatus(payload=batch_query_payload)
