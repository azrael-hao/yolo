# Windows 系统安装指南

本文档专门针对 Windows 系统用户。

## 🚨 常见问题：dlib 安装失败

如果你遇到以下错误：
```
ERROR: Failed building wheel for dlib
CMake is not installed on your system!
```

**不要慌！** 这是 Windows 系统的常见问题，有简单的解决方案。

---

## ✅ 推荐方案：使用预编译版本（最简单）

### 方法1: 使用自动安装脚本（推荐）

```cmd
# 双击运行或在命令行执行
install_windows.bat
```

这个脚本会自动：
1. 检查 Python 版本
2. 升级 pip
3. 安装预编译的 dlib-binary
4. 安装其他依赖
5. 测试安装

### 方法2: 手动安装预编译版本

```cmd
# 1. 升级 pip
python -m pip install --upgrade pip

# 2. 安装预编译的 dlib（重要！）
pip install dlib-binary

# 3. 安装其他依赖
pip install -r requirements-windows.txt
```

### 方法3: 使用 Anaconda（推荐给新手）

```cmd
# 1. 下载并安装 Anaconda
# https://www.anaconda.com/download

# 2. 创建虚拟环境
conda create -n yolo python=3.9
conda activate yolo

# 3. 安装 dlib
conda install -c conda-forge dlib

# 4. 安装其他依赖
pip install -r requirements.txt
```

---

## 🔧 高级方案：从源码编译（不推荐）

如果你确实需要从源码编译 dlib，需要以下步骤：

### 1. 安装 Visual Studio Build Tools

下载并安装 [Visual Studio Build Tools](https://visualstudio.microsoft.com/downloads/)

- 选择 "Desktop development with C++"
- 包含 CMake 工具

### 2. 安装 CMake

下载并安装 [CMake](https://cmake.org/download/)

- 选择 "Add CMake to system PATH"

### 3. 验证安装

```cmd
cmake --version
```

### 4. 安装 dlib

```cmd
pip install dlib
```

---

## 📦 完整安装步骤

### 步骤1: 安装 Python

1. 下载 [Python 3.9+](https://www.python.org/downloads/)
2. 安装时勾选 "Add Python to PATH"
3. 验证安装：
   ```cmd
   python --version
   ```

### 步骤2: 克隆项目

```cmd
git clone https://github.com/azrael-hao/yolo.git
cd yolo
```

### 步骤3: 创建虚拟环境（推荐）

```cmd
python -m venv venv
venv\Scripts\activate
```

### 步骤4: 安装依赖

**方式A: 使用自动脚本**
```cmd
install_windows.bat
```

**方式B: 手动安装**
```cmd
pip install -r requirements-windows.txt
```

### 步骤5: 测试安装

```cmd
python tools/quick_test.py
```

---

## 🎮 GPU 支持（可选）

### 检查 GPU

```cmd
nvidia-smi
```

### 安装 CUDA 版本的 PyTorch

```cmd
# CUDA 11.8
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu118

# CUDA 12.1
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu121
```

### 验证 GPU

```python
import torch
print(f"CUDA 可用: {torch.cuda.is_available()}")
print(f"GPU 名称: {torch.cuda.get_device_name(0)}")
```

---

## ❓ 常见问题

### Q1: 为什么推荐使用 dlib-binary？

**A**: `dlib-binary` 是预编译版本，无需安装 CMake 和 Visual Studio，安装简单快速。

### Q2: dlib-binary 和 dlib 有什么区别？

**A**: 功能完全相同，只是安装方式不同。`dlib-binary` 是社区提供的预编译版本。

### Q3: 安装后导入错误怎么办？

**A**: 
```cmd
# 卸载重装
pip uninstall dlib face-recognition
pip install dlib-binary
pip install face-recognition
```

### Q4: 能否不安装人脸识别？

**A**: 可以！如果只需要手势识别（不需要识别特定人员）：

```cmd
# 最小化安装
pip install ultralytics opencv-python numpy
```

然后使用时不指定 `target_person` 参数。

### Q5: 安装速度慢怎么办？

**A**: 使用国内镜像源：

```cmd
pip install -r requirements-windows.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

---

## 🚀 快速开始

安装完成后：

```cmd
# 1. 注册人员
python tools/realtime_quick_start.py --register

# 2. 开始识别
python run.py

# 或使用快捷方式
python tools/realtime_quick_start.py
```

---

## 📊 系统要求

### 最低配置
- Windows 10 (64位)
- Python 3.8+
- 4GB RAM
- 集成显卡

### 推荐配置
- Windows 11 (64位)
- Python 3.9+
- 8GB RAM
- NVIDIA GPU (GTX 1660+)

---

## 🆘 获取帮助

如果遇到问题：

1. **查看错误信息**
   ```cmd
   python tools/quick_test.py
   ```

2. **检查依赖**
   ```cmd
   pip list | findstr "dlib face-recognition ultralytics opencv"
   ```

3. **重新安装**
   ```cmd
   pip uninstall -y dlib face-recognition
   pip install dlib-binary face-recognition
   ```

4. **创建 Issue**
   - GitHub: https://github.com/azrael-hao/yolo/issues
   - 附上错误信息和系统信息

---

## 📝 安装检查清单

安装完成后，确认以下内容：

- [ ] Python 3.8+ 已安装
- [ ] 虚拟环境已创建（推荐）
- [ ] dlib-binary 已安装
- [ ] face-recognition 已安装
- [ ] ultralytics 已安装
- [ ] opencv-python 已安装
- [ ] 测试脚本运行成功
- [ ] 摄像头可以打开（如需实时识别）

---

## 🎉 安装成功！

现在你可以：

```cmd
# 快速启动
python run.py

# 查看帮助
python tools/realtime_quick_start.py --help

# 性能测试
python tools/benchmark_performance.py
```

**祝使用愉快！** 🚀

---

## 📚 相关文档

- [通用安装指南](INSTALL.md)
- [快速开始](docs/REALTIME_QUICKSTART.md)
- [完整文档](docs/INDEX.md)
- [故障排除](docs/README_REALTIME.md#常见问题)
