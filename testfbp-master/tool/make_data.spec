# -*- mode: python ; coding: utf-8 -*-

block_cipher = None
init_dir='D:\TestFbp\\' # 替换成自己本地项目的根目录
a = Analysis(
    ['make_data.py'],
    pathex=[init_dir],  # 添加项目根目录到搜索路径
    binaries=[],
    #将配置文件打包到.exe执行目录下
      datas=[(init_dir+'configs','configs'),
      (init_dir+'env.yaml','.'),
      (init_dir+'tool\\business\\params_ref.yaml','tool\\business'),
      (init_dir+'resource','resource'),
      (init_dir+'services\\cust\\init_cust_info1.json','services\\cust'),
      (init_dir+'services\\cust\\init_cust_info2_fen.json','services\\cust'),
      (init_dir+'services\\cust\\init_cust_info2_zong.json','services\\cust'),
      (init_dir+'services\\cust\\init_cust_info3.json','services\\cust'),
      (init_dir+'services\\cust\\init_cust_info4.json','services\\cust'),
      (init_dir+'services\\cust\\init_cust_info_simple.json','services\\cust'),
      (init_dir+'files','files'),
#      (init_dir+'tool\\start_with_update.bat','.'),
#      (init_dir+'tool\\version.txt','.')
      ],
# 显式声明隐藏模块
    hiddenimports=[
        'tool.business.create_license',
        'tool.read_params',
        'utils.log',
        'numpy'
        ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        'scipy',
        'pandas',
        'matplotlib',
        'tkinter',
        'unittest',
        'notebook',
        'test',
        'pytest',
#        'allure',
        'tep',
        'allure-pytest',
        'robotframework',
        'numpy.random._examples',
        ],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)
pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='make_data',
    debug=False,
    bootloader_ignore_signals=False,
    onefile=True,      # 生成单个 .exe 文件
    upx=True,
    upx_dir='D:\\Program Files (x86)\\upx-5.0.0-win64',
    upx_exclude=[],
    strip=False,          # 移除调试符号（减小体积）
    optimize=2,      # 启用字节码优化
    noarchive=False,     # 保持为 False（若为 True 会禁用压缩，反而增大体积）
    runtime_tmpdir=None,
    console=True,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=['exe.ico'],
    version='file_version_info.txt',
)
