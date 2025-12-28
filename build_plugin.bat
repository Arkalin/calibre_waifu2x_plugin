@echo off
chcp 65001 >nul
echo ================================
echo Calibre插件构建脚本
echo ================================
echo.

python build_plugin.py

echo.
echo 按任意键退出...
pause >nul

