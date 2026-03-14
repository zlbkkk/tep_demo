#!/usr/bin/python
# encoding=utf-8

import sys
from pathlib import Path

# 允许以脚本方式运行：python D:\tep_demo\fixture\fixture_login.py
# 这时 sys.path 默认只有当前脚本目录（...\fixture），会导致 `import fixture.xxx` 失败。
_PROJECT_ROOT = str(Path(__file__).resolve().parents[1])
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)

import pytest
from tep import request


@pytest.fixture(scope='session')
def login():
    url = 'http://127.0.0.1:5000/login'
    headers = {'Content-Type': 'application/json'}
    body = {'username': 'dongfanger', 'password': '123456'}
    response = request('post', url=url, headers=headers, json=body)
    assert response.status_code < 400
    return {'Content-Type': 'application/json', 'Cookie': f'{response.json()["Cookie"]}'}

