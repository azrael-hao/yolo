# 自定义手势识别指南

本指南介绍如何在系统中添加和识别特定的自定义手势。

---

## 📋 目录

1. [方案选择](#方案选择)
2. [方案1: 基于规则的手势识别](#方案1-基于规则的手势识别)
3. [方案2: MediaPipe手部识别](#方案2-mediapipe手部识别)
4. [方案3: 深度学习分类器](#方案3-深度学习分类器)
5. [示例：添加自定义手势](#示例添加自定义手势)

---

## 🎯 方案选择

### 方案对比

| 方案 | 精度 | 速度 | 难度 | 适用场景 |
|------|------|------|------|---------|
| **规则优化** | ⭐⭐⭐ | ⭐⭐⭐⭐⭐ | 简单 | 基于手臂姿态（挥手、举手、指向） |
| **MediaPipe** | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ | 中等 | 精确手势（OK、比心、数字） |
| **深度学习** | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ | 较难 | 复杂动态手势 |

---

## 方案1: 基于规则的手势识别

**适用于**：基于手臂姿态的简单手势

### 可用的关键点（YOLO Pose 17个关键点）

```python
0: 鼻子 (nose)
1: 左眼 (left_eye)
2: 右眼 (right_eye)
3: 左耳 (left_ear)
4: 右耳 (right_ear)
5: 左肩 (left_shoulder)    ⭐ 常用
6: 右肩 (right_shoulder)   ⭐ 常用
7: 左肘 (left_elbow)       ⭐ 常用
8: 右肘 (right_elbow)      ⭐ 常用
9: 左手腕 (left_wrist)     ⭐ 核心
10: 右手腕 (right_wrist)   ⭐ 核心
11: 左髋 (left_hip)
12: 右髋 (right_hip)
13: 左膝 (left_knee)
14: 右膝 (right_knee)
15: 左脚踝 (left_ankle)
16: 右脚踝 (right_ankle)
```

### 添加自定义手势的步骤

#### 1. 在 `GestureClassifier.__init__` 中注册手势

```python
def __init__(self):
    """初始化手势分类器"""
    self.gesture_rules = {
        'wave': self._is_waving,
        'raise_hand': self._is_raising_hand,
        'point': self._is_pointing,
        'thumbs_up': self._is_thumbs_up,
        'stop': self._is_stop_gesture,
        # 添加您的自定义手势
        'cross_arms': self._is_crossing_arms,      # 双手交叉
        'hands_up': self._is_hands_up,             # 双手举起
        'salute': self._is_saluting,               # 敬礼
    }
```

#### 2. 实现检测函数

```python
def _is_crossing_arms(self, kpts):
    """检测双手交叉胸前"""
    left_wrist = kpts[9]
    right_wrist = kpts[10]
    left_shoulder = kpts[5]
    right_shoulder = kpts[6]
    
    # 检查置信度
    if left_wrist[2] < 0.3 or right_wrist[2] < 0.3:
        return False
    if left_shoulder[2] < 0.3 or right_shoulder[2] < 0.3:
        return False
    
    # 左手腕在右肩附近，右手腕在左肩附近
    left_to_right_shoulder = np.sqrt(
        (left_wrist[0] - right_shoulder[0])**2 + 
        (left_wrist[1] - right_shoulder[1])**2
    )
    right_to_left_shoulder = np.sqrt(
        (right_wrist[0] - left_shoulder[0])**2 + 
        (right_wrist[1] - left_shoulder[1])**2
    )
    
    # 两只手都在对侧肩膀附近（距离小于100像素）
    if left_to_right_shoulder < 100 and right_to_left_shoulder < 100:
        return True
    
    return False

def _is_hands_up(self, kpts):
    """检测双手举起（投降姿势）"""
    left_wrist = kpts[9]
    right_wrist = kpts[10]
    left_elbow = kpts[7]
    right_elbow = kpts[8]
    nose = kpts[0]
    
    # 检查置信度
    if left_wrist[2] < 0.3 or right_wrist[2] < 0.3:
        return False
    if left_elbow[2] < 0.3 or right_elbow[2] < 0.3:
        return False
    
    # 双手都高于肘部，且都高于鼻子
    left_up = left_wrist[1] < left_elbow[1] and left_wrist[1] < nose[1]
    right_up = right_wrist[1] < right_elbow[1] and right_wrist[1] < nose[1]
    
    return left_up and right_up

def _is_saluting(self, kpts):
    """检测敬礼姿势"""
    left_wrist = kpts[9]
    right_wrist = kpts[10]
    nose = kpts[0]
    left_eye = kpts[1]
    right_eye = kpts[2]
    
    # 右手敬礼（右手腕在右眼附近）
    if right_wrist[2] > 0.3 and right_eye[2] > 0.3:
        dist = np.sqrt(
            (right_wrist[0] - right_eye[0])**2 + 
            (right_wrist[1] - right_eye[1])**2
        )
        if dist < 80:
            return True
    
    # 左手敬礼（左手腕在左眼附近）
    if left_wrist[2] > 0.3 and left_eye[2] > 0.3:
        dist = np.sqrt(
            (left_wrist[0] - left_eye[0])**2 + 
            (left_wrist[1] - left_eye[1])**2
        )
        if dist < 80:
            return True
    
    return False
```

---

## 方案2: MediaPipe手部识别

**适用于**：需要识别手指细节的手势（OK、比心、数字等）

### MediaPipe手部模型特点

- 检测21个手部关键点（包括每个手指的关节）
- 可以识别精确的手指姿态
- 支持手势分类

### 安装依赖

```bash
pip install mediapipe
```

### 集成示例

创建 `src/gesture_recognition_mediapipe.py`：

```python
import cv2
import mediapipe as mp
from ultralytics import YOLO
import numpy as np

class MediaPipeGestureRecognizer:
    """结合YOLO和MediaPipe的手势识别器"""
    
    def __init__(self):
        # YOLO用于检测人体和手部位置
        self.pose_model = YOLO('yolo11n-pose.pt')
        
        # MediaPipe用于手部关键点检测
        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=2,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5
        )
        
    def detect_hand_gesture(self, hand_landmarks):
        """
        根据手部21个关键点识别手势
        
        关键点索引：
        0: 手腕
        1-4: 大拇指（从手腕到指尖）
        5-8: 食指
        9-12: 中指
        13-16: 无名指
        17-20: 小指
        """
        # 获取指尖和指根的位置
        thumb_tip = hand_landmarks.landmark[4]
        index_tip = hand_landmarks.landmark[8]
        middle_tip = hand_landmarks.landmark[12]
        ring_tip = hand_landmarks.landmark[16]
        pinky_tip = hand_landmarks.landmark[20]
        
        thumb_ip = hand_landmarks.landmark[3]
        index_pip = hand_landmarks.landmark[6]
        middle_pip = hand_landmarks.landmark[10]
        ring_pip = hand_landmarks.landmark[14]
        pinky_pip = hand_landmarks.landmark[18]
        
        # 判断手指是否伸直
        thumb_up = thumb_tip.y < thumb_ip.y
        index_up = index_tip.y < index_pip.y
        middle_up = middle_tip.y < middle_pip.y
        ring_up = ring_tip.y < ring_pip.y
        pinky_up = pinky_tip.y < pinky_pip.y
        
        # 识别手势
        # 竖大拇指：只有大拇指伸直
        if thumb_up and not index_up and not middle_up and not ring_up and not pinky_up:
            return "thumbs_up"
        
        # 胜利手势（V）：食指和中指伸直
        if not thumb_up and index_up and middle_up and not ring_up and not pinky_up:
            return "victory"
        
        # OK手势：大拇指和食指形成圆圈
        thumb_index_dist = np.sqrt(
            (thumb_tip.x - index_tip.x)**2 + 
            (thumb_tip.y - index_tip.y)**2
        )
        if thumb_index_dist < 0.05 and middle_up and ring_up and pinky_up:
            return "ok"
        
        # 数字1：只有食指伸直
        if not thumb_up and index_up and not middle_up and not ring_up and not pinky_up:
            return "one"
        
        # 数字2：食指和中指伸直
        if not thumb_up and index_up and middle_up and not ring_up and not pinky_up:
            return "two"
        
        # 数字3：大拇指、食指、中指伸直
        if thumb_up and index_up and middle_up and not ring_up and not pinky_up:
            return "three"
        
        # 数字4：食指、中指、无名指、小指伸直
        if not thumb_up and index_up and middle_up and ring_up and pinky_up:
            return "four"
        
        # 数字5：所有手指伸直
        if thumb_up and index_up and middle_up and ring_up and pinky_up:
            return "five"
        
        # 拳头：所有手指弯曲
        if not thumb_up and not index_up and not middle_up and not ring_up and not pinky_up:
            return "fist"
        
        return "unknown"
    
    def process_frame(self, frame):
        """处理视频帧"""
        # 转换颜色空间
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        # 检测手部
        results = self.hands.process(rgb_frame)
        
        if results.multi_hand_landmarks:
            for hand_landmarks in results.multi_hand_landmarks:
                # 识别手势
                gesture = self.detect_hand_gesture(hand_landmarks)
                
                # 绘制手部关键点
                mp.solutions.drawing_utils.draw_landmarks(
                    frame, 
                    hand_landmarks, 
                    self.mp_hands.HAND_CONNECTIONS
                )
                
                # 显示手势
                h, w, _ = frame.shape
                wrist = hand_landmarks.landmark[0]
                x, y = int(wrist.x * w), int(wrist.y * h)
                cv2.putText(frame, gesture, (x, y-10), 
                           cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        
        return frame
```

---

## 方案3: 深度学习分类器

**适用于**：复杂的动态手势识别

### 训练自定义手势分类器

1. **收集数据**：录制不同手势的视频
2. **提取特征**：使用YOLO Pose提取关键点序列
3. **训练模型**：使用LSTM或Transformer分类

### 简单示例（使用scikit-learn）

```python
from sklearn.ensemble import RandomForestClassifier
import pickle

class GestureMLClassifier:
    """基于机器学习的手势分类器"""
    
    def __init__(self):
        self.model = RandomForestClassifier(n_estimators=100)
        self.gesture_buffer = []
        self.buffer_size = 10  # 使用10帧的数据
        
    def extract_features(self, keypoints):
        """从关键点提取特征"""
        features = []
        
        # 提取手腕、肘部、肩膀的位置和角度
        left_wrist = keypoints[9]
        right_wrist = keypoints[10]
        left_elbow = keypoints[7]
        right_elbow = keypoints[8]
        left_shoulder = keypoints[5]
        right_shoulder = keypoints[6]
        
        # 位置特征
        features.extend([left_wrist[0], left_wrist[1], left_wrist[2]])
        features.extend([right_wrist[0], right_wrist[1], right_wrist[2]])
        
        # 距离特征
        left_arm_length = np.linalg.norm(left_wrist[:2] - left_elbow[:2])
        right_arm_length = np.linalg.norm(right_wrist[:2] - right_elbow[:2])
        features.extend([left_arm_length, right_arm_length])
        
        # 角度特征
        # ... 添加更多特征
        
        return np.array(features)
    
    def train(self, X_train, y_train):
        """训练模型"""
        self.model.fit(X_train, y_train)
        
    def predict(self, keypoints):
        """预测手势"""
        features = self.extract_features(keypoints)
        self.gesture_buffer.append(features)
        
        if len(self.gesture_buffer) < self.buffer_size:
            return "unknown"
        
        # 保持缓冲区大小
        if len(self.gesture_buffer) > self.buffer_size:
            self.gesture_buffer.pop(0)
        
        # 使用时序特征
        temporal_features = np.array(self.gesture_buffer).flatten()
        prediction = self.model.predict([temporal_features])[0]
        
        return prediction
    
    def save_model(self, path):
        """保存模型"""
        with open(path, 'wb') as f:
            pickle.dump(self.model, f)
    
    def load_model(self, path):
        """加载模型"""
        with open(path, 'rb') as f:
            self.model = pickle.load(f)
```

---

## 示例：添加自定义手势

### 示例1：检测"比心"手势

```python
def _is_heart_gesture(self, kpts):
    """检测比心手势（双手在头顶形成心形）"""
    left_wrist = kpts[9]
    right_wrist = kpts[10]
    nose = kpts[0]
    
    # 检查置信度
    if left_wrist[2] < 0.3 or right_wrist[2] < 0.3 or nose[2] < 0.3:
        return False
    
    # 双手都在头顶以上
    if left_wrist[1] > nose[1] or right_wrist[1] > nose[1]:
        return False
    
    # 双手距离适中（形成心形的宽度）
    hands_dist = abs(left_wrist[0] - right_wrist[0])
    if 50 < hands_dist < 150:
        # 双手高度接近（在同一水平线）
        if abs(left_wrist[1] - right_wrist[1]) < 50:
            return True
    
    return False
```

### 示例2：检测"鼓掌"动作

```python
def _is_clapping(self, kpts):
    """检测鼓掌动作（双手在胸前靠近）"""
    left_wrist = kpts[9]
    right_wrist = kpts[10]
    left_shoulder = kpts[5]
    right_shoulder = kpts[6]
    
    # 检查置信度
    if left_wrist[2] < 0.3 or right_wrist[2] < 0.3:
        return False
    
    # 计算双手距离
    hands_dist = np.sqrt(
        (left_wrist[0] - right_wrist[0])**2 + 
        (left_wrist[1] - right_wrist[1])**2
    )
    
    # 双手距离很近（小于50像素）
    if hands_dist < 50:
        # 双手在胸部高度
        shoulder_y = (left_shoulder[1] + right_shoulder[1]) / 2
        hands_y = (left_wrist[1] + right_wrist[1]) / 2
        
        if abs(hands_y - shoulder_y) < 100:
            return True
    
    return False
```

---

## 🎯 推荐方案

### 根据您的需求选择：

1. **简单手臂姿态手势**（挥手、举手、指向）
   - ✅ 使用方案1（规则优化）
   - 修改 `src/gesture_recognition_no_face.py`

2. **精确手指手势**（OK、数字、比心）
   - ✅ 使用方案2（MediaPipe）
   - 创建新的识别器

3. **复杂动态手势**（手语、特定动作序列）
   - ✅ 使用方案3（深度学习）
   - 需要收集训练数据

---

## 📞 需要帮助？

请告诉我：
1. 您想识别哪些具体的手势？
2. 这些手势的特征是什么？
3. 是静态手势还是动态手势？

我可以帮您实现具体的识别逻辑！
