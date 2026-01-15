"""
特定人员手势识别系统
结合人脸识别、手部检测和手势分类
"""
from ultralytics import YOLO
import cv2
import numpy as np
from collections import defaultdict, deque
import face_recognition
import pickle
import os


class PersonGestureRecognizer:
    """特定人员手势识别器"""
    
    def __init__(self, person_db_path='person_db.pkl', gesture_model_path='yolo11n-pose.pt'):
        """
        初始化识别器
        
        Args:
            person_db_path: 人脸数据库路径
            gesture_model_path: 手势检测模型路径
        """
        # 加载 YOLO 姿态估计模型（用于手部关键点检测）
        self.pose_model = YOLO(gesture_model_path)
        
        # 加载人脸数据库
        self.person_db = self._load_person_db(person_db_path)
        
        # 手势历史记录（用于时序分析）
        self.gesture_history = defaultdict(lambda: deque(maxlen=10))
        
        # 手势分类器
        self.gesture_classifier = GestureClassifier()
        
        # 跟踪ID到人员名称的映射
        self.track_to_person = {}
        
    def _load_person_db(self, db_path):
        """加载人脸数据库"""
        if os.path.exists(db_path):
            with open(db_path, 'rb') as f:
                return pickle.load(f)
        return {}
    
    def register_person(self, name, image_path):
        """
        注册新人员的人脸
        
        Args:
            name: 人员姓名
            image_path: 人脸图片路径
        """
        image = face_recognition.load_image_file(image_path)
        face_encodings = face_recognition.face_encodings(image)
        
        if len(face_encodings) > 0:
            self.person_db[name] = face_encodings[0]
            print(f"成功注册人员: {name}")
            return True
        else:
            print(f"未在图片中检测到人脸: {image_path}")
            return False
    
    def save_person_db(self, db_path='person_db.pkl'):
        """保存人脸数据库"""
        with open(db_path, 'wb') as f:
            pickle.dump(self.person_db, f)
        print(f"人脸数据库已保存到: {db_path}")
    
    def recognize_person(self, frame, bbox):
        """
        识别人脸
        
        Args:
            frame: 视频帧
            bbox: 人体边界框 [x1, y1, x2, y2]
            
        Returns:
            人员姓名或 None
        """
        if len(self.person_db) == 0:
            return None
        
        x1, y1, x2, y2 = map(int, bbox)
        # 扩展边界框以包含头部区域
        face_region = frame[max(0, y1):min(frame.shape[0], y1 + (y2-y1)//3), 
                           max(0, x1):min(frame.shape[1], x2)]
        
        if face_region.size == 0:
            return None
        
        # 转换为 RGB
        rgb_face = cv2.cvtColor(face_region, cv2.COLOR_BGR2RGB)
        
        # 检测人脸编码
        face_encodings = face_recognition.face_encodings(rgb_face)
        
        if len(face_encodings) == 0:
            return None
        
        face_encoding = face_encodings[0]
        
        # 与数据库中的人脸进行比对
        for name, known_encoding in self.person_db.items():
            matches = face_recognition.compare_faces([known_encoding], face_encoding, tolerance=0.6)
            if matches[0]:
                return name
        
        return None
    
    def process_frame(self, frame, target_person=None):
        """
        处理单帧图像
        
        Args:
            frame: 输入图像帧
            target_person: 目标人员姓名（None表示处理所有已注册人员）
            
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
                # 识别人员
                if track_id not in self.track_to_person:
                    person_name = self.recognize_person(frame, box)
                    if person_name:
                        self.track_to_person[track_id] = person_name
                else:
                    person_name = self.track_to_person[track_id]
                
                # 如果指定了目标人员，只处理该人员
                if target_person and person_name != target_person:
                    continue
                
                # 如果未识别到注册人员，跳过
                if person_name is None:
                    continue
                
                # 提取手部关键点（COCO格式：9-左手腕，10-右手腕等）
                gesture = self.gesture_classifier.classify(kpts)
                
                # 添加到历史记录
                self.gesture_history[track_id].append(gesture)
                
                # 时序平滑
                smoothed_gesture = self._smooth_gesture(track_id)
                
                detections.append({
                    'person': person_name,
                    'bbox': box,
                    'gesture': smoothed_gesture,
                    'keypoints': kpts,
                    'track_id': track_id
                })
                
                # 在图像上绘制结果
                self._draw_detection(frame, box, person_name, smoothed_gesture, kpts)
        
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
        
        # 绘制人员姓名和手势
        label = f"{person_name}: {gesture}"
        label_size, _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2)
        cv2.rectangle(frame, (x1, y1 - label_size[1] - 10), 
                     (x1 + label_size[0], y1), (0, 255, 0), -1)
        cv2.putText(frame, label, (x1, y1 - 5), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 2)
        
        # 绘制手部关键点
        self._draw_hand_keypoints(frame, keypoints)
    
    def _draw_hand_keypoints(self, frame, keypoints):
        """绘制手部关键点"""
        # COCO 姿态关键点索引
        # 9: 左手腕, 10: 右手腕
        # 7: 左肘, 8: 右肘
        hand_indices = [7, 8, 9, 10]
        
        for idx in hand_indices:
            if idx < len(keypoints):
                x, y, conf = keypoints[idx]
                if conf > 0.5:  # 置信度阈值
                    cv2.circle(frame, (int(x), int(y)), 5, (0, 0, 255), -1)
    
    def process_video(self, video_path, output_path=None, target_person=None):
        """
        处理视频
        
        Args:
            video_path: 输入视频路径
            output_path: 输出视频路径（None表示不保存）
            target_person: 目标人员姓名
        """
        cap = cv2.VideoCapture(video_path)
        
        if not cap.isOpened():
            print(f"无法打开视频: {video_path}")
            return
        
        # 获取视频属性
        fps = int(cap.get(cv2.CAP_PROP_FPS))
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        
        # 创建视频写入器
        writer = None
        if output_path:
            fourcc = cv2.VideoWriter_fourcc(*'mp4v')
            writer = cv2.VideoWriter(output_path, fourcc, fps, (width, height))
        
        frame_count = 0
        
        print(f"开始处理视频: {video_path}")
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            frame_count += 1
            
            # 处理帧
            processed_frame, detections = self.process_frame(frame, target_person)
            
            # 显示结果
            cv2.imshow('Gesture Recognition', processed_frame)
            
            # 保存视频
            if writer:
                writer.write(processed_frame)
            
            # 打印检测结果
            if detections:
                for det in detections:
                    print(f"帧 {frame_count}: {det['person']} - {det['gesture']}")
            
            # 按 'q' 退出
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
        
        cap.release()
        if writer:
            writer.release()
        cv2.destroyAllWindows()
        
        print(f"视频处理完成，共处理 {frame_count} 帧")
    
    def process_realtime(self, camera_id=0, target_person=None):
        """
        实时处理摄像头输入
        
        Args:
            camera_id: 摄像头ID
            target_person: 目标人员姓名
        """
        cap = cv2.VideoCapture(camera_id)
        
        if not cap.isOpened():
            print(f"无法打开摄像头: {camera_id}")
            return
        
        print("实时手势识别已启动，按 'q' 退出")
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            # 处理帧
            processed_frame, detections = self.process_frame(frame, target_person)
            
            # 显示结果
            cv2.imshow('Real-time Gesture Recognition', processed_frame)
            
            # 按 'q' 退出
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
        
        cap.release()
        cv2.destroyAllWindows()


class GestureClassifier:
    """手势分类器"""
    
    def __init__(self):
        """初始化手势分类器"""
        # 定义手势规则
        self.gesture_rules = {
            'wave': self._is_waving,
            'raise_hand': self._is_raising_hand,
            'point': self._is_pointing,
            'thumbs_up': self._is_thumbs_up,
            'stop': self._is_stop_gesture,
        }
    
    def classify(self, keypoints):
        """
        分类手势
        
        Args:
            keypoints: 关键点数组 [17, 3] (x, y, confidence)
            
        Returns:
            手势名称
        """
        # 检查关键点有效性
        if len(keypoints) < 17:
            return "unknown"
        
        # 提取关键点
        nose = keypoints[0]
        left_shoulder = keypoints[5]
        right_shoulder = keypoints[6]
        left_elbow = keypoints[7]
        right_elbow = keypoints[8]
        left_wrist = keypoints[9]
        right_wrist = keypoints[10]
        
        # 检查关键点置信度
        if left_wrist[2] < 0.3 and right_wrist[2] < 0.3:
            return "unknown"
        
        # 按优先级检查手势
        for gesture_name, rule_func in self.gesture_rules.items():
            if rule_func(keypoints):
                return gesture_name
        
        return "neutral"
    
    def _is_waving(self, kpts):
        """检测挥手动作"""
        left_wrist = kpts[9]
        right_wrist = kpts[10]
        left_shoulder = kpts[5]
        right_shoulder = kpts[6]
        nose = kpts[0]
        
        # 手腕高于肩膀且接近头部高度
        if left_wrist[2] > 0.5:
            if left_wrist[1] < left_shoulder[1] and left_wrist[1] < nose[1] + 50:
                return True
        
        if right_wrist[2] > 0.5:
            if right_wrist[1] < right_shoulder[1] and right_wrist[1] < nose[1] + 50:
                return True
        
        return False
    
    def _is_raising_hand(self, kpts):
        """检测举手动作"""
        left_wrist = kpts[9]
        right_wrist = kpts[10]
        left_elbow = kpts[7]
        right_elbow = kpts[8]
        nose = kpts[0]
        
        # 手腕高于肘部且高于鼻子
        if left_wrist[2] > 0.5 and left_elbow[2] > 0.5:
            if left_wrist[1] < left_elbow[1] and left_wrist[1] < nose[1]:
                return True
        
        if right_wrist[2] > 0.5 and right_elbow[2] > 0.5:
            if right_wrist[1] < right_elbow[1] and right_wrist[1] < nose[1]:
                return True
        
        return False
    
    def _is_pointing(self, kpts):
        """检测指向动作"""
        left_wrist = kpts[9]
        right_wrist = kpts[10]
        left_elbow = kpts[7]
        right_elbow = kpts[8]
        left_shoulder = kpts[5]
        right_shoulder = kpts[6]
        
        # 手臂伸直（手腕远离肩膀）
        if left_wrist[2] > 0.5 and left_elbow[2] > 0.5 and left_shoulder[2] > 0.5:
            dist = np.sqrt((left_wrist[0] - left_shoulder[0])**2 + 
                          (left_wrist[1] - left_shoulder[1])**2)
            if dist > 150:  # 手臂伸展距离阈值
                return True
        
        if right_wrist[2] > 0.5 and right_elbow[2] > 0.5 and right_shoulder[2] > 0.5:
            dist = np.sqrt((right_wrist[0] - right_shoulder[0])**2 + 
                          (right_wrist[1] - right_shoulder[1])**2)
            if dist > 150:
                return True
        
        return False
    
    def _is_thumbs_up(self, kpts):
        """检测竖大拇指动作（简化版本）"""
        # 注意：标准COCO姿态估计不包含手指关键点
        # 这里使用手腕位置作为近似判断
        left_wrist = kpts[9]
        right_wrist = kpts[10]
        left_elbow = kpts[7]
        right_elbow = kpts[8]
        
        # 手腕略高于肘部，手臂弯曲
        if left_wrist[2] > 0.5 and left_elbow[2] > 0.5:
            if abs(left_wrist[1] - left_elbow[1]) < 50:
                return True
        
        if right_wrist[2] > 0.5 and right_elbow[2] > 0.5:
            if abs(right_wrist[1] - right_elbow[1]) < 50:
                return True
        
        return False
    
    def _is_stop_gesture(self, kpts):
        """检测停止手势（手掌向前）"""
        left_wrist = kpts[9]
        right_wrist = kpts[10]
        left_shoulder = kpts[5]
        right_shoulder = kpts[6]
        
        # 手腕在肩膀高度附近，手臂向前伸
        if left_wrist[2] > 0.5 and left_shoulder[2] > 0.5:
            if abs(left_wrist[1] - left_shoulder[1]) < 100:
                return True
        
        if right_wrist[2] > 0.5 and right_shoulder[2] > 0.5:
            if abs(right_wrist[1] - right_shoulder[1]) < 100:
                return True
        
        return False


if __name__ == "__main__":
    # 使用示例
    recognizer = PersonGestureRecognizer()
    
    # 1. 注册人员（首次使用时需要）
    # recognizer.register_person("张三", "path/to/zhangsan.jpg")
    # recognizer.register_person("李四", "path/to/lisi.jpg")
    # recognizer.save_person_db()
    
    # 2. 处理视频
    # recognizer.process_video("input.mp4", "output.mp4", target_person="张三")
    
    # 3. 实时处理
    # recognizer.process_realtime(camera_id=0, target_person="张三")
    
    print("手势识别系统已就绪")
    print("使用方法:")
    print("1. 注册人员: recognizer.register_person('姓名', '照片路径')")
    print("2. 处理视频: recognizer.process_video('视频路径', '输出路径', target_person='姓名')")
    print("3. 实时识别: recognizer.process_realtime(camera_id=0, target_person='姓名')")
