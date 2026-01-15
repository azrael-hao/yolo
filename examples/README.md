# 示例代码

本目录包含各种使用示例。

## 基础示例

### main.py
YOLO 基础训练和推理示例。

```bash
python examples/main.py
```

## 更多示例

查看以下文件获取更多示例：

- [基础手势识别](../tools/gesture_demo.py) - 交互式演示
- [实时识别](../tools/realtime_quick_start.py) - 快速启动脚本
- [命令行工具](../tools/gesture_cli.py) - CLI 示例

## 自定义示例

### 简单的摄像头识别

```python
import sys
sys.path.append('..')

from src.realtime_gesture_stream import RealtimeGestureStream

# 创建识别器
recognizer = RealtimeGestureStream(skip_frames=1)

# 开始识别
recognizer.stream_camera(camera_id=0)
```

### 自定义处理

```python
import sys
import cv2
sys.path.append('..')

from src.realtime_gesture_stream import RealtimeGestureStream

recognizer = RealtimeGestureStream(skip_frames=1)
cap = cv2.VideoCapture(0)

while True:
    ret, frame = cap.read()
    if not ret:
        break
    
    # 处理帧
    processed_frame, detections, fps = recognizer.process_frame(frame)
    
    # 自定义逻辑
    for det in detections:
        print(f"{det['person']}: {det['gesture']}")
    
    cv2.imshow('Custom', processed_frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
```
