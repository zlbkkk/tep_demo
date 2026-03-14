#!/usr/bin/python
# encoding=utf-8
"""
@Time  ： 2025/6/13 11:54
@Auth  ： huangliyu
@Email :huangliyu@linklogis.com
@Team  : 研发二部
@project ：TestFbp
"""
import os
import time

from fixtures.fixture_env_vars import Vars
from fixtures.base_fixtrue import BaseRequest
from requests_toolbelt import MultipartEncoder
from utils.file_handle import get_pro_path

project_dir = get_pro_path()
video_path = os.path.join(project_dir, 'files', 'video', 'face_video.mp4')


class FaceVerify(BaseRequest):
    def buildCustUserFaceVerifyParamDTO(self, businessKey):
        """查询人脸识别参数信息"""
        __url = self.case_vars.domain[
                    'ops'] + "/operation-platform-web/external/verify/custFaceVerify/buildCustUserFaceVerifyParamDTO"
        payload = {"businessKey": businessKey,
                   }
        myheaders = {
            'Cookie': f"token={self.case_vars.get('pc_token')}",
        }
        response = self.request(
            method="post",
            url=__url,
            json=payload,
            headers=myheaders,
            verify=False)
        res = response.json()
        assert res['code'] == '200'
        assert res['message'] == '成功'
        face_info_config = res['data']
        self.case_vars.put('face_info_config', face_info_config)
        llsAppId = face_info_config['llsAppId']
        llsSessionId = face_info_config['llsSessionId']
        llsBusiAppId = face_info_config['llsBusiAppId']
        self.case_vars.put('appId', llsAppId)
        self.case_vars.put('lls-busi-app-id', llsBusiAppId)
        self.case_vars.put('lls-sessionid', llsSessionId)

    def skin(self):
        __url = self.case_vars.domain['face'] + "/face-web/face/skin"
        payload = {"appId": self.case_vars.get('lls-busi-app-id'),
                   "versionNo": "1.10.0",
                   }
        myheaders = {
            'lls-app-id': self.case_vars.get('appId'),
            'lls-busi-app-id': self.case_vars.get('lls-busi-app-id'),
            'lls-sessionid': self.case_vars.get('lls-sessionid')}
        response = self.request(
            method="post",
            url=__url,
            json=payload,
            headers=myheaders,
            verify=False)
        res = response.json()
        assert res['code'] == '200'
        assert res['message'] == '成功'

    def getBusiThirdConfig(self):
        """查询第三方业务系统参数"""
        __url = self.case_vars.domain['face'] + "/face-web/face/getBusiThirdConfig"
        payload = {"appId": self.case_vars.get('lls-busi-app-id')}
        myheaders = {
            'lls-app-id': self.case_vars.get('appId'),
            'lls-busi-app-id': self.case_vars.get('lls-busi-app-id'),
            'lls-sessionid': self.case_vars.get('lls-sessionid')}
        response = self.request(
            method="post",
            url=__url,
            json=payload,
            headers=myheaders,
            verify=False)
        res = response.json()
        assert res['code'] == '200'
        assert res['message'] == 'OK'
        config_info = res['data']
        sysId = config_info['sysId']
        self.case_vars.put('sysId', sysId)

    def face_verify(self):
        __url = self.case_vars.domain['face'] + "/face-web/face/faceVerify"
        query_parameters = {"appId": self.case_vars.get('sysId'),
                            "idNo": self.case_vars.get('face_info_config')['creitdNo'],
                            "name": self.case_vars.get('face_info_config')['name'],
                            "seqNo": str(round(time.time() * 1000)),
                            "busiSeqNo": self.case_vars.get('face_info_config')['busiSeqNo'],
                            "pin": "110"
                            }
        encoder = MultipartEncoder(
            fields={
                "video": (video_path, open(video_path, "rb"), "video/mp4")
            },
        )

        myheaders = {'Content-Type': encoder.content_type,
                     'lls-app-id': self.case_vars.get('appId'),
                     'lls-busi-app-id': self.case_vars.get('lls-busi-app-id'),
                     'lls-sessionid': self.case_vars.get('lls-sessionid')}
        response = self.request(
            method="post",
            url=__url,
            params=query_parameters,
            data=encoder.to_string(),
            headers=myheaders,
            verify=False)
        res = response.json()
        assert res['code'] == '200'
        return res


Face = FaceVerify(Vars)
if __name__ == '__main__':
    from services.gateway.login_fbp import login
    from services.cust.cust_manage import custSp

    # from services.gateway.login import LoginSp
    #
    # LoginSp(Vars).login('sp')
    login.login(client="pc", dbtenanantName="LN1", username="14766818059", password="Aa@123457")
    custSp.get_token(companyId="6825881476756467043", companyType="SUPPLIER")
    Face.buildCustUserFaceVerifyParamDTO(businessKey='6825881476756467043')
    Face.getBusiThirdConfig()
    Face.face_verify()
