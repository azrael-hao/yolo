# 安装指南

本文档提供详细的安装和配置说明。

## 📋 系统要求

### 最低要求
- **操作系统**: Windows 10+, Ubuntu 18.04+, macOS 10.14+
- **Python**: 3.8 或更高版本
- **内存**: 2GB RAM
- **显卡**: 集成显卡
- **其他**: 摄像头（实时识别需要）

### 推荐配置
- **操作系统**: Windows 11, Ubuntu 20.04+, macOS 11+
- **Python**: 3.9 或更高版本
- **内存**: 8GB RAM
- **显卡**: NVIDIA GPU (GTX 1660 或更高)
- **其他**: 1080p 摄像头

## 🚀 快速安装

### 方法1: 从 GitHub 安装（推荐）

```bash
# 1. 克隆仓库
git clone https://github.com/azrael-hao/yolo.git
cd yolo

# 2. 创建虚拟环境（推荐）
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate

# 3. 安装依赖
pip install -r requirements.txt

# 4. 测试安装
python tools/quick_test.py
```

### 方法2: 使用 pip 安装（如已发布）

```bash
pip install yolo-gesture-recognition
```

## 📦 依赖包说明

### 核心依赖

```
ultralytics>=8.0.0          # YOLO11 核心库
opencv-python>=4.8.0        # 计算机视觉
face-recognition>=1.3.0     # 人脸识别
numpy>=1.24.0               # 数值计算
```

### 可选依赖

```
tensorflow>=2.12.0          # 机器学习模型训练
scikit-learn>=1.3.0         # 数据处理
```

## 🔧 平台特定说明

### Windows

#### 安装 dlib (face_recognition 依赖)

```bash
# 方法1: 使用预编译版本（推荐）
pip install dlib-binary

# 方法2: 使用 conda
conda install -c conda-forge dlib

# 方法3: 从源码编译（需要 Visual Studio）
pip install dlib
```

#### 常见问题

**问题**: `Microsoft Visual C++ 14.0 is required`

**解决方案**:
1. 下载并安装 [Visual Studio Build Tools](https://visualstudio.microsoft.com/downloads/)
2. 选择 "Desktop development with C++"
3. 或使用 `pip install dlib-binary`

### Linux

#### Ubuntu/Debian

```bash
# 安装系统依赖
sudo apt-get update
sudo apt-get install -y \
    python3-dev \
    python3-pip \
    cmake \
    libopencv-dev \
    libboost-all-dev

# 安装 Python 包
pip install -r requirements.txt
```

#### CentOS/RHEL

```bash
# 安装系统依赖
sudo yum install -y \
    python3-devel \
    cmake \
    opencv-devel \
    boost-devel

# 安装 Python 包
pip install -r requirements.txt
```

### macOS

```bash
# 安装 Homebrew（如未安装）
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# 安装系统依赖
brew install cmake
brew install boost

# 安装 Python 包
pip install -r requirements.txt
```

## 🎮 GPU 支持

### NVIDIA GPU (推荐)

#### 1. 检查 GPU

```bash
nvidia-smi
```

#### 2. 安装 CUDA (如未安装)

- 下载 [CUDA Toolkit](https://developer.nvidia.com/cuda-downloads)
- 推荐版本: CUDA 11.8 或 12.1

#### 3. 安装 CUDA 版本的 PyTorch

```bash
# CUDA 11.8
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu118

# CUDA 12.1
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu121
```

#### 4. 验证 GPU

```python
import torch
print(f"CUDA 可用: {torch.cuda.is_available()}")
print(f"GPU 名称: {torch.cuda.get_device_name(0)}")
```

### AMD GPU

AMD GPU 支持有限，建议使用 CPU 模式或 NVIDIA GPU。

### Apple Silicon (M1/M2)

```bash
# 使用 MPS 加速
pip install torch torchvision
```

PyTorch 会自动使用 MPS (Metal Performance Shaders) 加速。

## 🧪 验证安装

### 快速测试

```bash
python tools/quick_test.py
```

测试将检查：
- ✅ Python 版本
- ✅ 依赖包安装
- ✅ GPU 可用性
- ✅ 摄像头连接
- ✅ 模型加载

### 运行示例

```bash
# 基础示例
python examples/main.py

# 实时识别（需要摄像头）
python run.py
```

## 📁 项目结构

安装完成后，项目结构如下：

```
yolo/
├── src/                # 源代码
├── tools/              # 工具脚本
├── docs/               # 文档
├── examples/           # 示例
├── tests/              # 测试
├── configs/            # 配置
├── models/             # 模型文件
└── requirements.txt    # 依赖列表
```

## 🔄 更新

### 更新代码

```bash
git pull origin main
```

### 更新依赖

```bash
pip install -r requirements.txt --upgrade
```

## 🗑️ 卸载

### 删除虚拟环境

```bash
# Windows
rmdir /s venv

# Linux/Mac
rm -rf venv
```

### 删除项目

```bash
cd ..
rm -rf yolo
```

## ❓ 故障排除

### 问题1: 导入错误

**错误**: `ModuleNotFoundError: No module named 'xxx'`

**解决方案**:
```bash
pip install -r requirements.txt
```

### 问题2: 摄像头无法打开

**检查**:
1. 摄像头是否已连接
2. 摄像头权限是否已授予
3. 尝试不同的摄像头 ID (0, 1, 2...)

**解决方案**:
```bash
python tools/quick_test.py  # 查看摄像头状态
```

### 问题3: GPU 未被使用

**检查**:
```python
import torch
print(torch.cuda.is_available())
```

**解决方案**:
- 重新安装 CUDA 版本的 PyTorch
- 更新 GPU 驱动

### 问题4: 性能过低

**优化方案**:
1. 使用 GPU 加速
2. 降低输入分辨率
3. 使用高性能模式: `python run.py --fast`
4. 增加跳帧: 修改代码中的 `skip_frames` 参数

### 问题5: 人脸识别不准确

**优化方案**:
1. 确保光线充足
2. 人脸正对摄像头
3. 重新注册人员
4. 使用高质量摄像头

## 📚 下一步

安装完成后：

1. **阅读文档**: 查看 [docs/INDEX.md](docs/INDEX.md)
2. **快速开始**: 查看 [docs/REALTIME_QUICKSTART.md](docs/REALTIME_QUICKSTART.md)
3. **运行示例**: `python run.py`
4. **性能测试**: `python tools/benchmark_performance.py`

## 🆘 获取帮助

如遇到问题：

1. 查看 [文档](docs/)
2. 查看 [常见问题](docs/README_REALTIME.md#常见问题)
3. 创建 [Issue](https://github.com/azrael-hao/yolo/issues)
4. 查看 [贡献指南](CONTRIBUTING.md)

---

**安装完成！** 开始使用: `python run.py`
