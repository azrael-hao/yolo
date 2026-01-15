# 特定人员手势识别系统

基于 YOLO11 + 人脸识别的特定人员手势动作识别系统

## 快速开始

### 1️⃣ 安装依赖

```bash
pip install -r requirements_gesture.txt
```

### 2️⃣ 测试系统

```bash
python quick_test.py
```

### 3️⃣ 运行演示

```bash
python gesture_demo.py
```

## 核心功能

✅ **人员识别** - 通过人脸识别特定人员  
✅ **手势检测** - 识别 6 种常见手势动作  
✅ **实时处理** - 支持摄像头实时识别  
✅ **视频处理** - 支持视频文件批量处理  
✅ **多人追踪** - 同时识别多个已注册人员  

## 支持的手势

| 手势 | 说明 |
|------|------|
| 🖐️ wave | 挥手 |
| ✋ raise_hand | 举手 |
| 👉 point | 指向 |
| 👍 thumbs_up | 竖大拇指 |
| 🛑 stop | 停止手势 |
| 😐 neutral | 中性姿态 |

## 使用示例

```python
from gesture_recognition import PersonGestureRecognizer

# 创建识别器
recognizer = PersonGestureRecognizer()

# 注册人员
recognizer.register_person("张三", "photo.jpg")
recognizer.save_person_db()

# 实时识别
recognizer.process_realtime(target_person="张三")
```

## 文件说明

- `gesture_recognition.py` - 核心识别系统
- `gesture_demo.py` - 交互式演示程序
- `quick_test.py` - 系统测试脚本
- `GESTURE_GUIDE.md` - 详细使用指南
- `requirements_gesture.txt` - 依赖包列表

## 技术架构

```
视频输入 → YOLO11姿态估计 → 人脸识别 → 手势分类 → 结果输出
```

## 系统要求

- Python 3.8+
- 摄像头（实时识别）
- 可选：NVIDIA GPU（加速处理）

## 详细文档

查看 [GESTURE_GUIDE.md](GESTURE_GUIDE.md) 了解：
- 自定义手势
- 性能优化
- 常见问题
- 高级功能

## 注意事项

⚠️ Windows 用户安装 `dlib` 可能遇到问题，建议使用：
```bash
pip install dlib-binary
```

⚠️ 首次运行会自动下载 YOLO11n-Pose 模型（约 6MB）

## 应用场景

- 🏢 会议室手势控制
- 🏠 智能家居交互
- 🎮 体感游戏
- 👨‍🏫 在线教育互动
- 🚗 车载手势识别
- 🏥 医疗无接触操作

## 许可证

本项目基于 YOLO11 和相关开源库构建
