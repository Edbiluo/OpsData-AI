@echo off
REM 抖音数据采集系统 v4.0 - Windows启动脚本

cd /d "%~dp0"
python main.py

if %ERRORLEVEL% NEQ 0 (
    echo [%date% %time%] 执行失败 >> run.log
    exit /b %ERRORLEVEL%
)

echo [%date% %time%] 执行成功 >> run.log
exit /b 0
