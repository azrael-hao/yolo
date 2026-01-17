@echo off
REM Windows 系统快速安装脚本

echo ========================================
echo YOLO 手势识别系统 - Windows 安装脚本
echo ========================================
echo.

REM 检查 Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未检测到 Python，请先安装 Python 3.8+
    echo 下载地址: https://www.python.org/downloads/
    pause
    exit /b 1
)

echo [1/4] 检测到 Python 版本:
python --version
echo.

REM 升级 pip
echo [2/4] 升级 pip...
python -m pip install --upgrade pip
echo.

REM 安装依赖（使用 Windows 专用版本）
echo [3/4] 安装依赖包（使用预编译版本）...
echo 注意: 使用 dlib-binary 避免编译问题
python -m pip install -r requirements-windows.txt
echo.

REM 测试安装
echo [4/4] 测试安装...
python tools/quick_test.py
echo.

echo ========================================
echo 安装完成！
echo ========================================
echo.
echo 快速开始:
echo   python run.py
echo.
echo 或注册人员:
echo   python tools/realtime_quick_start.py --register
echo.
pause
