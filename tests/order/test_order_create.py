from tep import request
from tep import v
import os

from data.GlobalData import GlobalData
from fixture.login.fixture_env_vars import Vars


def test_order_create(login_pc):
    # 使用 login_pc 的 headers（包含 cookie）
    auth_headers = login_pc
    
    # 辅助函数：合并认证 headers 和请求特定 headers
    def merge_headers(request_headers):
        return {**auth_headers, **request_headers}
    
    # 动态查找项目根目录（包含 file 文件夹的目录）
    current_dir = os.path.dirname(os.path.abspath(__file__))
    while current_dir and not os.path.exists(os.path.join(current_dir, 'file')):
        parent = os.path.dirname(current_dir)
        if parent == current_dir:
            break
        current_dir = parent
    
    # 初始化域名变量
    v({
        'domain_sp': Vars.case_vars.domain.get('sp', ''),
        'domain_sp1': Vars.case_vars.domain.get('sp1', ''),
        'domain_xxx': Vars.case_vars.domain.get('xxx', ''),
    })
    
    # *** 以下域名未在 configs/env_vars.yaml 中登记，URL 已硬编码 ***
    # 未登记域名: https://operation-platform.qhhrly.cn
    # 请在 env_vars.yaml 各环境下的 domain 节点补充，然后将对应 URL 改为 v('${domain_xxx}/...')

    # 1. POST /tools-web/enumType/pageEnum
    url = v('${domain_sp}/tools-web/enumType/pageEnum')
    headers = merge_headers({'accept': 'application/json, text/plain, */*', 'accept-language': 'zh-CN,zh;q=0.9,en;q=0.8,en-GB;q=0.7,en-US;q=0.6', 'appcode': '8b14698cb8ca4320b440689dd174b8f5', 'appversion': 'V1.28.0', 'clienttype': 'ACCOUNT_PRODUCT', 'content-type': 'application/json', 'isfromjson': 'true', 'origin': v('${domain_sp}'), 'projectcode': '75bd8802dd474f15b72b0fddb26b6fb7', 'referer': v('${domain_sp}/index.html'), 'tenantcode': 'DEFAULT_TENANT_CODE', 'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/134.0.0.0 Safari/537.36 Edg/134.0.0.0'})
    body = {'size': 5000}
    response_1 = request('post', url=url, headers=headers, json=body)
    assert response_1.json()['code'] == "200"

    # 2. POST /order-scfPc-web/project/listProject
    url = v('${domain_sp1}/order-scfPc-web/project/listProject')
    headers = merge_headers({'accept': 'application/json, text/plain, */*', 'accept-language': 'zh-CN,zh;q=0.9,en;q=0.8,en-GB;q=0.7,en-US;q=0.6', 'domain': v('${domain_sp}'), 'origin': v('${domain_sp1}'), 'referer': v('${domain_sp1}/order/'), 'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/134.0.0.0 Safari/537.36 Edg/134.0.0.0'})
    response_2 = request('post', url=url, headers=headers, json={})
    assert response_2.json()['code'] == "200"
    # 关联参数提取
    v('tenantNo', response_2.json()['data'][0]['dataIsolateTag'])

    # 3. POST /operation-platform-web/sidebar/token/getToken
    # TODO: 'https://operation-platform.qhhrly.cn' 未在 configs/env_vars.yaml 中登记，建议补充后改为 v('${domain_xxx}/operation-platform-web/sidebar/token/getToken')
    url = v('https://operation-platform.qhhrly.cn/operation-platform-web/sidebar/token/getToken')
    headers = merge_headers({'accept': 'application/json, text/plain, */*', 'accept-language': 'zh-CN,zh;q=0.9,en;q=0.8,en-GB;q=0.7,en-US;q=0.6', 'content-type': 'application/json;charset=UTF-8', 'origin': 'https://operation-platform.qhhrly.cn', 'referer': 'https://operation-platform.qhhrly.cn/archives-web/', 'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/134.0.0.0 Safari/537.36 Edg/134.0.0.0', 'x-requested-with': 'XMLHttpRequest'})
    body = {'productCode': 'ORDER', 'tenantNo': v('${tenantNo}')}
    response_3 = request('post', url=url, headers=headers, json=body)
    assert response_3.json()['code'] == "200"
    # 关联参数提取
    v('product_token', response_3.json()['data'])

    # 4. POST /operation-platform-web/external/sidebar/querySideBarConfigList
    # TODO: 'https://operation-platform.qhhrly.cn' 未在 configs/env_vars.yaml 中登记，建议补充后改为 v('${domain_xxx}/operation-platform-web/external/sidebar/querySideBarConfigList')
    url = v('https://operation-platform.qhhrly.cn/operation-platform-web/external/sidebar/querySideBarConfigList?product_token=${product_token}')
    headers = merge_headers({'accept': 'application/json, text/plain, */*', 'accept-language': 'zh-CN,zh;q=0.9,en;q=0.8,en-GB;q=0.7,en-US;q=0.6', 'content-type': 'application/json;charset=UTF-8', 'origin': 'https://operation-platform.qhhrly.cn', 'referer': 'https://operation-platform.qhhrly.cn/archives-web/', 'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/134.0.0.0 Safari/537.36 Edg/134.0.0.0', 'x-requested-with': 'XMLHttpRequest'})
    body = {'productCode': 'ORDER', 'tenantNo': v('${tenantNo}'), 'companyTypeKey': 'SPY'}
    response_4 = request('post', url=url, headers=headers, json=body)
    assert response_4.json()['code'] == "200"
    # 关联参数提取
    data_4 = response_4.json()
    v('businessType', data_4['data'][0]['productCode'])
    v('tradeStage', data_4['data'][0]['productCode'])

    # 5. POST /scfpc-web/company/getCompanysOnCompanyType
    url = v('${domain_sp1}/scfpc-web/company/getCompanysOnCompanyType?companyType=CE')
    headers = merge_headers({'accept': 'application/json, text/plain, */*', 'accept-language': 'zh-CN,zh;q=0.9,en;q=0.8,en-GB;q=0.7,en-US;q=0.6', 'domain': v('${domain_sp}'), 'origin': v('${domain_sp1}'), 'referer': v('${domain_sp1}/order/'), 'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/134.0.0.0 Safari/537.36 Edg/134.0.0.0'})
    response_5 = request('post', url=url, headers=headers)
    assert response_5.json()['code'] == "200"
    # 关联参数提取
    data_5 = response_5.json()
    v('companyId', data_5['data'][158]['id'])
    v('buyerCompanyId', data_5['data'][158]['id'])

    # 6. POST /order-scfPc-web/common/getBizNoByBizType
    url = v('${domain_sp1}/order-scfPc-web/common/getBizNoByBizType?businessType=${businessType}')
    headers = merge_headers({'accept': 'application/json, text/plain, */*', 'accept-language': 'zh-CN,zh;q=0.9,en;q=0.8,en-GB;q=0.7,en-US;q=0.6', 'domain': v('${domain_sp}'), 'origin': v('${domain_sp1}'), 'referer': v('${domain_sp1}/order/'), 'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/134.0.0.0 Safari/537.36 Edg/134.0.0.0'})
    response_6 = request('post', url=url, headers=headers)
    assert response_6.json()['code'] == "200"
    # 关联参数提取
    v('busiKey', response_6.json()['data'])

    # 7. POST /order-scfPc-web/commonMedia/showFileByCatgIdBusiKey
    url = v('${domain_sp1}/order-scfPc-web/commonMedia/showFileByCatgIdBusiKey?modelCode=OFO001&catgId=OF001&busiKey=${busiKey}')
    headers = merge_headers({'accept': 'application/json, text/plain, */*', 'accept-language': 'zh-CN,zh;q=0.9,en;q=0.8,en-GB;q=0.7,en-US;q=0.6', 'domain': v('${domain_sp}'), 'llssignparm': 'e8Z93jRC/maEYRHZyKOgzyZkk7bZ8YivbbpIjlsui3r2I3ROK789rzxMRroL9EBsQcfxDM6RwO7i5tUhU7NecIJsNBib4nhLVXL0kp+NZdiLb8hgQUuIr4YmY2//ZxA52nnPnh/T8Z0qfJ+cHB5JHOFVM5IR8miG/k96mI3fTNVamLUsKnmgH1Ny7/kHlewBB7l75LfVLaKdnob7nops25ipRhpvwdEL6VVjyLb8KCfk9VMxVrLHWv/Ic4729EhBlwTYE5HdGvUaRAp4Z5LKxOwoEK3TG5EN2uuTvIbnzhhiy+ffJfe4pmmyd05DWxpan4Tq/rCDNT0AZRG2C6fP5itBQm+yQQPEG78coixJhilw854s1QR3xrezVKIhbsR1BfZwogOrW1INE2bK4J89AIjSwJD1tHLDFRDD1dXhJx329sv1dtgI1K+3zaRbPC1AFlikA/u6Vw8ctYq5yhD512FlM9yZuAghKjvlaKNwnH0IX2NydEgLBV2qy5hIXf5fHiznF5gZ44Lo/H+6zYb+nqr1sGLs/p2+aOytNz3dzt71parT3dRRtTHsZ7ZW+lRRN1FBVwJMWP5Sq4TXsrTpIOQ2uisYsiMzowjQVU65twY2gn/W+99To+f/YfGAzdzZLN7fR7VLOx6deXXfBZsu2Rt1uHyQ+uDsPr65BK0180k=', 'llssignvalue': 'TfBjIV4zN8nF1eFVxVKZRho9/2N3TdRaSBpgGJ93eaiVRrEOaMMQBaYKPriQXfa9fDBWOd/mMigbxzdnjgDYFjO1wYaLEbheHUyfphOVlGr4HdSXKFIjBoysoK6GUml2e4KPL7uRDZv/kFuDKKQoEUSjNWpRechAxGihrOM4aTCUmlrI3jPI3QsHPA4RcPX+rOgh2F0gQqxg6qYQpmARKpNPT+cQHL7Q+1B/w2eIBV8cip15Gq/7pvGH80/cipe1b7zpukAxdPWpz4m+gqScV+2VaGjwu9qa11YzSAEplbsGc4kp+3qfdMYSCxWMeHLsfgPKUw/HXMgXs22YIqp0lUCAbKPMl/XUFbebxH9Jrcig3MC4K4koe/LmiA60rSUvwdIFN3xDGrYygtt2u7TLNL8FT12va+v+b+kOLbmXfLfF9F/RKLpWUEGWKGrfD3p8vZKBPcCfEry0tvroabHQZ3JXFjimnT+aZG0BVBHiLGWNLxd9tO4PuqRCw/n0A8TDgZnyEFAq3uqQ1/dlkj0EST6h6GAcuhgJTEnnZ/mjRg/Idug//TcerppMj6OfPUoQwcAvpS4+P0FgcIvEbQhPhFaRUw3LREMx0xhbnyR4fzXr6uwbdNMWh/UnL62h6hRETW1KvYkSAyVOrC9YqCFgwLgA/aFr2RBD77zsVIwLDK0=', 'origin': v('${domain_sp1}'), 'referer': v('${domain_sp1}/order/'), 'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/134.0.0.0 Safari/537.36 Edg/134.0.0.0'})
    response_7 = request('post', url=url, headers=headers)
    assert response_7.json()['code'] == "200"

    # 8. POST /order-scfPc-web/project/listCptCompany
    url = v('${domain_sp1}/order-scfPc-web/project/listCptCompany?companyId=${companyId}')
    headers = merge_headers({'accept': 'application/json, text/plain, */*', 'accept-language': 'zh-CN,zh;q=0.9,en;q=0.8,en-GB;q=0.7,en-US;q=0.6', 'domain': v('${domain_sp}'), 'origin': v('${domain_sp1}'), 'referer': v('${domain_sp1}/order/'), 'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/134.0.0.0 Safari/537.36 Edg/134.0.0.0'})
    response_8 = request('post', url=url, headers=headers)
    assert response_8.json()['code'] == "200"
    # 关联参数提取
    v('cptCompanyId', response_8.json()['data'][5]['id'])

    # 9. POST /order-scfPc-web/ofProject/listProjectByBuyer
    url = v('${domain_sp1}/order-scfPc-web/ofProject/listProjectByBuyer?buyerCompanyId=${buyerCompanyId}')
    headers = merge_headers({'accept': 'application/json, text/plain, */*', 'accept-language': 'zh-CN,zh;q=0.9,en;q=0.8,en-GB;q=0.7,en-US;q=0.6', 'domain': v('${domain_sp}'), 'origin': v('${domain_sp1}'), 'referer': v('${domain_sp1}/order/'), 'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/134.0.0.0 Safari/537.36 Edg/134.0.0.0'})
    response_9 = request('post', url=url, headers=headers)
    assert response_9.json()['code'] == "200"
    # 关联参数提取
    data_9 = response_9.json()
    v('ceCompanyId', data_9['data'][0]['buyerCompanyId'])
    v('spyCompanyId', data_9['data'][0]['sellerCompanyId'])
    v('ofProjectId', data_9['data'][3]['id'])
    v('contractNo', data_9['data'][3]['frameContractNo'])
    v('contractName', data_9['data'][3]['frameContractName'])

    # 10. POST /order-scfPc-web/common/queryAndValidCommonProject
    url = v('${domain_sp1}/order-scfPc-web/common/queryAndValidCommonProject?cptCompanyId=${cptCompanyId}&ceCompanyId=${ceCompanyId}&spyCompanyId=${spyCompanyId}')
    headers = merge_headers({'accept': 'application/json, text/plain, */*', 'accept-language': 'zh-CN,zh;q=0.9,en;q=0.8,en-GB;q=0.7,en-US;q=0.6', 'domain': v('${domain_sp}'), 'origin': v('${domain_sp1}'), 'referer': v('${domain_sp1}/order/'), 'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/134.0.0.0 Safari/537.36 Edg/134.0.0.0'})
    response_10 = request('post', url=url, headers=headers)
    assert response_10.json()['code'] == "200"
    # 关联参数提取
    data_10 = response_10.json()
    v('projectId', data_10['data']['id'])
    v('tenantNo', data_10['data']['dataIsolateTag'])

    # 11. POST /scfpc-web/media/do/uploadMediaFile
    url = v('${domain_sp1}/scfpc-web/media/do/uploadMediaFile?modelCode=OFO001&catgId=OF001&busiKey=${busiKey}')
    headers = merge_headers({'accept': 'application/json, text/plain, */*', 'accept-language': 'zh-CN,zh;q=0.9,en;q=0.8,en-GB;q=0.7,en-US;q=0.6', 'domain': v('${domain_sp}'), 'origin': v('${domain_sp1}'), 'referer': v('${domain_sp1}/order/'), 'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/134.0.0.0 Safari/537.36 Edg/134.0.0.0'})
    file_path = os.path.join(current_dir, 'file', 'upload_file', '202503011321256376686.pdf')
    files = {'file': open(file_path, 'rb')}
    response_11 = request('post', url=url, headers=headers, files=files)
    assert response_11.json()['code'] == "200"
    # 关联参数提取
    v('busiKey', response_11.json()['data']['modelfile']['busiKey'])

    # 12. POST /scfpc-web/media/do/uploadMediaFile
    url = v('${domain_sp1}/scfpc-web/media/do/uploadMediaFile?modelCode=OFO001&catgId=OF043&busiKey=${busiKey}')
    headers = merge_headers({'accept': 'application/json, text/plain, */*', 'accept-language': 'zh-CN,zh;q=0.9,en;q=0.8,en-GB;q=0.7,en-US;q=0.6', 'domain': v('${domain_sp}'), 'origin': v('${domain_sp1}'), 'referer': v('${domain_sp1}/order/'), 'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/134.0.0.0 Safari/537.36 Edg/134.0.0.0'})
    file_path = os.path.join(current_dir, 'file', 'upload_file', '202503011321256376686.pdf')
    files = {'file': open(file_path, 'rb')}
    response_12 = request('post', url=url, headers=headers, files=files)
    assert response_12.json()['code'] == "200"
    # 关联参数提取
    v('orderNo', response_12.json()['data']['modelfile']['busiKey'])

    # 13. POST /order-scfPc-web/ofOrder/addOrder
    url = v('${domain_sp1}/order-scfPc-web/ofOrder/addOrder')
    headers = merge_headers({'accept': 'application/json, text/plain, */*', 'accept-language': 'zh-CN,zh;q=0.9,en;q=0.8,en-GB;q=0.7,en-US;q=0.6', 'content-type': 'application/json', 'domain': v('${domain_sp}'), 'origin': v('${domain_sp1}'), 'referer': v('${domain_sp1}/order/'), 'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/134.0.0.0 Safari/537.36 Edg/134.0.0.0'})
    body = {'cptCompanyId': v('${cptCompanyId}'), 'ofProjectId': v('${ofProjectId}'), 'projectId': v('${projectId}'), 'sourceOrderNo': 'JJUSYYY001', 'orderNo': v('${orderNo}'), 'ceCompanyId': v('${ceCompanyId}'), 'spyCompanyId': '', 'amount': '9981', 'planDate': '2026-03-14', 'expireDate': '2026-03-14', 'tradeStage': v('${tradeStage}'), 'contractNo': v('${contractNo}'), 'contractName': v('${contractName}'), 'contractAmount': '99999', 'contractSignDate': '2026-03-14', 'dueAmount': '9981', 'otherDeductAmount': '0', 'coreRecommendAmount': '9981', 'planPayDate': '2026-03-31', 'purchaseType': 'GOODS', 'tradeMaterialsType': 'CONTRACT', 'orderName': '中建八局订单001', 'orderSignDate': ''}
    response_13 = request('post', url=url, headers=headers, json=body)
    assert response_13.json()['code'] == "200"

    # 14. POST /operation-platform-web/external/sidebar/querySideBarConfigList
    # TODO: 'https://operation-platform.qhhrly.cn' 未在 configs/env_vars.yaml 中登记，建议补充后改为 v('${domain_xxx}/operation-platform-web/external/sidebar/querySideBarConfigList')
    url = v('https://operation-platform.qhhrly.cn/operation-platform-web/external/sidebar/querySideBarConfigList?product_token=ORDER_productCode_eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiJsbHNqd3QiLCJwcm9kdWN0Q29kZSI6Ik9SREVSIiwidGVuYW50Tm8iOiJiZWVoaXZlLXNjZi5xaGhybHkuY24iLCJjb21wYW55VHlwZUtleSI6bnVsbCwiZXhwIjoxNzczNDg2ODAxLCJpYXQiOjE3NzM0NzYwMDEsImp0aSI6IjBhMTM4ZGM1LWQ5NjUtNDU5NC04MjdhLTA0YzFiZjdkN2I1OSJ9.G-r8tZNeNfC6FIoQZ7fCRuq04qwRy2OhuSPCON5w3vU')
    headers = merge_headers({'accept': 'application/json, text/plain, */*', 'accept-language': 'zh-CN,zh;q=0.9,en;q=0.8,en-GB;q=0.7,en-US;q=0.6', 'content-type': 'application/json;charset=UTF-8', 'origin': 'https://operation-platform.qhhrly.cn', 'referer': 'https://operation-platform.qhhrly.cn/archives-web/', 'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/134.0.0.0 Safari/537.36 Edg/134.0.0.0', 'x-requested-with': 'XMLHttpRequest'})
    body = {'productCode': 'ORDER', 'tenantNo': v('${tenantNo}'), 'companyTypeKey': 'SPY', 'menu': 'orderManage'}
    response_14 = request('post', url=url, headers=headers, json=body)
    assert response_14.json()['code'] == "200"

    # 15. POST /order-scfPc-web/ofOrder/pageOrder
    url = v('${domain_sp1}/order-scfPc-web/ofOrder/pageOrder')
    headers = merge_headers({'accept': 'application/json, text/plain, */*', 'accept-language': 'zh-CN,zh;q=0.9,en;q=0.8,en-GB;q=0.7,en-US;q=0.6', 'content-type': 'application/json', 'domain': v('${domain_sp}'), 'origin': v('${domain_sp1}'), 'referer': v('${domain_sp1}/order/'), 'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/134.0.0.0 Safari/537.36 Edg/134.0.0.0'})
    body = {'current': 1, 'size': 10, 'queryCondition': {'fuzzySourceOrderNo': '', 'fuzzyContractName': '', 'buyerCompanyId': '', 'sellerCompanyId': '', 'tradeStageList': [], 'fuzzyContractNo': '', 'queryStartDay': '', 'queryEndDay': ''}}
    response_15 = request('post', url=url, headers=headers, json=body)
    assert response_15.json()['code'] == "200"

    # 16. POST /order-scfPc-web/ofOrder/getOrderSummary
    url = v('${domain_sp1}/order-scfPc-web/ofOrder/getOrderSummary')
    headers = merge_headers({'accept': 'application/json, text/plain, */*', 'accept-language': 'zh-CN,zh;q=0.9,en;q=0.8,en-GB;q=0.7,en-US;q=0.6', 'content-type': 'application/json', 'domain': v('${domain_sp}'), 'origin': v('${domain_sp1}'), 'referer': v('${domain_sp1}/order/'), 'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/134.0.0.0 Safari/537.36 Edg/134.0.0.0'})
    body = {'fuzzySourceOrderNo': '', 'fuzzyContractName': '', 'buyerCompanyId': '', 'sellerCompanyId': '', 'tradeStageList': [], 'fuzzyContractNo': '', 'queryStartDay': '', 'queryEndDay': ''}
    response_16 = request('post', url=url, headers=headers, json=body)
    assert response_16.json()['code'] == "200"
