# 特定人员手势识别系统 - 快速入门指南

## 系统架构

```
输入视频/摄像头
    ↓
YOLO11 姿态估计 (检测人体关键点)
    ↓
人脸识别 (识别特定人员)
    ↓
手势分类器 (分析手部关键点)
    ↓
输出: 人员姓名 + 手势动作
```

## 安装步骤

### 1. 安装依赖包

```bash
pip install -r requirements_gesture.txt
```

**注意**: 
- Windows 用户安装 `dlib` 可能需要先安装 Visual Studio Build Tools
- 或使用预编译版本: `pip install dlib-binary`

### 2. 下载 YOLO 模型

系统会自动下载 `yolo11n-pose.pt` 模型，或手动下载：

```python
from ultralytics import YOLO
model = YOLO('yolo11n-pose.pt')  # 首次运行会自动下载
```

## 使用方法

### 方式一：使用演示程序（推荐）

```bash
python gesture_demo.py
```

按照菜单提示操作：
1. 注册人员
2. 实时识别
3. 视频识别

### 方式二：编程调用

```python
from gesture_recognition import PersonGestureRecognizer

# 1. 创建识别器
recognizer = PersonGestureRecognizer()

# 2. 注册人员
recognizer.register_person("张三", "photos/zhangsan.jpg")
recognizer.register_person("李四", "photos/lisi.jpg")
recognizer.save_person_db()

# 3. 实时识别（摄像头）
recognizer.process_realtime(camera_id=0, target_person="张三")

# 4. 视频文件识别
recognizer.process_video(
    video_path="input.mp4",
    output_path="output.mp4",
    target_person="张三"  # None 表示识别所有已注册人员
)
```

## 支持的手势

| 手势名称 | 英文标识 | 描述 |
|---------|---------|------|
| 挥手 | wave | 手腕高于肩膀，接近头部高度 |
| 举手 | raise_hand | 手腕高于肘部且高于鼻子 |
| 指向 | point | 手臂伸直，手腕远离肩膀 |
| 竖大拇指 | thumbs_up | 手腕与肘部接近同一高度 |
| 停止 | stop | 手腕在肩膀高度，手臂向前伸 |
| 中性 | neutral | 无特定手势 |

## 自定义手势

### 添加新手势的步骤

1. 打开 `gesture_recognition.py`
2. 在 `GestureClassifier` 类中添加检测函数：

```python
def _is_my_gesture(self, kpts):
    """检测自定义手势"""
    # 提取关键点
    left_wrist = kpts[9]   # 左手腕
    right_wrist = kpts[10]  # 右手腕
    left_elbow = kpts[7]    # 左肘
    right_elbow = kpts[8]   # 右肘
    
    # 定义手势规则
    # 示例：检测双手举过头顶
    nose = kpts[0]
    if (left_wrist[2] > 0.5 and right_wrist[2] > 0.5 and
        left_wrist[1] < nose[1] and right_wrist[1] < nose[1]):
        return True
    
    return False
```

3. 在 `__init__` 方法中注册手势：

```python
def __init__(self):
    self.gesture_rules = {
        'wave': self._is_waving,
        'raise_hand': self._is_raising_hand,
        'my_gesture': self._is_my_gesture,  # 添加这行
        # ... 其他手势
    }
```

## COCO 姿态关键点索引

```
0: 鼻子 (nose)
1: 左眼 (left_eye)
2: 右眼 (right_eye)
3: 左耳 (left_ear)
4: 右耳 (right_ear)
5: 左肩 (left_shoulder)
6: 右肩 (right_shoulder)
7: 左肘 (left_elbow)
8: 右肘 (right_elbow)
9: 左手腕 (left_wrist)
10: 右手腕 (right_wrist)
11: 左髋 (left_hip)
12: 右髋 (right_hip)
13: 左膝 (left_knee)
14: 右膝 (right_knee)
15: 左脚踝 (left_ankle)
16: 右脚踝 (right_ankle)
```

每个关键点包含：`[x坐标, y坐标, 置信度]`

## 性能优化建议

### 1. 降低分辨率
```python
# 在 process_frame 中调整图像大小
frame_resized = cv2.resize(frame, (640, 480))
```

### 2. 跳帧处理
```python
# 每隔 N 帧处理一次
if frame_count % 3 == 0:
    processed_frame, detections = recognizer.process_frame(frame)
```

### 3. 使用更快的模型
```python
# 使用 nano 模型（更快但精度略低）
recognizer = PersonGestureRecognizer(gesture_model_path='yolo11n-pose.pt')

# 或使用 small 模型（平衡）
recognizer = PersonGestureRecognizer(gesture_model_path='yolo11s-pose.pt')
```

### 4. GPU 加速
YOLO 会自动使用 GPU（如果可用）。确保安装了 CUDA 版本的 PyTorch：

```bash
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu118
```

## 常见问题

### Q1: 无法识别人脸
**解决方案**:
- 确保光线充足
- 人脸正对摄像头
- 降低识别阈值：修改 `recognize_person` 中的 `tolerance=0.6` 为 `0.7`

### Q2: 手势识别不准确
**解决方案**:
- 调整手势规则中的阈值
- 增加时序平滑窗口：修改 `deque(maxlen=10)` 为更大值
- 确保手部在摄像头视野内且无遮挡

### Q3: 处理速度慢
**解决方案**:
- 使用 GPU 加速
- 降低输入分辨率
- 使用跳帧处理
- 使用更小的 YOLO 模型

### Q4: dlib 安装失败（Windows）
**解决方案**:
```bash
# 方法1: 使用预编译版本
pip install dlib-binary

# 方法2: 使用 conda
conda install -c conda-forge dlib

# 方法3: 下载预编译 wheel 文件
# 访问 https://github.com/z-mahmud22/Dlib_Windows_Python3.x
```

## 高级功能

### 1. 手势事件回调

```python
class GestureEventHandler:
    def on_gesture_detected(self, person, gesture, timestamp):
        print(f"{timestamp}: {person} 做出了 {gesture} 手势")
        
        # 自定义处理逻辑
        if gesture == "wave":
            print(f"向 {person} 打招呼!")
        elif gesture == "stop":
            print(f"{person} 要求停止")

# 使用回调
handler = GestureEventHandler()
# 在 process_frame 中调用 handler.on_gesture_detected()
```

### 2. 手势统计

```python
from collections import Counter
import time

gesture_stats = Counter()
start_time = time.time()

# 在检测循环中
for detection in detections:
    gesture_stats[detection['gesture']] += 1

# 定期输出统计
if time.time() - start_time > 60:  # 每分钟
    print("手势统计:", dict(gesture_stats))
    gesture_stats.clear()
    start_time = time.time()
```

### 3. 多人同时识别

```python
# 不指定 target_person，系统会识别所有已注册人员
recognizer.process_realtime(camera_id=0, target_person=None)

# 每帧会返回所有检测到的人员和手势
frame, detections = recognizer.process_frame(frame)
for det in detections:
    print(f"{det['person']}: {det['gesture']}")
```

## 项目结构

```
yolo/
├── gesture_recognition.py    # 核心识别系统
├── gesture_demo.py           # 演示程序
├── requirements_gesture.txt  # 依赖包列表
├── GESTURE_GUIDE.md         # 本文档
├── person_db.pkl            # 人脸数据库（运行后生成）
└── person_*.jpg             # 注册照片（运行后生成）
```

## 技术原理

1. **姿态估计**: 使用 YOLO11-Pose 检测 17 个人体关键点
2. **人脸识别**: 使用 face_recognition 库（基于 dlib）进行人脸编码和匹配
3. **手势分类**: 基于关键点位置关系的规则引擎
4. **时序平滑**: 使用滑动窗口对连续帧的手势结果进行投票

## 扩展方向

1. **深度学习手势分类**: 使用 LSTM/Transformer 替代规则引擎
2. **手部关键点检测**: 集成 MediaPipe Hands 获取精细手指关键点
3. **3D 手势识别**: 使用深度摄像头获取 3D 信息
4. **手势序列识别**: 识别连续的手势组合（如手语）

## 参考资源

- [Ultralytics YOLO 文档](https://docs.ultralytics.com/)
- [face_recognition 文档](https://face-recognition.readthedocs.io/)
- [COCO 数据集关键点格式](https://cocodataset.org/#keypoints-2020)
