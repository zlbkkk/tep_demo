@echo off
chcp 65001 >nul
title 产融造数工具

:: ========================================
:: 配置参数 - 请根据实际情况修改
:: ========================================
set "GITLAB_URL=https://git.hrlyit.com"
set "PROJECT_PATH=lls_autotest/fbp/toolupdate"
set "BRANCH=main"
set "AUTO_UPDATE=1"

:: ========================================
:: 程序开始
:: ========================================
echo ========================================
echo           产融造数工具启动器
echo ========================================
echo.

:: 检查是否启用自动更新
if "%AUTO_UPDATE%"=="0" (
    echo 自动更新已禁用，直接启动程序...
    goto :start_program
)

echo 正在检查更新...

:: 检查网络连接
ping -n 1 8.8.8.8 >nul 2>&1
if %errorlevel% neq 0 (
    echo 网络连接失败，跳过更新检查
    goto :start_program
)

:: 获取远程版本信息
echo 正在获取远程版本信息...
set "VERSION_URL=%GITLAB_URL%/%PROJECT_PATH%/-/raw/%BRANCH%/tool/version.txt"

:: 使用curl替代PowerShell，修复重定向问题
curl -s --connect-timeout 10 "%VERSION_URL%" -o temp_version.txt
if %errorlevel% neq 0 (
    set "REMOTE_VERSION=ERROR"
) else (
    if exist "temp_version.txt" (
        for /f "tokens=*" %%i in (temp_version.txt) do set "REMOTE_VERSION=%%i"
        del "temp_version.txt"
    ) else (
        set "REMOTE_VERSION=ERROR"
    )
)

if "%REMOTE_VERSION%"=="ERROR" (
    echo 无法获取远程版本信息，可能是网络问题或服务器不可用
    goto :start_program
)

:: 获取本地版本
if exist "version.txt" (
    for /f "tokens=*" %%i in (version.txt) do set "LOCAL_VERSION=%%i"
) else (
    set "LOCAL_VERSION=1.0.0"
    echo %LOCAL_VERSION% > "version.txt"
)

echo 本地版本: %LOCAL_VERSION%
echo 远程版本: %REMOTE_VERSION%

:: 比较版本
if "%LOCAL_VERSION%"=="%REMOTE_VERSION%" (
    echo 已是最新版本
    goto :start_program
)

echo.
echo 发现新版本 %REMOTE_VERSION%，正在下载...
set "EXE_URL=%GITLAB_URL%/%PROJECT_PATH%/-/raw/%BRANCH%/tool/make_data.exe"
echo 下载地址: %EXE_URL%

:: 下载新版本 - 使用curl替代PowerShell
echo 正在下载新版本，请稍候...
curl -L --connect-timeout 60 -o "make_data_temp.exe" "%EXE_URL%"

if %errorlevel% neq 0 (
    echo 下载失败，请检查网络连接或稍后重试
    if exist "make_data_temp.exe" del "make_data_temp.exe"
    goto :start_program
)

:: 检查下载的文件
if not exist "make_data_temp.exe" (
    echo 下载的文件不存在
    goto :start_program
)

:: 检查文件大小
for %%A in ("make_data_temp.exe") do set "TEMP_SIZE=%%~zA"
if %TEMP_SIZE% LSS 1000000 (
    echo 下载的文件可能不完整，文件大小: %TEMP_SIZE% 字节
    del "make_data_temp.exe"
    goto :start_program
)

echo 下载完成，文件大小: %TEMP_SIZE% 字节

:: 备份当前版本
if exist "make_data.exe" (
    echo 正在备份当前版本...
    copy "make_data.exe" "make_data_backup.exe" >nul
    if %errorlevel% neq 0 (
        echo 备份失败，取消更新
        del "make_data_temp.exe"
        goto :start_program
    )
)

:: 替换程序
echo 正在应用更新...
move "make_data_temp.exe" "make_data.exe" >nul
if %errorlevel% neq 0 (
    echo 更新失败，正在恢复备份...
    if exist "make_data_backup.exe" move "make_data_backup.exe" "make_data.exe" >nul
    goto :start_program
)

:: 更新版本号
echo %REMOTE_VERSION% > "version.txt"

echo 更新完成！新版本: %REMOTE_VERSION%

:: 删除备份文件
if exist "make_data_backup.exe" del "make_data_backup.exe"

:start_program
echo.
echo 启动程序...
if exist "make_data.exe" (
    start "" "make_data.exe"
    echo 程序已启动
) else (
    echo 错误: 未找到 make_data.exe 文件
    echo 请确保程序文件存在
)

echo.
echo 按任意键退出...
pause >nul
