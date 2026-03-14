#!/usr/bin/python
# encoding=utf-8

from __future__ import annotations

import json
import os
import re
import sys
from typing import Any, Dict, List, Optional, Tuple
from urllib.parse import urlencode, urlparse

import yaml


NOISE_HEADERS = {
    "sec-ch-ua", "sec-ch-ua-mobile", "sec-ch-ua-platform",
    "sec-fetch-dest", "sec-fetch-mode", "sec-fetch-site",
    "priority", "accept-encoding", "cache-control", 
    "connection", "host", "content-length",
    # HTTP/2 伪头部，requests 不支持
    ":authority", ":method", ":path", ":scheme",
}

STATIC_EXTS = (
    ".js", ".css", ".png", ".jpg", ".jpeg", ".gif",
    ".svg", ".webp", ".ico", ".html", ".htm", ".map",
    ".woff", ".woff2", ".ttf", ".eot", ".mp4", ".mp3",
)

SKIP_EXTRACT_KEYS = {
    "traceId", "traceid", "requestId", "requestid",
    "timestamp", "time", "date", "message", "msg",
    "code", "success", "ok", "status",
}

SKIP_MATCH_KEYS = {
    "productCode", "productType", "pageSize", "pageNum",
    "page", "size", "limit", "offset", "type", "flag",
    "codeType", "belongRegion",
}


def _load_domain_map(project_root: str) -> Dict[str, str]:
    env_yaml_path = os.path.join(project_root, "env.yaml")
    env_vars_path = os.path.join(project_root, "configs", "env_vars.yaml")
    if not os.path.exists(env_yaml_path) or not os.path.exists(env_vars_path):
        return {}
    with open(env_yaml_path, "r", encoding="utf-8") as f:
        env_name = (yaml.safe_load(f) or {}).get("env", "")
    with open(env_vars_path, "r", encoding="utf-8") as f:
        env_vars = yaml.safe_load(f) or {}
    domain_cfg = (env_vars.get(env_name) or {}).get("domain") or {}
    return {str(url).rstrip("/"): f"domain_{key}" for key, url in domain_cfg.items()}


def _is_static(url: str) -> bool:
    path = urlparse(url).path.lower()
    return any(path.endswith(ext) for ext in STATIC_EXTS)


def _parse_body(post_data: Optional[Dict[str, Any]]) -> Tuple[Optional[Any], bool]:
    """
    解析请求体
    返回：(body_data, is_file_upload)
    """
    if not post_data:
        return None, False
    mime = str(post_data.get("mimeType", "")).lower()
    text = post_data.get("text", "")
    
    # 检测文件上传：检查 mime 类型和 params 中是否有文件字段
    is_upload = False
    if "multipart/form-data" in mime:
        is_upload = True
    # 额外检查：如果 params 中有 filename 字段，也认为是文件上传
    params = post_data.get("params") or []
    for param in params:
        if param.get("fileName"):
            is_upload = True
            break
    
    if is_upload:
        return None, True
    
    if "json" in mime:
        try:
            return json.loads(text), False
        except Exception:
            return (text or None), False
    if "x-www-form-urlencoded" in mime:
        return ({p["name"]: p.get("value", "") for p in params} or None), False
    if text:
        try:
            return json.loads(text), False
        except Exception:
            return text, False
    return None, False


def _parse_query(query_string: List[Dict[str, str]]) -> Dict[str, str]:
    result: Dict[str, str] = {}
    for item in query_string:
        name = item.get("name", "")
        if name:
            result[name] = item.get("value", "")
    return result


def _parse_headers(headers: List[Dict[str, str]], domain_map: Dict[str, str]) -> Tuple[Dict[str, str], Dict[str, str]]:
    """
    解析请求头，过滤掉噪音请求头，并将域名替换为变量
    返回：(headers_dict, headers_with_vars)
    - headers_dict: 原始请求头字典
    - headers_with_vars: 域名已替换为变量的请求头字典
    """
    result: Dict[str, str] = {}
    result_with_vars: Dict[str, str] = {}
    
    for item in headers:
        name = item.get("name", "")
        value = item.get("value", "")
        if name and name.lower() not in NOISE_HEADERS:
            result[name] = value
            # 检查值中是否包含需要替换的域名
            value_with_var = value
            for domain_url, var_name in domain_map.items():
                if domain_url in value:
                    value_with_var = value.replace(domain_url, f"${{{var_name}}}")
            result_with_vars[name] = value_with_var
    
    return result, result_with_vars


def _parse_resp_body(entry: Dict[str, Any]) -> Optional[Any]:
    content = (entry.get("response") or {}).get("content") or {}
    mime = str(content.get("mimeType", "")).lower()
    text = content.get("text", "")
    if not text:
        return None
    if "json" in mime or text.strip().startswith("{") or text.strip().startswith("["):
        try:
            return json.loads(text)
        except Exception:
            return None
    return None


def _flatten_json(obj: Any, prefix: str = "") -> Dict[str, List[str]]:
    result: Dict[str, List[str]] = {}

    def _walk(node: Any, path: str) -> None:
        if isinstance(node, dict):
            for k, v in node.items():
                if k in SKIP_EXTRACT_KEYS:
                    continue
                _walk(v, f"{path}.{k}")
        elif isinstance(node, list):
            for i, v in enumerate(node):
                _walk(v, f"{path}[{i}]")
        elif isinstance(node, bool):
            return
        elif node is None or node == "":
            return
        else:
            key = str(node)
            if key not in result:
                result[key] = []
            result[key].append(path)

    _walk(obj, prefix)
    return result


def _to_jmespath(path: str) -> str:
    """把内部路径统一转为 jmespath 格式（去掉 $ 和开头的点）。"""
    p = path
    if p.startswith("$"):
        p = p[1:]
    return p.lstrip(".")


def _convert_jmespath_to_python(jmespath: str, base_var: str) -> str:
    """
    将 jmespath 路径转换为 Python 字典/列表访问语法
    例如：
      data.field -> base_var['data']['field']
      data.list[0].field -> base_var['data']['list'][0]['field']
    """
    if not jmespath:
        return base_var
    
    result = base_var
    parts = []
    current = ""
    
    i = 0
    while i < len(jmespath):
        char = jmespath[i]
        if char == '.':
            if current:
                parts.append(('key', current))
                current = ""
        elif char == '[':
            if current:
                parts.append(('key', current))
                current = ""
            # 找到对应的 ]
            j = i + 1
            while j < len(jmespath) and jmespath[j] != ']':
                j += 1
            index = jmespath[i+1:j]
            parts.append(('index', index))
            i = j
        else:
            current += char
        i += 1
    
    if current:
        parts.append(('key', current))
    
    for part_type, part_value in parts:
        if part_type == 'key':
            result += f"['{part_value}']"
        else:  # index
            result += f"[{part_value}]"
    
    return result


def _collect_req_values(body: Optional[Any], params: Optional[Dict]) -> Dict[str, str]:
    result: Dict[str, str] = {}

    def _walk(node: Any, key_hint: str = "") -> None:
        if isinstance(node, dict):
            for k, v in node.items():
                if k in SKIP_MATCH_KEYS:
                    continue
                _walk(v, k)
        elif isinstance(node, list):
            for item in node:
                _walk(item, key_hint)
        elif isinstance(node, bool):
            return
        else:
            if node is None or node == "":
                return
            val = str(node)
            if len(val) >= 4 and key_hint and key_hint not in SKIP_MATCH_KEYS:
                result[key_hint] = val

    if body is not None:
        _walk(body)
    if params:
        for k, v in params.items():
            if k in SKIP_MATCH_KEYS:
                continue
            val = str(v)
            if len(val) >= 4:
                result[k] = val

    return result


def _find_correlations(
    req_values: Dict[str, str],
    prev_flat_maps: List[Tuple[int, Dict[str, List[str]]]],
) -> List[Tuple[str, int, str, str]]:
    correlations: List[Tuple[str, int, str, str]] = []
    matched_values: set = set()

    for field_name, value in req_values.items():
        if value in matched_values:
            continue
        for step_idx, flat_map in reversed(prev_flat_maps):
            if value in flat_map:
                paths = flat_map[value]
                best_path = paths[0]
                for p in paths:
                    leaf = p.rsplit(".", 1)[-1].lower().strip("[]0123456789")
                    if field_name.lower() in leaf or leaf in field_name.lower():
                        best_path = p
                        break
                correlations.append((field_name, step_idx, best_path, value))
                matched_values.add(value)
                break

    return correlations


def _build_url_expr(raw_url: str, params: Optional[Dict], domain_map: Dict[str, str]) -> Tuple[str, bool]:
    p = urlparse(raw_url)
    base = f"{p.scheme}://{p.netloc}" if p.scheme and p.netloc else ""
    path = p.path or ""

    if base and base in domain_map:
        var_name = domain_map[base]
        url_str = f"${{{var_name}}}{path}"
        unregistered = False
    else:
        url_str = f"{base}{path}"
        unregistered = True

    if params:
        # 已关联的变量引用（形如 ${xxx}）不能走 urlencode，直接拼接
        parts = []
        for k, v in params.items():
            if str(v).startswith("${"):
                parts.append(f"{k}={v}")
            else:
                parts.append(urlencode({k: v}))
        url_str = f"{url_str}?{'&'.join(parts)}"

    return repr(url_str), unregistered


def _is_api_entry(entry: Dict[str, Any]) -> bool:
    req = entry.get("request") or {}
    url = str(req.get("url") or "")
    if not url or _is_static(url):
        return False
    # 过滤掉不需要的接口
    if "/userInfo/getCurrentCustInfo" in url:
        return False
    method = str(req.get("method") or "").upper()
    return method in {"GET", "POST", "PUT", "DELETE", "PATCH"}


def _global_dedupe(entries: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    seen: set = set()
    result: List[Dict[str, Any]] = []
    for e in entries:
        req = e.get("request") or {}
        method = str(req.get("method") or "").upper()
        path = urlparse(str(req.get("url") or "")).path
        body_sig = json.dumps(req.get("postData"), sort_keys=True, default=str)
        sig = (method, path, body_sig)
        if sig in seen:
            continue
        seen.add(sig)
        result.append(e)
    return result


def _apply_corr_to_body(body: Any, corr_map: Dict[str, str], value_map: Dict[str, str]) -> Any:
    """
    递归替换 body 中的关联变量
    - corr_map: {field_name: var_name} 用于替换字典的键
    - value_map: {value: var_name} 用于替换具体的值（包括数组元素）
    """
    if isinstance(body, dict):
        result = {}
        for k, v in body.items():
            # 如果键名匹配，替换整个值
            if k in corr_map:
                result[k] = f"__VAR__{corr_map[k]}__"
            else:
                # 否则递归处理值
                result[k] = _apply_corr_to_body(v, corr_map, value_map)
        return result
    elif isinstance(body, list):
        # 递归处理数组中的每个元素
        return [_apply_corr_to_body(item, corr_map, value_map) for item in body]
    else:
        # 检查值是否需要替换
        if body is not None and str(body) in value_map:
            return f"__VAR__{value_map[str(body)]}__"
        return body


def _render_body_repr(body: Any, corr_map: Dict[str, str], value_map: Dict[str, str]) -> str:
    """
    渲染 body 的 Python 代码表示，将占位符替换为 v('${var}') 调用
    """
    patched = _apply_corr_to_body(body, corr_map, value_map)
    raw = repr(patched)
    
    # 收集所有需要替换的变量名（去重）
    all_var_names = set(corr_map.values()) | set(value_map.values())
    
    # 替换所有占位符
    for var_name in all_var_names:
        placeholder = repr(f"__VAR__{var_name}__")
        # 使用 replace 而不是 replace(..., 1)，以处理同一变量出现多次的情况
        raw = raw.replace(placeholder, f"v('${{{var_name}}}')")
    
    return raw


def _render_headers_repr(headers: Dict[str, str]) -> str:
    """
    渲染 headers 的 Python 代码表示，将 ${domain_xxx} 替换为 v('${domain_xxx}')
    """
    # 先将 headers 转为字符串表示
    result = {}
    for key, value in headers.items():
        # 检查值中是否包含 ${...} 占位符
        if '${' in value:
            # 标记需要替换的值
            result[key] = f"__VAR_PLACEHOLDER__{value}__VAR_PLACEHOLDER__"
        else:
            result[key] = value
    
    raw = repr(result)
    
    # 替换所有标记的占位符
    import re as re_module
    # 匹配 '__VAR_PLACEHOLDER__....__VAR_PLACEHOLDER__' 模式
    pattern = r"'__VAR_PLACEHOLDER__(.+?)__VAR_PLACEHOLDER__'"
    
    def replacer(match):
        content = match.group(1)
        # 将内容中的 ${xxx} 替换为 v('${xxx}')
        return f"v('{content}')"
    
    raw = re_module.sub(pattern, replacer, raw)
    
    return raw


class HarToTestcase:
    def __init__(self, har_path: str, output_py_path: str, project_root: str):
        self.har_path = har_path
        self.output_py_path = output_py_path
        self.project_root = project_root

    def _load_entries(self) -> List[Dict[str, Any]]:
        with open(self.har_path, "r", encoding="utf-8") as f:
            har = json.load(f)
        return har.get("log", {}).get("entries", [])

    def render(self) -> str:
        entries = self._load_entries()
        entries = [e for e in entries if _is_api_entry(e)]
        entries = _global_dedupe(entries)
        domain_map = _load_domain_map(self.project_root)

        flat_maps: List[Tuple[int, Dict[str, List[str]]]] = []
        for idx, entry in enumerate(entries, start=1):
            resp_body = _parse_resp_body(entry)
            flat = _flatten_json(resp_body) if resp_body is not None else {}
            flat_maps.append((idx, flat))

        lines: List[str] = []
        lines.append("from tep import request")
        lines.append("from tep import v")
        lines.append("import os")
        lines.append("")
        lines.append("from data.GlobalData import GlobalData")
        lines.append("from fixture.login.fixture_env_vars import Vars")
        lines.append("")
        lines.append("")

        func_name = os.path.splitext(os.path.basename(self.output_py_path))[0]
        if not func_name.startswith("test_"):
            func_name = f"test_{func_name}"
        lines.append(f"def {func_name}(login_pc):")

        if not entries:
            lines.append("    assert True")
            lines.append("")
            return "\n".join(lines)
        
        # 添加 login_pc cookie 注入逻辑
        lines.append("    # 使用 login_pc 的 headers（包含 cookie）")
        lines.append("    auth_headers = login_pc")
        lines.append("    ")
        lines.append("    # 辅助函数：合并认证 headers 和请求特定 headers")
        lines.append("    def merge_headers(request_headers):")
        lines.append("        return {**auth_headers, **request_headers}")
        lines.append("    ")
        
        # 检查是否有文件上传接口，如果有则添加项目根目录查找代码
        has_file_upload = any(
            _parse_body(e.get("request", {}).get("postData"))[1] 
            for e in entries
        )
        if has_file_upload:
            lines.append("    # 动态查找项目根目录（包含 file 文件夹的目录）")
            lines.append("    current_dir = os.path.dirname(os.path.abspath(__file__))")
            lines.append("    while current_dir and not os.path.exists(os.path.join(current_dir, 'file')):")
            lines.append("        parent = os.path.dirname(current_dir)")
            lines.append("        if parent == current_dir:")
            lines.append("            break")
            lines.append("        current_dir = parent")
        lines.append("    ")

        unregistered_domains: List[str] = []
        step_lines: List[str] = []

        # 第一遍：分析所有步骤的关联关系，预先建立 extract_vars
        # extract_vars[src_step_idx] = {var_name: jsonpath}
        extract_vars: Dict[int, Dict[str, str]] = {}
        # all_corr_maps[idx] = {field_name: var_name}
        all_corr_maps: Dict[int, Dict[str, str]] = {}
        all_params_corr: Dict[int, Dict[str, str]] = {}
        all_value_maps: Dict[int, Dict[str, str]] = {}  # 新增：存储每个步骤的值映射

        for idx, entry in enumerate(entries, start=1):
            req = entry.get("request") or {}
            params = _parse_query(req.get("queryString") or [])
            body, is_file_upload = _parse_body(req.get("postData"))
            req_values = _collect_req_values(body, params or None)
            correlations = _find_correlations(req_values, flat_maps[:idx - 1])

            corr_map: Dict[str, str] = {}
            params_corr: Dict[str, str] = {}
            value_map: Dict[str, str] = {}  # 新增：值到变量名的映射
            
            for field_name, src_step, jpath, value in correlations:
                var_name = re.sub(r"[^a-zA-Z0-9_]", "_", field_name)
                corr_map[field_name] = var_name
                value_map[value] = var_name  # 记录值的映射关系
                if field_name in params:
                    params_corr[field_name] = var_name
                if src_step not in extract_vars:
                    extract_vars[src_step] = {}
                if var_name not in extract_vars[src_step]:
                    extract_vars[src_step][var_name] = jpath

            all_corr_maps[idx] = corr_map
            all_params_corr[idx] = params_corr
            all_value_maps[idx] = value_map  # 保存值映射

        # 第二遍：生成代码
        for idx, entry in enumerate(entries, start=1):
            req = entry.get("request") or {}
            method = str(req.get("method") or "GET").lower()
            raw_url = str(req.get("url") or "")
            params = _parse_query(req.get("queryString") or [])
            body, is_file_upload = _parse_body(req.get("postData"))
            headers_raw, headers_with_vars = _parse_headers(req.get("headers") or [], domain_map)

            p = urlparse(raw_url)
            path = p.path
            base = f"{p.scheme}://{p.netloc}" if p.scheme and p.netloc else ""

            corr_map = all_corr_maps[idx]
            params_corr = all_params_corr[idx]
            value_map = all_value_maps[idx]  # 获取值映射

            url_params: Optional[Dict] = None
            if params:
                url_params = {
                    k: (f"${{{params_corr[k]}}}" if k in params_corr else v)
                    for k, v in params.items()
                }

            url_repr, unregistered = _build_url_expr(raw_url, url_params, domain_map)

            if unregistered and base and base not in unregistered_domains:
                unregistered_domains.append(base)

            step_lines.append(f"    # {idx}. {method.upper()} {path}")
            if unregistered:
                step_lines.append(
                    f"    # TODO: '{base}' 未在 configs/env_vars.yaml 中登记，"
                    f"建议补充后改为 v('${{domain_xxx}}{path}')"
                )
            step_lines.append(f"    url = v({url_repr})")
            
            # 生成请求头（使用变量化的版本，并合并 login_pc 的 cookie）
            if headers_with_vars:
                # 文件上传接口需要过滤掉 content-type，让 requests 自动设置
                if is_file_upload:
                    headers_for_upload = {k: v for k, v in headers_with_vars.items() if k.lower() != 'content-type'}
                    headers_repr = _render_headers_repr(headers_for_upload)
                else:
                headers_repr = _render_headers_repr(headers_with_vars)
                step_lines.append(f"    headers = merge_headers({headers_repr})")
                headers_arg = "headers=headers"
            else:
                headers_arg = "headers=auth_headers"

            if is_file_upload:
                # 文件上传接口
                step_lines.append(f"    file_path = os.path.join(current_dir, 'file', 'upload_file', '202503011321256376686.pdf')")
                step_lines.append(f"    files = {{'file': open(file_path, 'rb')}}")
                step_lines.append(
                    f"    response_{idx} = request('{method}', url=url, {headers_arg}, files=files)"
                )
            elif method in {"post", "put", "patch", "delete"} and body is not None:
                body_repr = _render_body_repr(body, corr_map, value_map)
                step_lines.append(f"    body = {body_repr}")
                step_lines.append(
                    f"    response_{idx} = request('{method}', url=url, {headers_arg}, json=body)"
                )
            else:
                step_lines.append(
                    f"    response_{idx} = request('{method}', url=url, {headers_arg})"
                )

            step_lines.append(f"    assert response_{idx}.json()['code'] == \"200\"")

            if idx in extract_vars:
                step_lines.append("    # 关联参数提取")
                # 如果有多个变量需要提取，先获取 json 数据到变量
                if len(extract_vars[idx]) > 1:
                    step_lines.append(f"    data_{idx} = response_{idx}.json()")
                    for var_name, jpath in extract_vars[idx].items():
                        # 将 jmespath 转换为 Python 字典访问语法
                        json_path = _to_jmespath(jpath)
                        # 转换路径：data.field -> ['data']['field']
                        # 转换路径：data.list[0].field -> ['data']['list'][0]['field']
                        py_access = _convert_jmespath_to_python(json_path, f"data_{idx}")
                        step_lines.append(f"    v('{var_name}', {py_access})")
                else:
                    # 只有一个变量，直接使用 response.json()
                    for var_name, jpath in extract_vars[idx].items():
                        json_path = _to_jmespath(jpath)
                        py_access = _convert_jmespath_to_python(json_path, f"response_{idx}.json()")
                        step_lines.append(f"    v('{var_name}', {py_access})")

            step_lines.append("")

        # 收集所有使用的域名变量
        used_domains = set()
        for line in step_lines:
            # 查找 ${domain_xxx} 模式
            import re as re_module
            matches = re_module.findall(r'\$\{(domain_\w+)\}', line)
            used_domains.update(matches)
        
        # 添加域名变量初始化代码
        if used_domains:
            lines.append("    # 初始化域名变量")
            lines.append("    v({")
            for domain_var in sorted(used_domains):
                # 提取 domain_xxx 中的 xxx 部分
                domain_key = domain_var.replace('domain_', '')
                lines.append(f"        '{domain_var}': Vars.case_vars.domain.get('{domain_key}', ''),")
            lines.append("    })")
            lines.append("    ")
        
        if unregistered_domains:
            lines.append(
                "    # *** 以下域名未在 configs/env_vars.yaml 中登记，URL 已硬编码 ***"
            )
            for d in unregistered_domains:
                lines.append(f"    # 未登记域名: {d}")
            lines.append(
                "    # 请在 env_vars.yaml 各环境下的 domain 节点补充，"
                "然后将对应 URL 改为 v('${domain_xxx}/...')"
            )
            lines.append("")

        lines.extend(step_lines)
        return "\n".join(lines)

    def write(self) -> str:
        content = self.render()
        os.makedirs(os.path.dirname(self.output_py_path), exist_ok=True)
        with open(self.output_py_path, "w", encoding="utf-8", newline="\n") as f:
            f.write(content)
            if not content.endswith("\n"):
                f.write("\n")
        return self.output_py_path


def main() -> None:
    if len(sys.argv) >= 2:
        har_in = sys.argv[1]
    else:
        har_in = os.environ.get("HAR_IN")

    if not har_in:
        raise SystemExit(
            "Usage: python har_to_testcase.py <xxx.har>\n"
            "Or set env var HAR_IN=<xxx.har>"
        )

    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    base_name = os.path.splitext(os.path.basename(har_in))[0]
    
    # 按照功能模块分层：功能_动作.har -> tests/功能/test_功能_动作.py
    if "_" in base_name:
        module_name = base_name.split("_")[0]
        out_path = os.path.join(project_root, "tests", module_name, f"test_{base_name}.py")
    else:
        # 如果没有下划线，直接放在 tests 目录下
    out_path = os.path.join(project_root, "tests", f"test_{base_name}.py")

    gen = HarToTestcase(
        har_path=har_in,
        output_py_path=out_path,
        project_root=project_root,
    )
    out = gen.write()
    print(f"Generated: {out}")


if __name__ == "__main__":
    main()
