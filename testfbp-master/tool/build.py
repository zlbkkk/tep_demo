# -*- coding: utf-8 -*-
"""
@Time  ： 2025/4/16 12:30
@Auth  ： huangliyu
@Email :huangliyu@linklogis.com
@Team  : 产融平台
@project ：Fbp
"""
import os
import shlex

from utils.file_handle import read_config_data
from utils.log import logger
import subprocess
import sys
import platform


def build2(method="nuitka"):
    global final_cmd
    if method == "nuitka":
        cmd_dict = read_config_data(file_type='yaml', file_path='tool/nuitka.yaml')
        cmd_base = 'nuitka --standalone --onefile --remove-output'
        final_cmd = cmd_base + ' '.join([f"{k}={v}" for k, v in cmd_dict.items()]) + ' make_data.py'
    elif method == "pyinstaller":
        final_cmd = 'pyinstaller make_data.spec'
    else:
        logger.error(f"暂不支持的打包方式：{method}")
    logger.info(f"执行的命令为：{final_cmd}")

    return final_cmd


def build(method="nuitka"):
    try:
        # 获取项目根目录
        project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
        print(project_root)
        global command, result
        if method == "nuitka":
            # 构建命令参数列表
            command = [
                sys.executable,  # Python 的内置属性,确保使用当前的Python环境来执行命令
                "-m",  # Python 解释器的命令行参数，表示 以模块模式运行指定的 Python 包/模块
                "nuitka",
                "--standalone",
                "--onefile",
                "--show-progress",  # 显示编译进度
                "--nofollow-imports",  # 不深度分析导入的模块
                "--python-flag=no_asserts",  # 禁用断言优化
                "--output-dir=dist",
                "--include-package=tool.business,services,utils",
                f"--include-data-dir={os.path.join(project_root, 'resource')}=resource",  # 目录用 --include-data-dir
                f"--include-data-file={os.path.join(project_root, 'tool/business/params_ref.yaml')}=tool/business",
                f"--windows-icon-from-ico={os.path.join(project_root, 'tool/exe.ico')}",  # 单个文件用--include-data-file
                # "--enable-plugin=upx",
                # f"--upx={os.path.join(upx_install_dir, 'upx.exe')}"
                # "--lto=yes",
                "--output-filename=make_data2.exe",
                os.path.join(project_root, "tool/make_data.py")
            ]
        elif method == "pyinstaller":
            command = [
                sys.executable,  # Python 的内置属性,确保使用当前的Python环境来执行命令
                "-m",  # Python 解释器的命令行参数，表示 以模块模式运行指定的 Python 包/模块
                "PyInstaller",
                "make_data.spec"
            ]
        # Windows 需要 shell=True
        use_shell = platform.system() == "Windows"
        logger.info(f"执行的命令为：\r\n{shlex.join(command)}")
        # 执行命令
        with subprocess.Popen(
                command,
                stdout=subprocess.PIPE,  # 捕获标准输出
                stderr=subprocess.STDOUT,  # 捕获错误输出
                encoding='utf-8',  # 强制使用 utf-8 解码
                text=True,  # 以文本模式（字符串）返回输出
                shell=use_shell,  # 是否通过 shell 执行（Windows 通常需要 True）
                bufsize=1,  # 行缓冲
                universal_newlines=True
        ) as proc:
            # 实时打印输出
            while True:
                line = proc.stdout.readline()
                if not line and proc.poll() is not None:
                    break
                logger.info(line)
            if proc.returncode != 0:
                raise subprocess.CalledProcessError(proc.returncode, command)

    except KeyboardInterrupt:
        proc.terminate()


if __name__ == '__main__':
    # build(method="pyinstaller")
    build(method="pyinstaller")
