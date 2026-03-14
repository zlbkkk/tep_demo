from tep import request
from tep import v

from data.GlobalData import GlobalData
from fixture.login.fixture_env_vars import Vars


def test_order_edit(login_pc):
    # 使用 login_pc 的 headers（包含 cookie）
    auth_headers = login_pc
    
    # 辅助函数：合并认证 headers 和请求特定 headers
    def merge_headers(request_headers):
        return {**auth_headers, **request_headers}
    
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

    # 2. POST /operation-platform-web/sidebar/token/getToken
    # TODO: 'https://operation-platform.qhhrly.cn' 未在 configs/env_vars.yaml 中登记，建议补充后改为 v('${domain_xxx}/operation-platform-web/sidebar/token/getToken')
    url = v('https://operation-platform.qhhrly.cn/operation-platform-web/sidebar/token/getToken')
    headers = merge_headers({'accept': 'application/json, text/plain, */*', 'accept-language': 'zh-CN,zh;q=0.9,en;q=0.8,en-GB;q=0.7,en-US;q=0.6', 'content-type': 'application/json;charset=UTF-8', 'origin': 'https://operation-platform.qhhrly.cn', 'referer': 'https://operation-platform.qhhrly.cn/archives-web/', 'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/134.0.0.0 Safari/537.36 Edg/134.0.0.0', 'x-requested-with': 'XMLHttpRequest'})
    body = {'productCode': 'ORDER', 'tenantNo': 'beehive-scf.qhhrly.cn'}
    response_2 = request('post', url=url, headers=headers, json=body)
    assert response_2.json()['code'] == "200"
    # 关联参数提取
    v('product_token', response_2.json()['data'])

    # 3. POST /order-scfPc-web/project/listProject
    url = v('${domain_sp1}/order-scfPc-web/project/listProject')
    headers = merge_headers({'accept': 'application/json, text/plain, */*', 'accept-language': 'zh-CN,zh;q=0.9,en;q=0.8,en-GB;q=0.7,en-US;q=0.6', 'domain': v('${domain_sp}'), 'origin': v('${domain_sp1}'), 'referer': v('${domain_sp1}/order/'), 'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/134.0.0.0 Safari/537.36 Edg/134.0.0.0'})
    response_3 = request('post', url=url, headers=headers)
    assert response_3.json()['code'] == "200"
    # 关联参数提取
    v('tenantNo', response_3.json()['data'][0]['dataIsolateTag'])

    # 4. POST /operation-platform-web/external/sidebar/querySideBarConfigList
    # TODO: 'https://operation-platform.qhhrly.cn' 未在 configs/env_vars.yaml 中登记，建议补充后改为 v('${domain_xxx}/operation-platform-web/external/sidebar/querySideBarConfigList')
    url = v('https://operation-platform.qhhrly.cn/operation-platform-web/external/sidebar/querySideBarConfigList?product_token=${product_token}')
    headers = merge_headers({'accept': 'application/json, text/plain, */*', 'accept-language': 'zh-CN,zh;q=0.9,en;q=0.8,en-GB;q=0.7,en-US;q=0.6', 'content-type': 'application/json;charset=UTF-8', 'origin': 'https://operation-platform.qhhrly.cn', 'referer': 'https://operation-platform.qhhrly.cn/archives-web/', 'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/134.0.0.0 Safari/537.36 Edg/134.0.0.0', 'x-requested-with': 'XMLHttpRequest'})
    body = {'productCode': 'ORDER', 'tenantNo': v('${tenantNo}'), 'companyTypeKey': 'SPY'}
    response_4 = request('post', url=url, headers=headers, json=body)
    assert response_4.json()['code'] == "200"

    # 5. POST /scfpc-web/company/getCompanysOnCompanyType
    url = v('${domain_sp1}/scfpc-web/company/getCompanysOnCompanyType?companyType=CE')
    headers = merge_headers({'accept': 'application/json, text/plain, */*', 'accept-language': 'zh-CN,zh;q=0.9,en;q=0.8,en-GB;q=0.7,en-US;q=0.6', 'domain': v('${domain_sp}'), 'origin': v('${domain_sp1}'), 'referer': v('${domain_sp1}/order/'), 'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/134.0.0.0 Safari/537.36 Edg/134.0.0.0'})
    response_5 = request('post', url=url, headers=headers)
    assert response_5.json()['code'] == "200"

    # 6. POST /order-scfPc-web/ofOrder/getOrderDetail
    url = v('${domain_sp1}/order-scfPc-web/ofOrder/getOrderDetail?orderId=2029795323454554114')
    headers = merge_headers({'accept': 'application/json, text/plain, */*', 'accept-language': 'zh-CN,zh;q=0.9,en;q=0.8,en-GB;q=0.7,en-US;q=0.6', 'domain': v('${domain_sp}'), 'origin': v('${domain_sp1}'), 'referer': v('${domain_sp1}/order/'), 'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/134.0.0.0 Safari/537.36 Edg/134.0.0.0'})
    response_6 = request('post', url=url, headers=headers)
    assert response_6.json()['code'] == "200"
    # 关联参数提取
    data_6 = response_6.json()
    v('companyId', data_6['data']['buyerCompanyId'])
    v('buyerCompanyId', data_6['data']['buyerCompanyId'])
    v('busiKey', data_6['data']['orderNo'])
    v('projectId', data_6['data']['projectId'])
    v('sourceOrderNo', data_6['data']['sourceOrderNo'])
    v('orderNo', data_6['data']['orderNo'])
    v('amount', data_6['data']['orderInvoiceList'][0]['amount'])
    v('planDate', data_6['data']['planDate'])
    v('expireDate', data_6['data']['expireDate'])
    v('arrivalNo', data_6['data']['orderArrivalList'][0]['arrivalNo'])
    v('taxAmount', data_6['data']['orderInvoiceList'][0]['taxAmount'])
    v('invoiceDate', data_6['data']['orderInvoiceList'][0]['invoiceDate'])
    v('sourceInvoiceNo', data_6['data']['orderInvoiceList'][0]['sourceInvoiceNo'])
    v('sellerName', data_6['data']['orderInvoiceList'][0]['sellerName'])
    v('buyerName', data_6['data']['orderInvoiceList'][0]['buyerName'])
    v('id', data_6['data']['id'])
    v('invoiceNo', data_6['data']['orderInvoiceList'][0]['invoiceNo'])

    # 7. POST /order-scfPc-web/project/listCptCompany
    url = v('${domain_sp1}/order-scfPc-web/project/listCptCompany?companyId=${companyId}')
    headers = merge_headers({'accept': 'application/json, text/plain, */*', 'accept-language': 'zh-CN,zh;q=0.9,en;q=0.8,en-GB;q=0.7,en-US;q=0.6', 'domain': v('${domain_sp}'), 'origin': v('${domain_sp1}'), 'referer': v('${domain_sp1}/order/'), 'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/134.0.0.0 Safari/537.36 Edg/134.0.0.0'})
    response_7 = request('post', url=url, headers=headers)
    assert response_7.json()['code'] == "200"
    # 关联参数提取
    data_7 = response_7.json()
    v('cptCompanyId', data_7['data'][3]['id'])
    v('tenantNo', data_7['data'][0]['dataIsolateTag'])

    # 8. POST /order-scfPc-web/ofProject/listProjectByBuyer
    url = v('${domain_sp1}/order-scfPc-web/ofProject/listProjectByBuyer?buyerCompanyId=${buyerCompanyId}')
    headers = merge_headers({'accept': 'application/json, text/plain, */*', 'accept-language': 'zh-CN,zh;q=0.9,en;q=0.8,en-GB;q=0.7,en-US;q=0.6', 'domain': v('${domain_sp}'), 'origin': v('${domain_sp1}'), 'referer': v('${domain_sp1}/order/'), 'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/134.0.0.0 Safari/537.36 Edg/134.0.0.0'})
    response_8 = request('post', url=url, headers=headers)
    assert response_8.json()['code'] == "200"
    # 关联参数提取
    data_8 = response_8.json()
    v('ofProjectId', data_8['data'][0]['id'])
    v('ceCompanyId', data_8['data'][0]['buyerCompanyId'])
    v('spyCompanyId', data_8['data'][0]['sellerCompanyId'])
    v('contractNo', data_8['data'][0]['frameContractNo'])
    v('contractName', data_8['data'][0]['frameContractName'])

    # 9. POST /order-scfPc-web/commonMedia/showFileByCatgIdBusiKey
    url = v('${domain_sp1}/order-scfPc-web/commonMedia/showFileByCatgIdBusiKey?modelCode=OFO001&catgId=OF043&busiKey=${busiKey}')
    headers = merge_headers({'accept': 'application/json, text/plain, */*', 'accept-language': 'zh-CN,zh;q=0.9,en;q=0.8,en-GB;q=0.7,en-US;q=0.6', 'domain': v('${domain_sp}'), 'llssignparm': 'AzEaIns1gjNGBF4nC/lpIp1LmZwdd/v5Rm8dt1SanseYQq97lm8HMMd/tbpnJUGK/gBhhIs1ouW/oo8ROX0CLN8Nl/Vh6LQyIj8EKpRW3hF4UQ3TDYdNDXtio92mMhPQHI/sYZ6b18+M/1fjDfu16pvt3yRZ0zLliOiw/Khb6P2F/1I89N9TzXc0naS/jT/T7CTX1FZf7j1EEh6BvpD5td6G6UBmN8uUYRfxmzSRwQCGxiEAc6FEse4uCswITd2H3v0G9Ia58DF4mQxiyD2KmY6KHftDT4MvGQgEzZiSzFIAHa4aL1g3L6ULjma8aXq2c71fUHlYTV3d5WRVnr2NyNlaHi91DHgPjmcUC6oU4ePIdQzOLoBWI8cfViBqIvG0bRS8usaYCxHezB/LLRE6CXxINVEVX0Iyye6U+yO2VR7TOX4xhxHbAPN2i50aFERPQTncUohvOMAC387TfplVjKQHk/UDrczcN80KmUi/6kC6/R5iMQEV2og/KwnKHqIFx33UeXl2kU4mzzIGUauLWmi6oLDchwwIkx4h9eI8bwlTl1fQGzkw2zDpv10wVs4UlZfV1jho0CI6vDd9BeM0QVJgCpRvmk7xEysICjRxDqegQhXE3FAxt2dOIdHlR0ITYluLQwlH7eD/TsTHe02y6Ah/1VlmWbbIR2tcag2oRX8=', 'llssignvalue': 'aV4gM0fT/USvI54tfk1EizOtOu6W9leWfqjbuaJMigj0HI/x/Jd59vGVORi+WGUy6zMgGDPWeHMlQW8hxOx7ihH1B+EpW4EXNIsJyUndzCfqLPEVQP1Ojb0ZyAMdfDKnrW2WCx2bAv8KSc5EK9l3XOX7HGa8XsqSMRjv0e2IE3y2Kr1oNyyIdE15fZQ3OeUcoAdtVOZWyx7M7ObACoCHvDvF5KchdjZZDRtIl66GmKSv+gW4mimW7m2nyLsVdPQEAvRZQ4mXq1fZhfYEDc5CykXXylZbTPYoiSG9oCEicMn9fT4XpeikSM/CQN4+B9QNUn1ntul5YhhT6YQk/i3cGWT3+30ukUBOzOKy9krO+27PjBvRtqGqv9uhcimgRNQlDgavXwNAX5BCc2WmmafwRkQzHc7O9R4wzJTUUB2xaPqggmIsJE8t4Fb7hv1riY4KU9eHCYF47emgJKQaxRVflkVxUEAZavHa+RFiGtwFp12w6TjZ/t7HZ5w5mU4ZiOAizpa32ykwSrli+um/0EKAwEjzE8yuYlGQPtkX5YDE3OE6mNQHwkGBw2PwbGaC45RTl5q0C+GVnzIeYCKfhFD8lwS/UN+AoLRfOuw4+UsOmODrBTQQBOLGZutAS0rBuzVn+orYjBhhJCwlcAHLNCSn1DxA/PvSzZcznlsRsATQ15A=', 'origin': v('${domain_sp1}'), 'referer': v('${domain_sp1}/order/'), 'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/134.0.0.0 Safari/537.36 Edg/134.0.0.0'})
    response_9 = request('post', url=url, headers=headers)
    assert response_9.json()['code'] == "200"

    # 10. POST /order-scfPc-web/ofOrder/editOrder
    url = v('${domain_sp1}/order-scfPc-web/ofOrder/editOrder')
    headers = merge_headers({'accept': 'application/json, text/plain, */*', 'accept-language': 'zh-CN,zh;q=0.9,en;q=0.8,en-GB;q=0.7,en-US;q=0.6', 'content-type': 'application/json', 'domain': v('${domain_sp}'), 'origin': v('${domain_sp1}'), 'referer': v('${domain_sp1}/order/'), 'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/134.0.0.0 Safari/537.36 Edg/134.0.0.0'})
    body = {'cptCompanyId': v('${cptCompanyId}'), 'ofProjectId': v('${ofProjectId}'), 'projectId': v('${projectId}'), 'sourceOrderNo': v('${sourceOrderNo}'), 'orderNo': v('${orderNo}'), 'ceCompanyId': v('${ceCompanyId}'), 'spyCompanyId': v('${spyCompanyId}'), 'amount': v('${amount}'), 'planDate': v('${planDate}'), 'expireDate': v('${expireDate}'), 'tradeStage': 'INVOICE', 'contractNo': v('${contractNo}'), 'contractName': v('${contractName}'), 'contractAmount': '', 'contractSignDate': '', 'dueAmount': '', 'otherDeductAmount': '', 'coreRecommendAmount': '', 'planPayDate': '', 'orderName': 'zlb_create', 'orderSignDate': '', 'orderArrivalList': [{'sourceArrivalNo': '321', 'arrivalNo': v('${arrivalNo}'), 'amount': v('${amount}'), 'arrivalDate': v('${planDate}')}], 'orderInvoiceList': [{'taxAmount': v('${taxAmount}'), 'checkCode': '', 'invoiceDate': v('${invoiceDate}'), 'amount': v('${amount}'), 'invoiceCode': '', 'sourceInvoiceNo': v('${sourceInvoiceNo}'), 'sellerName': v('${sellerName}'), 'buyerName': v('${buyerName}'), 'id': v('${id}'), 'invoiceNo': v('${invoiceNo}')}], 'id': v('${id}')}
    response_10 = request('post', url=url, headers=headers, json=body)
    assert response_10.json()['code'] == "200"

    # 11. POST /operation-platform-web/external/sidebar/querySideBarConfigList
    # TODO: 'https://operation-platform.qhhrly.cn' 未在 configs/env_vars.yaml 中登记，建议补充后改为 v('${domain_xxx}/operation-platform-web/external/sidebar/querySideBarConfigList')
    url = v('https://operation-platform.qhhrly.cn/operation-platform-web/external/sidebar/querySideBarConfigList?product_token=ORDER_productCode_eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiJsbHNqd3QiLCJwcm9kdWN0Q29kZSI6Ik9SREVSIiwidGVuYW50Tm8iOiJiZWVoaXZlLXNjZi5xaGhybHkuY24iLCJjb21wYW55VHlwZUtleSI6bnVsbCwiZXhwIjoxNzczNDc3OTI2LCJpYXQiOjE3NzM0NjcxMjYsImp0aSI6ImY5NWY4ZDgxLTYxZTctNGE3MC1hMzg2LWNhOTllMTJiMjU2YyJ9.TxMi3vhz4tj3y_a3hFEpE9XEcrN7YAuNb2da9Tl6opM')
    headers = merge_headers({'accept': 'application/json, text/plain, */*', 'accept-language': 'zh-CN,zh;q=0.9,en;q=0.8,en-GB;q=0.7,en-US;q=0.6', 'content-type': 'application/json;charset=UTF-8', 'origin': 'https://operation-platform.qhhrly.cn', 'referer': 'https://operation-platform.qhhrly.cn/archives-web/', 'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/134.0.0.0 Safari/537.36 Edg/134.0.0.0', 'x-requested-with': 'XMLHttpRequest'})
    body = {'productCode': 'ORDER', 'tenantNo': v('${tenantNo}'), 'companyTypeKey': 'SPY', 'menu': 'orderManage'}
    response_11 = request('post', url=url, headers=headers, json=body)
    assert response_11.json()['code'] == "200"

    # 12. POST /order-scfPc-web/ofOrder/pageOrder
    url = v('${domain_sp1}/order-scfPc-web/ofOrder/pageOrder')
    headers = merge_headers({'accept': 'application/json, text/plain, */*', 'accept-language': 'zh-CN,zh;q=0.9,en;q=0.8,en-GB;q=0.7,en-US;q=0.6', 'content-type': 'application/json', 'domain': v('${domain_sp}'), 'origin': v('${domain_sp1}'), 'referer': v('${domain_sp1}/order/'), 'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/134.0.0.0 Safari/537.36 Edg/134.0.0.0'})
    body = {'current': 1, 'size': 10, 'queryCondition': {'fuzzySourceOrderNo': '', 'fuzzyContractName': '', 'buyerCompanyId': '', 'sellerCompanyId': '', 'tradeStageList': [], 'fuzzyContractNo': '', 'queryStartDay': '', 'queryEndDay': ''}}
    response_12 = request('post', url=url, headers=headers, json=body)
    assert response_12.json()['code'] == "200"

    # 13. POST /order-scfPc-web/ofOrder/getOrderSummary
    url = v('${domain_sp1}/order-scfPc-web/ofOrder/getOrderSummary')
    headers = merge_headers({'accept': 'application/json, text/plain, */*', 'accept-language': 'zh-CN,zh;q=0.9,en;q=0.8,en-GB;q=0.7,en-US;q=0.6', 'content-type': 'application/json', 'domain': v('${domain_sp}'), 'origin': v('${domain_sp1}'), 'referer': v('${domain_sp1}/order/'), 'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/134.0.0.0 Safari/537.36 Edg/134.0.0.0'})
    body = {'fuzzySourceOrderNo': '', 'fuzzyContractName': '', 'buyerCompanyId': '', 'sellerCompanyId': '', 'tradeStageList': [], 'fuzzyContractNo': '', 'queryStartDay': '', 'queryEndDay': ''}
    response_13 = request('post', url=url, headers=headers, json=body)
    assert response_13.json()['code'] == "200"
