@echo off
REM 修复 Windows 系统 dlib 安装问题

echo ========================================
echo 修复 dlib 安装问题
echo ========================================
echo.

echo [1/3] 卸载现有的 dlib 和 face-recognition...
pip uninstall -y dlib face-recognition
echo.

echo [2/3] 安装预编译版本 dlib-binary...
pip install dlib-binary
echo.

echo [3/3] 重新安装 face-recognition...
pip install face-recognition
echo.

echo ========================================
echo 修复完成！
echo ========================================
echo.

echo 测试安装:
python -c "import dlib; import face_recognition; print('✓ dlib 和 face_recognition 安装成功！')"
echo.

pause
