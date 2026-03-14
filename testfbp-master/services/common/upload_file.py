#!/usr/bin/python
# encoding=utf-8
""" 
@File : upload_file.py
@Time : 2023/4/3 17:27
@Author : liuna
@Email : liuna@linklogis.com
@Team : 标品产品质量管理团队
@project ：MultiSTD
"""
import os
import sys

from loguru import logger
from fixtures.base_fixtrue import BaseRequest

from utils.file_handle import upload_path, get_resource_dir, get_pro_path
import random
from fixtures.fixture_env_vars import Vars


class UploadFile(BaseRequest):
    def upload_media_file(self, client, file_name, busi_key, busiKeyEncrypt, model_code, catg_id, author_id=None):
        """
        上传影像文件公共方法
        @param client: 操作的端口类型，取值只能是‘agw’(内管端)或'sp'（客户端）
        @param file_name: 文件名称，从images下取文件对应的文件名称
        @param catgId: 文件分类
        @param model_code: 企业影像固定为MA001
        @return: 返回值是一个json格式的数据
        :param author_id: 被授权人id
        """
        # 获取当前接口的初始化数据信息--从interface.yaml读取相应的信息
        interface = self.case_vars.interface_info[self.__class__.__name__][sys._getframe().f_code.co_name]
        # file_path = os.path.join(get_resource_dir('files/images'), file_name)
        file_path = get_pro_path() + f'/files/images/{file_name}'
        f = open(file_path, 'rb')
        payload = interface['body']
        payload['sysCode'] = 'OPT_SYSTEM'
        payload['modelCode'] = model_code
        payload['catgId'] = catg_id
        payload['busiKey'] = busi_key
        payload['busiKeyEncrypt'] = busiKeyEncrypt
        if catg_id in ['A0011', 'A0004', 'A0012']:
            payload['userBusiKey'] = author_id
        else:
            payload['userBusiKey'] = None
        global __url, files, name
        file_extension = os.path.splitext(file_name)[1].lower()  # 判断文件类型
        # # 内管端，域名加s,文件名为files
        # if client == 'agw':
        #     __url = self.case_vars.domain[client] + interface['url'] + 's'  # 内管端域名uploadMediaFiles
        #     name = 'files'
        # # 客户端，域名不加s,文件名为file
        # elif client == 'sp':
        #     __url = self.case_vars.domain[client] + interface['url']  # 客户端域名uploadMediaFile
        #     name = 'file'
        __url = self.case_vars.domain[client] + interface['url']  # 客户端域名uploadMediaFile
        name = 'file'
        if file_extension == '.png':
            files = {name: (file_name, f, 'image/png')}
        elif file_extension == '.jpg' or '.jpeg':
            files = {name: (file_name, f, 'image/jpeg')}
        elif file_extension == '.pdf':
            files = {name: (file_name, f, 'application/pdf')}
        else:
            logger.error('client传值错误，请传入agw或sp')
        header = self.case_vars.req_headers[client]
        header['Cookie'] = self.case_vars.get(client + '_cookie')  # 请求头带上登录后的cookie
        res = self.request(
            method=interface['method'],
            url=__url,
            params=payload,
            files=files,
            headers=header,
            verify=False)
        assert res.json()['message'] == "OK"
        assert res.json()['code'] == "200"
        return res.json()

    def upload_templates_file(self, file_name, fileTypeEnum):
        """
        上传模板文件公共方法
       @param file_name: 文件名称，从templates下取文件对应的文件名称
       @param fileTypeEnum: 导入的模板类型，取值只能是以下英文参数
       SEND_INVITATION_TEMPLATE: 企业邀请模板
       ASSET_UPLOAD_3: 凭证开立批量导入
       CUST_UPLOAD_TEMPLATE: 内管端客户信息批量导入
       ASSET_UPLOAD_2：内管应付款管理
       FINANCE_BIDDING_UPLOAD_FILE：内管融资报价导入
       @param ContentType: 请求的文件类型
       application/vnd.openxmlformats-officedocument.spreadsheetml.sheet：xlsx文件
       application/vnd.ms-excel：xls文件
       @return: 返回对应配置类型的配置信息，返回值是json格式的数据
       """
        # 获取当前接口的初始化数据信息--从interface.yaml读取相应的信息
        interface = self.case_vars.interface_info[self.__class__.__name__][sys._getframe().f_code.co_name]
        keyId = ''.join([str(random.randint(0, 9)) for _ in range(19)])
        file_path = upload_path('templates/' + file_name)
        print(file_path)
        f = open(file_path, 'rb')
        file_extension = os.path.splitext(file_name)[1].lower()  # 判断文件类型
        if file_extension == '.xlsx':
            files = {'blFile': (file_name, f, 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')}
        elif file_extension == '.xls':
            files = {'blFile': (file_name, f, 'application/vnd.ms-excel')}
        res = self.request(
            method=interface['method'],
            url=self.case_vars.domain_sp + '/attachment-web/attachmentInfo/upload',
            params={
                'fileTypeEnum': fileTypeEnum,
                'keyId': keyId
            },
            files=files,
            headers=self.case_vars.req_headers['sp'],
            cookies=self.case_vars.get('sp_cookie'),  # 登录后的cookie
            verify=False)
        assert res.json()['message'] == "OK"
        assert res.json()['code'] == "200"
        return res.json()


upload = UploadFile(Vars)
if __name__ == '__main__':
    from services.gateway.login_fbp import LoginAgw

    # 内管端上传文件调试
    # LoginAgw(Vars).login(client="agw", dbtenantName="联易融自营租户",username="huangliyu", password="Aa@123457")
    # UploadFile(Vars).upload_media_file(
    #     client='agw',
    #     file_name='操作人证件(国徽面).jpg',
    #     busi_key='1912055341888094209',
    #     model_code='MA001',
    #     catg_id='A0008',
    #     author_id=None
    # )
    # 客户端端上传文件调试
    # LoginSp(Vars).login('sp')
    # UploadFile(Vars).upload_media_file('sp', '法人证件人像面.jpg', '3976107996764592736')
    # UploadFile(Vars).upload_templates_file('批量供应商邀请模版.xlsx','SEND_INVITATION_TEMPLATE')