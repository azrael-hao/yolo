"""
高级手势识别 - 使用机器学习模型
基于关键点序列的 LSTM 手势分类器
"""
import numpy as np
from collections import deque
import pickle
import os


class LSTMGestureClassifier:
    """
    基于 LSTM 的手势分类器
    可以识别更复杂的动态手势
    """
    
    def __init__(self, model_path='gesture_lstm_model.pkl', sequence_length=30):
        """
        初始化 LSTM 手势分类器
        
        Args:
            model_path: 模型保存路径
            sequence_length: 时序序列长度（帧数）
        """
        self.sequence_length = sequence_length
        self.model_path = model_path
        self.model = None
        self.scaler = None
        
        # 手势类别
        self.gesture_classes = [
            'wave',           # 挥手
            'raise_hand',     # 举手
            'point_left',     # 向左指
            'point_right',    # 向右指
            'thumbs_up',      # 竖大拇指
            'thumbs_down',    # 竖大拇指向下
            'stop',           # 停止
            'come_here',      # 招手过来
            'clap',           # 鼓掌
            'cross_arms',     # 双臂交叉
            'neutral'         # 中性
        ]
        
        # 关键点序列缓存
        self.keypoint_buffer = deque(maxlen=sequence_length)
        
        # 加载模型（如果存在）
        if os.path.exists(model_path):
            self.load_model(model_path)
    
    def extract_features(self, keypoints):
        """
        从关键点提取特征
        
        Args:
            keypoints: [17, 3] 关键点数组
            
        Returns:
            特征向量
        """
        features = []
        
        # 提取手部相关关键点
        left_shoulder = keypoints[5]
        right_shoulder = keypoints[6]
        left_elbow = keypoints[7]
        right_elbow = keypoints[8]
        left_wrist = keypoints[9]
        right_wrist = keypoints[10]
        nose = keypoints[0]
        
        # 1. 手腕位置（相对于肩膀）
        if left_shoulder[2] > 0.3 and left_wrist[2] > 0.3:
            features.extend([
                left_wrist[0] - left_shoulder[0],
                left_wrist[1] - left_shoulder[1]
            ])
        else:
            features.extend([0, 0])
        
        if right_shoulder[2] > 0.3 and right_wrist[2] > 0.3:
            features.extend([
                right_wrist[0] - right_shoulder[0],
                right_wrist[1] - right_shoulder[1]
            ])
        else:
            features.extend([0, 0])
        
        # 2. 肘关节角度
        if (left_shoulder[2] > 0.3 and left_elbow[2] > 0.3 and left_wrist[2] > 0.3):
            left_elbow_angle = self._calculate_angle(
                left_shoulder[:2], left_elbow[:2], left_wrist[:2]
            )
            features.append(left_elbow_angle)
        else:
            features.append(0)
        
        if (right_shoulder[2] > 0.3 and right_elbow[2] > 0.3 and right_wrist[2] > 0.3):
            right_elbow_angle = self._calculate_angle(
                right_shoulder[:2], right_elbow[:2], right_wrist[:2]
            )
            features.append(right_elbow_angle)
        else:
            features.append(0)
        
        # 3. 手腕高度（相对于鼻子）
        if nose[2] > 0.3:
            if left_wrist[2] > 0.3:
                features.append(left_wrist[1] - nose[1])
            else:
                features.append(0)
            
            if right_wrist[2] > 0.3:
                features.append(right_wrist[1] - nose[1])
            else:
                features.append(0)
        else:
            features.extend([0, 0])
        
        # 4. 双手距离
        if left_wrist[2] > 0.3 and right_wrist[2] > 0.3:
            hand_distance = np.sqrt(
                (left_wrist[0] - right_wrist[0])**2 + 
                (left_wrist[1] - right_wrist[1])**2
            )
            features.append(hand_distance)
        else:
            features.append(0)
        
        # 5. 手臂伸展程度
        if left_shoulder[2] > 0.3 and left_wrist[2] > 0.3:
            left_arm_length = np.sqrt(
                (left_wrist[0] - left_shoulder[0])**2 + 
                (left_wrist[1] - left_shoulder[1])**2
            )
            features.append(left_arm_length)
        else:
            features.append(0)
        
        if right_shoulder[2] > 0.3 and right_wrist[2] > 0.3:
            right_arm_length = np.sqrt(
                (right_wrist[0] - right_shoulder[0])**2 + 
                (right_wrist[1] - right_shoulder[1])**2
            )
            features.append(right_arm_length)
        else:
            features.append(0)
        
        return np.array(features)
    
    def _calculate_angle(self, p1, p2, p3):
        """计算三点之间的角度"""
        v1 = np.array(p1) - np.array(p2)
        v2 = np.array(p3) - np.array(p2)
        
        cos_angle = np.dot(v1, v2) / (np.linalg.norm(v1) * np.linalg.norm(v2) + 1e-6)
        angle = np.arccos(np.clip(cos_angle, -1.0, 1.0))
        
        return np.degrees(angle)
    
    def add_frame(self, keypoints):
        """
        添加新帧的关键点
        
        Args:
            keypoints: [17, 3] 关键点数组
        """
        features = self.extract_features(keypoints)
        self.keypoint_buffer.append(features)
    
    def predict(self):
        """
        预测当前手势
        
        Returns:
            (手势名称, 置信度)
        """
        if len(self.keypoint_buffer) < self.sequence_length:
            return 'neutral', 0.0
        
        # 如果没有训练好的模型，使用规则引擎
        if self.model is None:
            return self._rule_based_predict()
        
        # 使用 LSTM 模型预测
        sequence = np.array(list(self.keypoint_buffer))
        
        # 归一化
        if self.scaler is not None:
            sequence = self.scaler.transform(sequence.reshape(-1, sequence.shape[-1]))
            sequence = sequence.reshape(self.sequence_length, -1)
        
        # 预测
        sequence = sequence.reshape(1, self.sequence_length, -1)
        prediction = self.model.predict(sequence, verbose=0)
        
        # 获取最高置信度的类别
        class_idx = np.argmax(prediction[0])
        confidence = prediction[0][class_idx]
        
        return self.gesture_classes[class_idx], float(confidence)
    
    def _rule_based_predict(self):
        """基于规则的预测（当没有训练模型时使用）"""
        if len(self.keypoint_buffer) < 5:
            return 'neutral', 0.0
        
        # 获取最近几帧的特征
        recent_features = list(self.keypoint_buffer)[-5:]
        recent_features = np.array(recent_features)
        
        # 计算特征变化
        feature_diff = np.diff(recent_features, axis=0)
        
        # 手腕水平移动（挥手）
        left_wrist_x_movement = np.abs(feature_diff[:, 0]).mean()
        right_wrist_x_movement = np.abs(feature_diff[:, 1]).mean()
        
        if left_wrist_x_movement > 20 or right_wrist_x_movement > 20:
            return 'wave', 0.7
        
        # 手腕高度（举手）
        left_wrist_height = recent_features[-1, 6]
        right_wrist_height = recent_features[-1, 7]
        
        if left_wrist_height < -100 or right_wrist_height < -100:
            return 'raise_hand', 0.8
        
        # 双手距离变化（鼓掌）
        hand_distance_change = np.abs(feature_diff[:, 8]).mean()
        if hand_distance_change > 30:
            return 'clap', 0.7
        
        return 'neutral', 0.5
    
    def train_model(self, X_train, y_train, X_val=None, y_val=None, epochs=50):
        """
        训练 LSTM 模型
        
        Args:
            X_train: 训练数据 [样本数, 序列长度, 特征维度]
            y_train: 训练标签 [样本数]
            X_val: 验证数据
            y_val: 验证标签
            epochs: 训练轮数
        """
        try:
            from tensorflow import keras
            from sklearn.preprocessing import StandardScaler
            from sklearn.preprocessing import LabelEncoder
        except ImportError:
            print("错误: 需要安装 tensorflow 和 scikit-learn")
            print("运行: pip install tensorflow scikit-learn")
            return False
        
        # 标签编码
        label_encoder = LabelEncoder()
        y_train_encoded = label_encoder.fit_transform(y_train)
        
        # 数据归一化
        self.scaler = StandardScaler()
        X_train_reshaped = X_train.reshape(-1, X_train.shape[-1])
        self.scaler.fit(X_train_reshaped)
        X_train_scaled = self.scaler.transform(X_train_reshaped)
        X_train_scaled = X_train_scaled.reshape(X_train.shape)
        
        if X_val is not None and y_val is not None:
            y_val_encoded = label_encoder.transform(y_val)
            X_val_reshaped = X_val.reshape(-1, X_val.shape[-1])
            X_val_scaled = self.scaler.transform(X_val_reshaped)
            X_val_scaled = X_val_scaled.reshape(X_val.shape)
            validation_data = (X_val_scaled, y_val_encoded)
        else:
            validation_data = None
        
        # 构建 LSTM 模型
        self.model = keras.Sequential([
            keras.layers.LSTM(64, return_sequences=True, 
                            input_shape=(self.sequence_length, X_train.shape[-1])),
            keras.layers.Dropout(0.3),
            keras.layers.LSTM(32),
            keras.layers.Dropout(0.3),
            keras.layers.Dense(len(self.gesture_classes), activation='softmax')
        ])
        
        self.model.compile(
            optimizer='adam',
            loss='sparse_categorical_crossentropy',
            metrics=['accuracy']
        )
        
        # 训练模型
        history = self.model.fit(
            X_train_scaled, y_train_encoded,
            validation_data=validation_data,
            epochs=epochs,
            batch_size=32,
            verbose=1
        )
        
        print(f"训练完成! 最终准确率: {history.history['accuracy'][-1]:.4f}")
        
        return True
    
    def save_model(self, path=None):
        """保存模型"""
        if path is None:
            path = self.model_path
        
        model_data = {
            'model': self.model,
            'scaler': self.scaler,
            'gesture_classes': self.gesture_classes,
            'sequence_length': self.sequence_length
        }
        
        with open(path, 'wb') as f:
            pickle.dump(model_data, f)
        
        print(f"模型已保存到: {path}")
    
    def load_model(self, path):
        """加载模型"""
        try:
            with open(path, 'rb') as f:
                model_data = pickle.load(f)
            
            self.model = model_data['model']
            self.scaler = model_data['scaler']
            self.gesture_classes = model_data['gesture_classes']
            self.sequence_length = model_data['sequence_length']
            
            print(f"模型已加载: {path}")
            return True
        except Exception as e:
            print(f"加载模型失败: {e}")
            return False


def collect_training_data():
    """
    收集训练数据
    用于训练自定义手势识别模型
    """
    from ultralytics import YOLO
    import cv2
    
    print("="*50)
    print("手势训练数据收集工具")
    print("="*50)
    
    model = YOLO('yolo11n-pose.pt')
    cap = cv2.VideoCapture(0)
    
    if not cap.isOpened():
        print("无法打开摄像头")
        return
    
    gesture_name = input("请输入要收集的手势名称: ").strip()
    num_samples = int(input("要收集多少个样本? (建议 20-50): "))
    
    print(f"\n准备收集 '{gesture_name}' 手势数据")
    print("按空格键开始录制一个样本（持续 3 秒）")
    print("按 'q' 退出\n")
    
    samples = []
    sample_count = 0
    recording = False
    frame_buffer = []
    
    while sample_count < num_samples:
        ret, frame = cap.read()
        if not ret:
            break
        
        # 检测姿态
        results = model(frame, verbose=False)
        annotated_frame = results[0].plot()
        
        # 显示状态
        status = f"样本: {sample_count}/{num_samples}"
        if recording:
            status += f" - 录制中... ({len(frame_buffer)}/90)"
        else:
            status += " - 按空格键开始录制"
        
        cv2.putText(annotated_frame, status, (10, 30),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        cv2.putText(annotated_frame, f"Gesture: {gesture_name}", (10, 60),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 0, 0), 2)
        
        cv2.imshow('Collect Training Data', annotated_frame)
        
        key = cv2.waitKey(1) & 0xFF
        
        if key == ord(' ') and not recording:
            # 开始录制
            recording = True
            frame_buffer = []
            print(f"开始录制样本 {sample_count + 1}...")
        
        if recording:
            if results[0].keypoints is not None and len(results[0].keypoints) > 0:
                keypoints = results[0].keypoints.data[0].cpu().numpy()
                frame_buffer.append(keypoints)
            
            # 录制 90 帧（约 3 秒）
            if len(frame_buffer) >= 90:
                samples.append({
                    'gesture': gesture_name,
                    'keypoints': frame_buffer
                })
                sample_count += 1
                recording = False
                print(f"✓ 样本 {sample_count} 已保存")
        
        if key == ord('q'):
            break
    
    cap.release()
    cv2.destroyAllWindows()
    
    # 保存数据
    if samples:
        filename = f"training_data_{gesture_name}.pkl"
        with open(filename, 'wb') as f:
            pickle.dump(samples, f)
        print(f"\n✓ 训练数据已保存到: {filename}")
        print(f"共收集 {len(samples)} 个样本")
    else:
        print("\n未收集到数据")


if __name__ == "__main__":
    print("高级手势识别 - 机器学习模块")
    print("\n使用方法:")
    print("1. 收集训练数据: collect_training_data()")
    print("2. 训练模型: classifier.train_model(X_train, y_train)")
    print("3. 使用模型: classifier.predict()")
    
    # 示例：收集训练数据
    # collect_training_data()
