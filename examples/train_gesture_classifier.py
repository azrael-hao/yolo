#!/usr/bin/env python
"""
手势分类器训练脚本
使用YOLO提取特征 + 机器学习分类器
注意：这不是微调YOLO，而是训练一个独立的分类器
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np
import cv2
from ultralytics import YOLO
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, confusion_matrix
import pickle
from collections import deque
import json


class GestureDataCollector:
    """手势数据收集器"""
    
    def __init__(self, model_path='yolo11n-pose.pt'):
        self.pose_model = YOLO(model_path)
        self.data = []
        self.labels = []
        
    def extract_features(self, keypoints):
        """
        从关键点提取特征向量
        
        特征包括：
        1. 关键点位置（归一化）
        2. 关键点之间的距离
        3. 关键点之间的角度
        4. 相对位置关系
        """
        if len(keypoints) < 17:
            return None
        
        features = []
        
        # 获取关键点
        nose = keypoints[0]
        left_shoulder = keypoints[5]
        right_shoulder = keypoints[6]
        left_elbow = keypoints[7]
        right_elbow = keypoints[8]
        left_wrist = keypoints[9]
        right_wrist = keypoints[10]
        
        # 检查置信度
        if left_wrist[2] < 0.2 and right_wrist[2] < 0.2:
            return None
        
        # 计算参考尺度（肩膀宽度）
        shoulder_width = np.linalg.norm(
            np.array([left_shoulder[0], left_shoulder[1]]) - 
            np.array([right_shoulder[0], right_shoulder[1]])
        )
        if shoulder_width < 10:  # 避免除零
            return None
        
        # === 特征1: 归一化的关键点位置 ===
        # 相对于肩膀中心的位置
        shoulder_center = np.array([
            (left_shoulder[0] + right_shoulder[0]) / 2,
            (left_shoulder[1] + right_shoulder[1]) / 2
        ])
        
        for kpt in [left_wrist, right_wrist, left_elbow, right_elbow, nose]:
            rel_x = (kpt[0] - shoulder_center[0]) / shoulder_width
            rel_y = (kpt[1] - shoulder_center[1]) / shoulder_width
            features.extend([rel_x, rel_y, kpt[2]])  # x, y, confidence
        
        # === 特征2: 距离特征 ===
        # 手腕到肩膀的距离
        left_wrist_to_shoulder = np.linalg.norm(
            np.array([left_wrist[0], left_wrist[1]]) - 
            np.array([left_shoulder[0], left_shoulder[1]])
        ) / shoulder_width
        
        right_wrist_to_shoulder = np.linalg.norm(
            np.array([right_wrist[0], right_wrist[1]]) - 
            np.array([right_shoulder[0], right_shoulder[1]])
        ) / shoulder_width
        
        # 手腕到鼻子的距离
        left_wrist_to_nose = np.linalg.norm(
            np.array([left_wrist[0], left_wrist[1]]) - 
            np.array([nose[0], nose[1]])
        ) / shoulder_width
        
        right_wrist_to_nose = np.linalg.norm(
            np.array([right_wrist[0], right_wrist[1]]) - 
            np.array([nose[0], nose[1]])
        ) / shoulder_width
        
        # 双手之间的距离
        hands_distance = np.linalg.norm(
            np.array([left_wrist[0], left_wrist[1]]) - 
            np.array([right_wrist[0], right_wrist[1]])
        ) / shoulder_width
        
        features.extend([
            left_wrist_to_shoulder,
            right_wrist_to_shoulder,
            left_wrist_to_nose,
            right_wrist_to_nose,
            hands_distance
        ])
        
        # === 特征3: 角度特征 ===
        # 左臂角度（肩-肘-腕）
        left_arm_angle = self._calculate_angle(
            left_shoulder[:2], left_elbow[:2], left_wrist[:2]
        )
        
        # 右臂角度
        right_arm_angle = self._calculate_angle(
            right_shoulder[:2], right_elbow[:2], right_wrist[:2]
        )
        
        features.extend([left_arm_angle, right_arm_angle])
        
        # === 特征4: 相对高度 ===
        # 手腕相对于肩膀的高度
        left_wrist_height = (left_shoulder[1] - left_wrist[1]) / shoulder_width
        right_wrist_height = (right_shoulder[1] - right_wrist[1]) / shoulder_width
        
        features.extend([left_wrist_height, right_wrist_height])
        
        return np.array(features)
    
    def _calculate_angle(self, p1, p2, p3):
        """计算三点形成的角度（度数）"""
        v1 = np.array(p1) - np.array(p2)
        v2 = np.array(p3) - np.array(p2)
        
        cos_angle = np.dot(v1, v2) / (np.linalg.norm(v1) * np.linalg.norm(v2) + 1e-6)
        angle = np.arccos(np.clip(cos_angle, -1.0, 1.0))
        
        return np.degrees(angle)
    
    def collect_from_camera(self, gesture_name, num_samples=50):
        """从摄像头收集手势数据"""
        cap = cv2.VideoCapture(0)
        
        print(f"\n开始收集手势: {gesture_name}")
        print(f"目标样本数: {num_samples}")
        print("准备好后按空格键开始收集，按 'q' 退出\n")
        
        collected = 0
        collecting = False
        
        while collected < num_samples:
            ret, frame = cap.read()
            if not ret:
                break
            
            # 检测姿态
            results = self.pose_model(frame, verbose=False)
            
            if results[0].keypoints is not None and len(results[0].keypoints.data) > 0:
                keypoints = results[0].keypoints.data[0].cpu().numpy()
                
                # 提取特征
                features = self.extract_features(keypoints)
                
                if features is not None and collecting:
                    self.data.append(features)
                    self.labels.append(gesture_name)
                    collected += 1
                    print(f"已收集: {collected}/{num_samples}")
                
                # 绘制关键点
                annotated_frame = results[0].plot()
            else:
                annotated_frame = frame.copy()
            
            # 显示状态
            status = f"Gesture: {gesture_name} | Collected: {collected}/{num_samples}"
            if not collecting:
                status += " | Press SPACE to start"
            else:
                status += " | Collecting..."
            
            cv2.putText(annotated_frame, status, (10, 30),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            
            cv2.imshow('Data Collection', annotated_frame)
            
            key = cv2.waitKey(1) & 0xFF
            if key == ord(' '):
                collecting = not collecting
                print("收集状态:", "开始" if collecting else "暂停")
            elif key == ord('q'):
                break
        
        cap.release()
        cv2.destroyAllWindows()
        
        print(f"✅ 完成收集手势: {gesture_name}, 共 {collected} 个样本\n")
    
    def save_dataset(self, filepath='gesture_dataset.pkl'):
        """保存数据集"""
        data = {
            'features': np.array(self.data),
            'labels': np.array(self.labels)
        }
        with open(filepath, 'wb') as f:
            pickle.dump(data, f)
        print(f"✅ 数据集已保存到: {filepath}")
    
    def load_dataset(self, filepath='gesture_dataset.pkl'):
        """加载数据集"""
        with open(filepath, 'rb') as f:
            data = pickle.load(f)
        self.data = data['features'].tolist()
        self.labels = data['labels'].tolist()
        print(f"✅ 数据集已加载: {len(self.data)} 个样本")


class GestureClassifierTrainer:
    """手势分类器训练器"""
    
    def __init__(self):
        self.model = RandomForestClassifier(
            n_estimators=100,
            max_depth=20,
            random_state=42
        )
        self.feature_extractor = GestureDataCollector()
    
    def train(self, X, y):
        """训练分类器"""
        print("\n开始训练分类器...")
        
        # 划分训练集和测试集
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42, stratify=y
        )
        
        print(f"训练集: {len(X_train)} 个样本")
        print(f"测试集: {len(X_test)} 个样本")
        
        # 训练模型
        self.model.fit(X_train, y_train)
        
        # 评估
        train_score = self.model.score(X_train, y_train)
        test_score = self.model.score(X_test, y_test)
        
        print(f"\n训练集准确率: {train_score:.2%}")
        print(f"测试集准确率: {test_score:.2%}")
        
        # 详细报告
        y_pred = self.model.predict(X_test)
        print("\n分类报告:")
        print(classification_report(y_test, y_pred))
        
        print("\n混淆矩阵:")
        print(confusion_matrix(y_test, y_pred))
        
        return train_score, test_score
    
    def save_model(self, filepath='gesture_classifier.pkl'):
        """保存模型"""
        with open(filepath, 'wb') as f:
            pickle.dump(self.model, f)
        print(f"\n✅ 模型已保存到: {filepath}")
    
    def load_model(self, filepath='gesture_classifier.pkl'):
        """加载模型"""
        with open(filepath, 'rb') as f:
            self.model = pickle.load(f)
        print(f"✅ 模型已加载: {filepath}")


def main():
    """主函数"""
    print("="*60)
    print("手势分类器训练工具")
    print("="*60)
    print("\n说明:")
    print("1. 这是特征提取 + 分类器方案，不是微调YOLO")
    print("2. YOLO模型保持冻结，只训练分类器")
    print("3. 需要为每个手势收集50-100个样本")
    print("="*60)
    
    collector = GestureDataCollector()
    
    # 定义要收集的手势
    gestures = ['wave', 'raise_hand', 'point', 'thumbs_up', 'stop']
    
    print("\n请选择操作:")
    print("1. 收集新数据集")
    print("2. 加载已有数据集并训练")
    print("3. 退出")
    
    choice = input("\n请输入选项 (1/2/3): ").strip()
    
    if choice == '1':
        # 收集数据
        for gesture in gestures:
            input(f"\n准备收集手势: {gesture}\n按回车键继续...")
            collector.collect_from_camera(gesture, num_samples=50)
        
        # 保存数据集
        collector.save_dataset('gesture_dataset.pkl')
        
        # 训练模型
        trainer = GestureClassifierTrainer()
        X = np.array(collector.data)
        y = np.array(collector.labels)
        trainer.train(X, y)
        trainer.save_model('gesture_classifier.pkl')
        
    elif choice == '2':
        # 加载数据集
        collector.load_dataset('gesture_dataset.pkl')
        
        # 训练模型
        trainer = GestureClassifierTrainer()
        X = np.array(collector.data)
        y = np.array(collector.labels)
        trainer.train(X, y)
        trainer.save_model('gesture_classifier.pkl')
        
    else:
        print("退出")
        return
    
    print("\n✅ 完成！")
    print("现在可以使用训练好的模型进行手势识别了")


if __name__ == "__main__":
    main()
