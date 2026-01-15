# 实时视频流手势识别 - 快速开始

## 一分钟快速上手

### 1. 安装依赖

```bash
pip install -r requirements_gesture.txt
```

### 2. 注册人员

```bash
python realtime_quick_start.py --register
```

按照提示对着摄像头拍照注册。

### 3. 开始识别

```bash
# 摄像头实时识别
python realtime_quick_start.py

# 指定目标人员
python realtime_quick_start.py --person 张三
```

就这么简单！🎉

---

## 详细使用指南

### 摄像头实时识别

```bash
# 基础用法（默认摄像头）
python realtime_quick_start.py

# 指定摄像头ID
python realtime_quick_start.py --camera 1

# 指定目标人员
python realtime_quick_start.py --person 张三

# 高性能模式（35-40 FPS）
python realtime_quick_start.py --fast

# 高精度模式（15-20 FPS）
python realtime_quick_start.py --accurate
```

### RTSP网络摄像头

```bash
# 连接RTSP流
python realtime_quick_start.py --rtsp rtsp://192.168.1.100:554/stream

# 带用户名密码
python realtime_quick_start.py --rtsp rtsp://admin:password@192.168.1.100:554/stream

# 指定目标人员
python realtime_quick_start.py --rtsp rtsp://192.168.1.100:554/stream --person 张三
```

### 视频文件处理

```bash
# 处理视频文件
python realtime_quick_start.py --video input.mp4

# 保存处理结果
python realtime_quick_start.py --video input.mp4 --output output.mp4

# 不显示窗口（后台处理）
python realtime_quick_start.py --video input.mp4 --output output.mp4 --no-window
```

### 性能模式对比

| 模式 | 命令参数 | FPS | 延迟 | 适用场景 |
|------|---------|-----|------|---------|
| 高精度 | `--accurate` | 15-20 | 50-65ms | 需要精确识别 |
| 平衡 | 默认或`--balanced` | 25-30 | 35-45ms | 日常使用（推荐）|
| 高性能 | `--fast` | 35-40 | 25-35ms | 实时交互 |

### CPU模式（无GPU）

```bash
# 使用CPU处理
python realtime_quick_start.py --cpu --fast
```

**注意**: CPU模式下建议使用 `--fast` 以获得可接受的性能。

---

## 交互式命令

运行时可用的快捷键：

- **q** - 退出程序
- **p** - 暂停/继续（仅摄像头模式）
- **s** - 截图保存（仅摄像头模式）

---

## 常见场景示例

### 场景1: 会议室手势控制

```bash
# 识别特定演讲者的手势
python realtime_quick_start.py --person 演讲者 --balanced
```

### 场景2: 多人监控

```bash
# 识别所有已注册人员
python realtime_quick_start.py
```

### 场景3: 视频分析

```bash
# 批量处理视频文件
python realtime_quick_start.py --video meeting.mp4 --output analyzed.mp4 --no-window
```

### 场景4: 网络摄像头监控

```bash
# 连接监控摄像头
python realtime_quick_start.py --rtsp rtsp://192.168.1.100:554/stream --fast
```

---

## 性能测试

测试你的系统性能：

```bash
# 快速测试（10秒）
python benchmark_performance.py
# 选择选项 1

# 完整基准测试
python benchmark_performance.py
# 选择选项 2
```

---

## 故障排除

### 问题1: 摄像头无法打开

**解决方案**:
```bash
# 尝试不同的摄像头ID
python realtime_quick_start.py --camera 0
python realtime_quick_start.py --camera 1
```

### 问题2: FPS过低

**解决方案**:
```bash
# 使用高性能模式
python realtime_quick_start.py --fast

# 或使用CPU模式
python realtime_quick_start.py --cpu --fast
```

### 问题3: 无法识别人员

**检查**:
1. 确保已注册人员
2. 光线充足
3. 人脸正对摄像头

**重新注册**:
```bash
python realtime_quick_start.py --register
```

### 问题4: RTSP连接失败

**检查**:
1. 网络连接
2. RTSP URL格式
3. 用户名密码
4. 防火墙设置

**测试RTSP流**:
```bash
# 使用VLC播放器测试
vlc rtsp://192.168.1.100:554/stream
```

---

## 高级用法

### 使用自定义模型

```bash
# 使用更大的模型（更高精度）
python realtime_quick_start.py --model yolo11s-pose.pt

# 使用更小的模型（更快速度）
python realtime_quick_start.py --model yolo11n-pose.pt
```

### 使用自定义数据库

```bash
# 指定人脸数据库
python realtime_quick_start.py --db custom_db.pkl
```

### 批量处理多个视频

```bash
# 创建批处理脚本
for video in *.mp4; do
    python realtime_quick_start.py --video "$video" --output "processed_$video" --no-window
done
```

---

## Python API 使用

如果你想在自己的代码中使用：

```python
from realtime_gesture_stream import RealtimeGestureStream

# 创建识别器
recognizer = RealtimeGestureStream(
    skip_frames=1,           # 平衡模式
    face_check_interval=30,  # 人脸识别间隔
    enable_gpu=True          # 启用GPU
)

# 摄像头识别
recognizer.stream_camera(camera_id=0, target_person="张三")

# RTSP流识别
recognizer.stream_rtsp("rtsp://192.168.1.100:554/stream")

# 视频文件识别
recognizer.stream_video_file("input.mp4", output_path="output.mp4")
```

### 自定义处理回调

```python
from realtime_gesture_stream import RealtimeGestureStream

recognizer = RealtimeGestureStream(skip_frames=1)

# 处理单帧并获取结果
import cv2
cap = cv2.VideoCapture(0)

while True:
    ret, frame = cap.read()
    if not ret:
        break
    
    # 处理帧
    processed_frame, detections, fps = recognizer.process_frame(frame)
    
    # 自定义处理
    for det in detections:
        person = det['person']
        gesture = det['gesture']
        
        # 你的逻辑
        if gesture == 'wave':
            print(f"{person} 正在挥手!")
        elif gesture == 'stop':
            print(f"{person} 要求停止!")
    
    cv2.imshow('Custom', processed_frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
```

---

## 性能优化建议

### 1. 根据硬件选择模式

- **高端GPU (RTX 3060+)**: 使用 `--accurate` 或默认模式
- **中端GPU (GTX 1660+)**: 使用默认模式
- **低端GPU或CPU**: 使用 `--fast --cpu`

### 2. 降低分辨率

修改源码中的摄像头分辨率设置：

```python
# 在 realtime_gesture_stream.py 中
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)   # 改为 480
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)  # 改为 360
```

### 3. 调整跳帧参数

```bash
# 手动指定跳帧（需修改代码）
# skip_frames=0: 处理每帧
# skip_frames=1: 每2帧处理1次
# skip_frames=2: 每3帧处理1次
# skip_frames=3: 每4帧处理1次
```

---

## 系统要求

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

### 最佳配置
- Python 3.10+
- 16GB RAM
- NVIDIA GPU (RTX 3060+)
- 4K 摄像头

---

## 支持的手势

| 手势 | 英文 | 描述 |
|------|------|------|
| 挥手 | wave | 手腕高于肩膀，接近头部 |
| 举手 | raise_hand | 手腕高于鼻子 |
| 指向 | point | 手臂伸直 |
| 竖大拇指 | thumbs_up | 手腕与肘部接近 |
| 停止 | stop | 手在肩膀高度 |
| 中性 | neutral | 无特定手势 |

---

## 下一步

- 查看 [REALTIME_PERFORMANCE.md](REALTIME_PERFORMANCE.md) 了解详细性能优化
- 查看 [GESTURE_GUIDE.md](GESTURE_GUIDE.md) 了解自定义手势
- 运行 `python benchmark_performance.py` 测试系统性能

---

## 获取帮助

```bash
# 查看所有命令行选项
python realtime_quick_start.py --help
```

## 许可证

本项目基于 YOLO11 和相关开源库构建。
