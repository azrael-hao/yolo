# YOLO 手势识别系统

基于 YOLO11 + 人脸识别的特定人员手势动作识别系统

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/)
[![YOLO](https://img.shields.io/badge/YOLO-v11-green.svg)](https://github.com/ultralytics/ultralytics)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

## 🌟 特性

- ✅ **实时识别** - 25-40 FPS 高性能实时手势识别
- ✅ **特定人员识别** - 结合人脸识别技术，识别特定人员的手势
- ✅ **多种输入源** - 支持摄像头、RTSP流、视频文件
- ✅ **性能优化** - 跳帧、缓存、GPU加速等多种优化技术
- ✅ **灵活配置** - 3种性能模式可选（高精度/平衡/高性能）
- ✅ **易于使用** - 提供命令行工具和Python API

## 🎯 支持的手势

| 手势 | 描述 |
|------|------|
| 🖐️ wave | 挥手 |
| ✋ raise_hand | 举手 |
| 👉 point | 指向 |
| 👍 thumbs_up | 竖大拇指 |
| 🛑 stop | 停止手势 |
| 😐 neutral | 中性姿态 |

## 🚀 快速开始

### 1. 安装依赖

#### Linux/Mac 用户

```bash
pip install -r requirements.txt
```

#### Windows 用户（推荐）

```cmd
# 方法1: 使用自动安装脚本（最简单）
install_windows.bat

# 方法2: 手动安装
pip install -r requirements-windows.txt
```

**详细说明**: 查看 [INSTALL_WINDOWS.md](INSTALL_WINDOWS.md)

### 2. 注册人员

```bash
python tools/realtime_quick_start.py --register
```

### 3. 开始识别

```bash
# 摄像头实时识别
python tools/realtime_quick_start.py

# 指定目标人员
python tools/realtime_quick_start.py --person 张三

# 高性能模式
python tools/realtime_quick_start.py --fast
```

## 📖 详细文档

- **[INDEX.md](docs/INDEX.md)** - 完整索引和导航
- **[REALTIME_QUICKSTART.md](docs/REALTIME_QUICKSTART.md)** - 快速开始指南
- **[README_REALTIME.md](docs/README_REALTIME.md)** - 实时系统完整指南
- **[REALTIME_PERFORMANCE.md](docs/REALTIME_PERFORMANCE.md)** - 性能优化详解
- **[GESTURE_GUIDE.md](docs/GESTURE_GUIDE.md)** - 手势识别详细指南

## 💡 使用示例

### 摄像头实时识别

```bash
# 基础用法
python tools/realtime_quick_start.py

# 高性能模式（35-40 FPS）
python tools/realtime_quick_start.py --fast

# 高精度模式（15-20 FPS）
python tools/realtime_quick_start.py --accurate
```

### RTSP视频流

```bash
python tools/realtime_quick_start.py --rtsp rtsp://192.168.1.100:554/stream
```

### 视频文件处理

```bash
python tools/realtime_quick_start.py --video input.mp4 --output output.mp4
```

### Python API

```python
from src.realtime_gesture_stream import RealtimeGestureStream

# 创建识别器
recognizer = RealtimeGestureStream(skip_frames=1)

# 摄像头识别
recognizer.stream_camera(camera_id=0, target_person="张三")

# 处理单帧
processed_frame, detections, fps = recognizer.process_frame(frame)
```

## 📊 性能对比

| 模式 | FPS | 延迟 | 适用场景 |
|------|-----|------|---------|
| 高精度 | 15-20 | 50-65ms | 精确识别 |
| 平衡（推荐）| 25-30 | 35-45ms | 日常使用 |
| 高性能 | 35-40 | 25-35ms | 实时交互 |

## 🎨 项目结构

```
yolo/
├── src/                          # 源代码
│   ├── __init__.py
│   ├── realtime_gesture_stream.py    # 实时视频流处理引擎
│   ├── gesture_recognition.py        # 基础识别系统
│   ├── utils_realtime.py             # 工具函数集
│   └── advanced_gesture_ml.py        # 机器学习模块
├── tools/                        # 工具脚本
│   ├── realtime_quick_start.py       # 快速启动脚本
│   ├── benchmark_performance.py      # 性能测试工具
│   ├── gesture_demo.py               # 交互式演示
│   ├── gesture_cli.py                # 命令行工具
│   └── quick_test.py                 # 系统测试
├── docs/                         # 文档
│   ├── INDEX.md
│   ├── README_REALTIME.md
│   ├── REALTIME_QUICKSTART.md
│   ├── REALTIME_PERFORMANCE.md
│   ├── GESTURE_GUIDE.md
│   └── README_GESTURE.md
├── configs/                      # 配置文件
│   └── config_example.py
├── examples/                     # 示例代码
│   └── main.py
├── tests/                        # 测试代码
├── models/                       # 模型文件
├── requirements.txt              # 依赖包
├── .gitignore
└── README.md
```

## 🔧 系统要求

### 最低要求
- Python 3.8+
- 2GB RAM
- 集成显卡
- 摄像头

### 推荐配置
- Python 3.9+
- 8GB RAM
- NVIDIA GPU (GTX 1660+)
- 1080p 摄像头

## 🎯 应用场景

- 🏢 会议室手势控制
- 🏠 智能家居交互
- 🎮 体感游戏
- 👨‍🏫 在线教育互动
- 🚗 车载手势识别
- 🏥 医疗无接触操作

## 🛠️ 工具命令

```bash
# 系统测试
python tools/quick_test.py

# 性能测试
python tools/benchmark_performance.py

# 人员管理
python tools/gesture_cli.py list
python tools/gesture_cli.py register 张三 photo.jpg

# 视频处理
python tools/gesture_cli.py video input.mp4 --output output.mp4
```

## 📝 版本信息

### v2.0 - 实时优化版（当前）
- ✨ 实时视频流处理引擎
- ⚡ 多种性能优化技术
- 🎯 RTSP流支持
- 📊 完整的性能监控
- 🗂️ 优化的项目结构

### v1.0 - 基础版
- 🎉 基础手势识别功能
- 👤 人脸识别集成
- 📹 摄像头和视频文件支持

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

## 📄 许可证

本项目基于 MIT 许可证。详见 [LICENSE](LICENSE) 文件。

## 🙏 致谢

- [Ultralytics YOLO](https://github.com/ultralytics/ultralytics) - YOLO11 模型
- [face_recognition](https://github.com/ageitgey/face_recognition) - 人脸识别库
- [OpenCV](https://opencv.org/) - 计算机视觉库

## 📞 联系方式

如有问题或建议，请通过以下方式联系：

- GitHub Issues: [https://github.com/azrael-hao/yolo/issues](https://github.com/azrael-hao/yolo/issues)

---

**开始使用**: 查看 [docs/INDEX.md](docs/INDEX.md) 获取完整导航 | [docs/REALTIME_QUICKSTART.md](docs/REALTIME_QUICKSTART.md) 快速上手
