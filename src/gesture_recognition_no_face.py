"""
手势识别系统 - 无人脸识别版本
适用于无法安装 dlib 的环境
"""
from ultralytics import YOLO
import cv2
import numpy as np
from collections import defaultdict, deque
import pickle
import os


class GestureRecognizerNoFace:
    """手势识别器（不包含人脸识别）"""
    
    def __init__(self, gesture_model_path='yolo11n-pose.pt', debug=False):
        """
        初始化识别器
        
        Args:
            gesture_model_path: 手势检测模型路径
            debug: 是否开启调试模式
        """
        # 加载 YOLO 姿态估计模型
        self.pose_model = YOLO(gesture_model_path)
        
        # 手势历史记录
        self.gesture_history = defaultdict(lambda: deque(maxlen=10))
        
        # 手势分类器
        self.gesture_classifier = GestureClassifier()
        
        # 调试模式
        self.debug = debug
        
    def process_frame(self, frame, show_fps=True):
        """
        处理单帧图像
        
        Args:
            frame: 输入图像帧
            show_fps: 是否显示FPS
            
        Returns:
            处理后的帧和检测结果
        """
        # 使用 YOLO 进行姿态估计
        results = self.pose_model.track(frame, persist=True, verbose=False)
        
        detections = []
        
        if results[0].boxes is not None and results[0].keypoints is not None:
            boxes = results[0].boxes.xyxy.cpu().numpy()
            keypoints = results[0].keypoints.data.cpu().numpy()
            track_ids = results[0].boxes.id
            
            if track_ids is not None:
                track_ids = track_ids.cpu().numpy().astype(int)
            else:
                track_ids = list(range(len(boxes)))
            
            for box, kpts, track_id in zip(boxes, keypoints, track_ids):
                # 手势识别
                gesture = self.gesture_classifier.classify(kpts)
                
                # 调试信息
                if self.debug:
                    self._print_debug_info(kpts, gesture, track_id)
                
                # 添加到历史记录
                self.gesture_history[track_id].append(gesture)
                
                # 时序平滑
                smoothed_gesture = self._smooth_gesture(track_id)
                
                detections.append({
                    'person': f'Person_{track_id}',  # 使用跟踪ID标识
                    'bbox': box,
                    'gesture': smoothed_gesture,
                    'keypoints': kpts,
                    'track_id': track_id
                })
                
                # 在图像上绘制结果
                self._draw_detection(frame, box, f'Person_{track_id}', smoothed_gesture, kpts)
        
        return frame, detections
    
    def _smooth_gesture(self, track_id):
        """时序平滑手势识别结果"""
        if len(self.gesture_history[track_id]) < 3:
            return self.gesture_history[track_id][-1] if self.gesture_history[track_id] else "unknown"
        
        # 统计最近几帧中出现最多的手势
        recent_gestures = list(self.gesture_history[track_id])
        gesture_counts = defaultdict(int)
        for g in recent_gestures:
            gesture_counts[g] += 1
        
        return max(gesture_counts.items(), key=lambda x: x[1])[0]
    
    def _draw_detection(self, frame, bbox, person_name, gesture, keypoints):
        """在图像上绘制检测结果"""
        x1, y1, x2, y2 = map(int, bbox)
        
        # 绘制边界框
        cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
        
        # 绘制标签
        label = f"{person_name}: {gesture}"
        label_size, _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2)
        cv2.rectangle(frame, (x1, y1 - label_size[1] - 10), 
                     (x1 + label_size[0], y1), (0, 255, 0), -1)
        cv2.putText(frame, label, (x1, y1 - 5), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 2)
        
        # 绘制胸部线（参考线）
        if self.debug:
            left_shoulder = keypoints[5]
            right_shoulder = keypoints[6]
            if left_shoulder[2] > 0.3 and right_shoulder[2] > 0.3:
                shoulder_y = int((left_shoulder[1] + right_shoulder[1]) / 2)
                chest_y = shoulder_y + 150
                
                # 绘制肩膀线（绿色）
                cv2.line(frame, (x1, shoulder_y), (x2, shoulder_y), (0, 255, 0), 2)
                cv2.putText(frame, "Shoulder", (x1, shoulder_y - 5), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 255, 0), 1)
                
                # 绘制胸部线（黄色）
                cv2.line(frame, (x1, chest_y), (x2, chest_y), (0, 255, 255), 2)
                cv2.putText(frame, "Chest Line", (x1, chest_y - 5), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 255, 255), 1)
        
        # 绘制手部关键点
        self._draw_hand_keypoints(frame, keypoints)
    
    def _draw_hand_keypoints(self, frame, keypoints):
        """绘制手部关键点"""
        hand_indices = [7, 8, 9, 10]  # 肘和手腕
        
        for idx in hand_indices:
            if idx < len(keypoints):
                x, y, conf = keypoints[idx]
                if conf > 0.3:  # 降低显示阈值
                    cv2.circle(frame, (int(x), int(y)), 5, (0, 0, 255), -1)
                    # 显示置信度
                    if self.debug:
                        cv2.putText(frame, f'{conf:.2f}', (int(x)+10, int(y)), 
                                   cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 0), 1)
    
    def _print_debug_info(self, keypoints, gesture, track_id):
        """打印调试信息"""
        if len(keypoints) >= 11:
            left_wrist = keypoints[9]
            right_wrist = keypoints[10]
            left_elbow = keypoints[7]
            right_elbow = keypoints[8]
            left_shoulder = keypoints[5]
            right_shoulder = keypoints[6]
            
            print(f"\n--- Person_{track_id} 调试信息 ---")
            print(f"手势: {gesture}")
            
            # 计算胸部线位置
            if left_shoulder[2] > 0.3 and right_shoulder[2] > 0.3:
                shoulder_y = (left_shoulder[1] + right_shoulder[1]) / 2
                chest_y = shoulder_y + 150
                print(f"肩膀线: y={shoulder_y:.1f}")
                print(f"胸部线: y={chest_y:.1f}")
                
                # 判断手腕是否在胸部以上
                left_status = "✓ 胸部以上" if left_wrist[1] < chest_y else "✗ 胸部以下"
                right_status = "✓ 胸部以上" if right_wrist[1] < chest_y else "✗ 胸部以下"
                
                print(f"左手腕: y={left_wrist[1]:.1f}, 置信度={left_wrist[2]:.2f} [{left_status}]")
                print(f"右手腕: y={right_wrist[1]:.1f}, 置信度={right_wrist[2]:.2f} [{right_status}]")
            else:
                print(f"左手腕: 位置({left_wrist[0]:.1f}, {left_wrist[1]:.1f}), 置信度={left_wrist[2]:.2f}")
                print(f"右手腕: 位置({right_wrist[0]:.1f}, {right_wrist[1]:.1f}), 置信度={right_wrist[2]:.2f}")
            
            print(f"左肘部: 位置({left_elbow[0]:.1f}, {left_elbow[1]:.1f}), 置信度={left_elbow[2]:.2f}")
            print(f"右肘部: 位置({right_elbow[0]:.1f}, {right_elbow[1]:.1f}), 置信度={right_elbow[2]:.2f}")
    
    def stream_camera(self, camera_id=0):
        """
        处理摄像头流
        
        Args:
            camera_id: 摄像头ID
        """
        cap = cv2.VideoCapture(camera_id)
        
        if not cap.isOpened():
            print(f"无法打开摄像头: {camera_id}")
            return
        
        print(f"摄像头已启动 (ID: {camera_id})")
        print("按 'q' 退出\n")
        
        while True:
            ret, frame = cap.read()
            if not ret:
                print("无法读取摄像头画面")
                break
            
            # 处理帧
            processed_frame, detections = self.process_frame(frame)
            
            # 显示检测信息
            if detections:
                for det in detections:
                    print(f"\r{det['person']}: {det['gesture']}", end='')
            
            cv2.imshow('Gesture Recognition (No Face ID)', processed_frame)
            
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
        
        cap.release()
        cv2.destroyAllWindows()


class GestureClassifier:
    """手势分类器"""
    
    def __init__(self):
        """初始化手势分类器"""
        self.gesture_rules = {
            'wave': self._is_waving,
            'raise_hand': self._is_raising_hand,
            'point': self._is_pointing,
            'thumbs_up': self._is_thumbs_up,
            'stop': self._is_stop_gesture,
        }
    
    def classify(self, keypoints):
        """分类手势"""
        if len(keypoints) < 17:
            return "unknown"
        
        nose = keypoints[0]
        left_shoulder = keypoints[5]
        right_shoulder = keypoints[6]
        left_elbow = keypoints[7]
        right_elbow = keypoints[8]
        left_wrist = keypoints[9]
        right_wrist = keypoints[10]
        
        # 降低置信度阈值，从0.3改为0.2
        if left_wrist[2] < 0.2 and right_wrist[2] < 0.2:
            return "unknown"
        
        # 计算胸部位置（肩膀下方约150像素）
        # 使用左右肩膀的平均y坐标作为肩膀线
        if left_shoulder[2] > 0.3 and right_shoulder[2] > 0.3:
            shoulder_y = (left_shoulder[1] + right_shoulder[1]) / 2
            chest_y = shoulder_y + 150  # 胸部线在肩膀下方150像素
            
            # 检查手腕是否在胸部以上（y坐标更小表示更高）
            left_above_chest = left_wrist[2] > 0.2 and left_wrist[1] < chest_y
            right_above_chest = right_wrist[2] > 0.2 and right_wrist[1] < chest_y
            
            # 如果两只手都在胸部以下，返回neutral
            if not left_above_chest and not right_above_chest:
                return "neutral"
        
        for gesture_name, rule_func in self.gesture_rules.items():
            if rule_func(keypoints):
                return gesture_name
        
        return "neutral"
    
    def _is_waving(self, kpts):
        """检测挥手动作 - 手腕高于肩膀且接近头部"""
        left_wrist = kpts[9]
        right_wrist = kpts[10]
        left_shoulder = kpts[5]
        right_shoulder = kpts[6]
        nose = kpts[0]
        
        # 降低置信度要求
        if left_wrist[2] > 0.3 and left_shoulder[2] > 0.3 and nose[2] > 0.3:
            # 手腕高于肩膀（y坐标更小）且接近头部高度
            if left_wrist[1] < left_shoulder[1] and left_wrist[1] < nose[1] + 100:
                return True
        
        if right_wrist[2] > 0.3 and right_shoulder[2] > 0.3 and nose[2] > 0.3:
            if right_wrist[1] < right_shoulder[1] and right_wrist[1] < nose[1] + 100:
                return True
        
        return False
    
    def _is_raising_hand(self, kpts):
        """检测举手动作 - 手腕高于肘部且高于头部"""
        left_wrist = kpts[9]
        right_wrist = kpts[10]
        left_elbow = kpts[7]
        right_elbow = kpts[8]
        nose = kpts[0]
        
        # 降低置信度要求
        if left_wrist[2] > 0.3 and left_elbow[2] > 0.3 and nose[2] > 0.3:
            # 手腕高于肘部，且手腕高于鼻子（完全举起）
            if left_wrist[1] < left_elbow[1] and left_wrist[1] < nose[1] - 20:
                return True
        
        if right_wrist[2] > 0.3 and right_elbow[2] > 0.3 and nose[2] > 0.3:
            if right_wrist[1] < right_elbow[1] and right_wrist[1] < nose[1] - 20:
                return True
        
        return False
    
    def _is_pointing(self, kpts):
        """检测指向动作 - 手臂伸直向前或向侧面"""
        left_wrist = kpts[9]
        right_wrist = kpts[10]
        left_elbow = kpts[7]
        right_elbow = kpts[8]
        left_shoulder = kpts[5]
        right_shoulder = kpts[6]
        
        # 降低置信度要求
        if left_wrist[2] > 0.3 and left_elbow[2] > 0.3 and left_shoulder[2] > 0.3:
            # 计算手腕到肩膀的距离
            dist = np.sqrt((left_wrist[0] - left_shoulder[0])**2 + 
                          (left_wrist[1] - left_shoulder[1])**2)
            # 手臂伸直，距离较大
            if dist > 120:
                # 手腕和肘部高度相近（手臂伸直）
                if abs(left_wrist[1] - left_elbow[1]) < 80:
                    return True
        
        if right_wrist[2] > 0.3 and right_elbow[2] > 0.3 and right_shoulder[2] > 0.3:
            dist = np.sqrt((right_wrist[0] - right_shoulder[0])**2 + 
                          (right_wrist[1] - right_shoulder[1])**2)
            if dist > 120:
                if abs(right_wrist[1] - right_elbow[1]) < 80:
                    return True
        
        return False
    
    def _is_thumbs_up(self, kpts):
        """检测竖大拇指动作 - 手臂弯曲，手腕和肘部同高"""
        left_wrist = kpts[9]
        right_wrist = kpts[10]
        left_elbow = kpts[7]
        right_elbow = kpts[8]
        left_shoulder = kpts[5]
        right_shoulder = kpts[6]
        
        # 降低置信度要求
        if left_wrist[2] > 0.3 and left_elbow[2] > 0.3 and left_shoulder[2] > 0.3:
            # 手腕和肘部高度接近（手臂弯曲）
            if abs(left_wrist[1] - left_elbow[1]) < 60:
                # 手腕在肩膀高度附近或稍高
                if abs(left_wrist[1] - left_shoulder[1]) < 120:
                    return True
        
        if right_wrist[2] > 0.3 and right_elbow[2] > 0.3 and right_shoulder[2] > 0.3:
            if abs(right_wrist[1] - right_elbow[1]) < 60:
                if abs(right_wrist[1] - right_shoulder[1]) < 120:
                    return True
        
        return False
    
    def _is_stop_gesture(self, kpts):
        """检测停止手势 - 手掌向前，手腕在肩膀高度"""
        left_wrist = kpts[9]
        right_wrist = kpts[10]
        left_elbow = kpts[7]
        right_elbow = kpts[8]
        left_shoulder = kpts[5]
        right_shoulder = kpts[6]
        
        # 降低置信度要求
        if left_wrist[2] > 0.3 and left_elbow[2] > 0.3 and left_shoulder[2] > 0.3:
            # 手腕在肩膀高度附近
            if abs(left_wrist[1] - left_shoulder[1]) < 120:
                # 手腕在肘部前方（x坐标差异）
                if abs(left_wrist[0] - left_elbow[0]) > 30:
                    return True
        
        if right_wrist[2] > 0.3 and right_elbow[2] > 0.3 and right_shoulder[2] > 0.3:
            if abs(right_wrist[1] - right_shoulder[1]) < 120:
                if abs(right_wrist[0] - right_elbow[0]) > 30:
                    return True
        
        return False


if __name__ == "__main__":
    print("="*60)
    print("手势识别系统（无人脸识别版本）")
    print("="*60)
    print("\n注意: 此版本不包含人脸识别功能")
    print("将使用跟踪ID标识不同的人\n")
    
    recognizer = GestureRecognizerNoFace()
    recognizer.stream_camera(camera_id=0)
