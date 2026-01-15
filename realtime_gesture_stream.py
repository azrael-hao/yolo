"""
实时视频流手势识别系统
针对实时性能优化，支持摄像头、RTSP流、视频文件等多种输入源
"""
from ultralytics import YOLO
import cv2
import numpy as np
from collections import defaultdict, deque
import time
import threading
from queue import Queue
import face_recognition
import pickle
import os


class RealtimeGestureStream:
    """实时手势识别流处理器"""
    
    def __init__(self, 
                 person_db_path='person_db.pkl',
                 model_path='yolo11n-pose.pt',
                 skip_frames=2,
                 face_check_interval=30,
                 enable_gpu=True):
        """
        初始化实时识别器
        
        Args:
            person_db_path: 人脸数据库路径
            model_path: YOLO模型路径
            skip_frames: 跳帧数（0=不跳帧，1=每2帧处理1次，2=每3帧处理1次）
            face_check_interval: 人脸识别间隔帧数（减少人脸识别频率以提高性能）
            enable_gpu: 是否启用GPU加速
        """
        # 加载YOLO模型
        self.model = YOLO(model_path)
        if not enable_gpu:
            self.model.to('cpu')
        
        # 加载人脸数据库
        self.person_db = self._load_person_db(person_db_path)
        
        # 性能优化参数
        self.skip_frames = skip_frames
        self.face_check_interval = face_check_interval
        
        # 跟踪数据
        self.track_to_person = {}  # 跟踪ID到人员名称
        self.track_last_face_check = {}  # 上次人脸识别时间
        self.gesture_history = defaultdict(lambda: deque(maxlen=5))  # 手势历史
        
        # 性能统计
        self.fps_counter = deque(maxlen=30)
        self.frame_count = 0
        
        # 手势分类器
        self.gesture_classifier = FastGestureClassifier()
        
        # 异步处理队列（可选）
        self.use_async = False
        self.frame_queue = Queue(maxsize=2)
        self.result_queue = Queue(maxsize=2)
        
    def _load_person_db(self, db_path):
        """加载人脸数据库"""
        if os.path.exists(db_path):
            with open(db_path, 'rb') as f:
                return pickle.load(f)
        return {}
    
    def recognize_person_fast(self, frame, bbox, track_id):
        """
        快速人脸识别（带缓存和间隔控制）
        
        Args:
            frame: 视频帧
            bbox: 边界框
            track_id: 跟踪ID
            
        Returns:
            人员姓名或None
        """
        # 如果已识别过该跟踪ID，检查是否需要重新识别
        if track_id in self.track_to_person:
            last_check = self.track_last_face_check.get(track_id, 0)
            if self.frame_count - last_check < self.face_check_interval:
                return self.track_to_person[track_id]
        
        # 执行人脸识别
        if len(self.person_db) == 0:
            return None
        
        x1, y1, x2, y2 = map(int, bbox)
        # 只取头部区域
        face_region = frame[max(0, y1):min(frame.shape[0], y1 + (y2-y1)//3), 
                           max(0, x1):min(frame.shape[1], x2)]
        
        if face_region.size == 0:
            return None
        
        # 缩小图像以加快处理速度
        face_region_small = cv2.resize(face_region, (0, 0), fx=0.5, fy=0.5)
        rgb_face = cv2.cvtColor(face_region_small, cv2.COLOR_BGR2RGB)
        
        # 检测人脸
        face_encodings = face_recognition.face_encodings(rgb_face)
        
        if len(face_encodings) == 0:
            return None
        
        face_encoding = face_encodings[0]
        
        # 与数据库比对
        for name, known_encoding in self.person_db.items():
            matches = face_recognition.compare_faces([known_encoding], face_encoding, tolerance=0.6)
            if matches[0]:
                self.track_to_person[track_id] = name
                self.track_last_face_check[track_id] = self.frame_count
                return name
        
        return None
    
    def process_frame(self, frame, target_person=None, show_fps=True):
        """
        处理单帧
        
        Args:
            frame: 输入帧
            target_person: 目标人员（None=所有人员）
            show_fps: 是否显示FPS
            
        Returns:
            (处理后的帧, 检测结果列表, FPS)
        """
        start_time = time.time()
        self.frame_count += 1
        
        # 跳帧处理
        if self.skip_frames > 0 and self.frame_count % (self.skip_frames + 1) != 0:
            return frame, [], 0
        
        # YOLO姿态检测
        results = self.model.track(frame, persist=True, verbose=False, conf=0.5)
        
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
                # 人脸识别（带缓存）
                person_name = self.recognize_person_fast(frame, box, track_id)
                
                # 过滤目标人员
                if target_person and person_name != target_person:
                    continue
                
                if person_name is None and len(self.person_db) > 0:
                    continue
                
                # 手势识别
                gesture = self.gesture_classifier.classify(kpts)
                
                # 时序平滑
                self.gesture_history[track_id].append(gesture)
                smoothed_gesture = self._smooth_gesture(track_id)
                
                detections.append({
                    'person': person_name,
                    'bbox': box,
                    'gesture': smoothed_gesture,
                    'keypoints': kpts,
                    'track_id': track_id
                })
                
                # 绘制结果
                self._draw_detection(frame, box, person_name, smoothed_gesture)
        
        # 计算FPS
        process_time = time.time() - start_time
        fps = 1.0 / process_time if process_time > 0 else 0
        self.fps_counter.append(fps)
        avg_fps = np.mean(self.fps_counter)
        
        # 显示FPS
        if show_fps:
            cv2.putText(frame, f"FPS: {avg_fps:.1f}", (10, 30),
                       cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        
        return frame, detections, avg_fps
    
    def _smooth_gesture(self, track_id):
        """手势平滑"""
        if len(self.gesture_history[track_id]) < 2:
            return self.gesture_history[track_id][-1] if self.gesture_history[track_id] else "unknown"
        
        # 投票机制
        recent = list(self.gesture_history[track_id])
        gesture_counts = defaultdict(int)
        for g in recent:
            gesture_counts[g] += 1
        
        return max(gesture_counts.items(), key=lambda x: x[1])[0]
    
    def _draw_detection(self, frame, bbox, person_name, gesture):
        """绘制检测结果"""
        x1, y1, x2, y2 = map(int, bbox)
        
        # 绘制边界框
        color = (0, 255, 0) if person_name else (128, 128, 128)
        cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
        
        # 绘制标签
        label = f"{person_name or 'Unknown'}: {gesture}"
        label_size, _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2)
        
        cv2.rectangle(frame, (x1, y1 - label_size[1] - 10), 
                     (x1 + label_size[0], y1), color, -1)
        cv2.putText(frame, label, (x1, y1 - 5), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 2)
    
    def stream_camera(self, camera_id=0, target_person=None, window_name='Realtime Gesture Recognition'):
        """
        处理摄像头流
        
        Args:
            camera_id: 摄像头ID
            target_person: 目标人员
            window_name: 窗口名称
        """
        cap = cv2.VideoCapture(camera_id)
        
        if not cap.isOpened():
            print(f"无法打开摄像头: {camera_id}")
            return
        
        # 设置摄像头参数以提高性能
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        cap.set(cv2.CAP_PROP_FPS, 30)
        
        print(f"摄像头已启动 (ID: {camera_id})")
        print(f"目标人员: {target_person or '所有已注册人员'}")
        print("按 'q' 退出, 'p' 暂停/继续, 's' 截图\n")
        
        paused = False
        
        while True:
            if not paused:
                ret, frame = cap.read()
                if not ret:
                    print("无法读取摄像头画面")
                    break
                
                # 处理帧
                processed_frame, detections, fps = self.process_frame(frame, target_person)
                
                # 显示检测信息
                if detections:
                    for det in detections:
                        print(f"\r帧 {self.frame_count}: {det['person']} - {det['gesture']} | FPS: {fps:.1f}", end='')
                
                cv2.imshow(window_name, processed_frame)
            
            key = cv2.waitKey(1) & 0xFF
            
            if key == ord('q'):
                break
            elif key == ord('p'):
                paused = not paused
                print(f"\n{'暂停' if paused else '继续'}")
            elif key == ord('s'):
                filename = f"screenshot_{int(time.time())}.jpg"
                cv2.imwrite(filename, processed_frame)
                print(f"\n截图已保存: {filename}")
        
        cap.release()
        cv2.destroyAllWindows()
        print(f"\n\n处理完成，共 {self.frame_count} 帧")
    
    def stream_rtsp(self, rtsp_url, target_person=None, window_name='RTSP Stream'):
        """
        处理RTSP视频流
        
        Args:
            rtsp_url: RTSP流地址 (例如: rtsp://192.168.1.100:554/stream)
            target_person: 目标人员
            window_name: 窗口名称
        """
        cap = cv2.VideoCapture(rtsp_url)
        
        if not cap.isOpened():
            print(f"无法连接RTSP流: {rtsp_url}")
            return
        
        print(f"RTSP流已连接: {rtsp_url}")
        print(f"目标人员: {target_person or '所有已注册人员'}")
        print("按 'q' 退出\n")
        
        reconnect_attempts = 0
        max_reconnect = 5
        
        while True:
            ret, frame = cap.read()
            
            if not ret:
                print(f"\n连接断开，尝试重连... ({reconnect_attempts + 1}/{max_reconnect})")
                reconnect_attempts += 1
                
                if reconnect_attempts >= max_reconnect:
                    print("重连失败次数过多，退出")
                    break
                
                cap.release()
                time.sleep(2)
                cap = cv2.VideoCapture(rtsp_url)
                continue
            
            reconnect_attempts = 0
            
            # 处理帧
            processed_frame, detections, fps = self.process_frame(frame, target_person)
            
            # 显示
            cv2.imshow(window_name, processed_frame)
            
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
        
        cap.release()
        cv2.destroyAllWindows()
    
    def stream_video_file(self, video_path, target_person=None, output_path=None, 
                         window_name='Video Stream', show_window=True):
        """
        处理视频文件流
        
        Args:
            video_path: 视频文件路径
            target_person: 目标人员
            output_path: 输出视频路径
            window_name: 窗口名称
            show_window: 是否显示窗口
        """
        cap = cv2.VideoCapture(video_path)
        
        if not cap.isOpened():
            print(f"无法打开视频: {video_path}")
            return
        
        # 获取视频属性
        fps = int(cap.get(cv2.CAP_PROP_FPS))
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        
        print(f"视频: {video_path}")
        print(f"分辨率: {width}x{height}, FPS: {fps}, 总帧数: {total_frames}")
        print(f"目标人员: {target_person or '所有已注册人员'}\n")
        
        # 创建视频写入器
        writer = None
        if output_path:
            fourcc = cv2.VideoWriter_fourcc(*'mp4v')
            writer = cv2.VideoWriter(output_path, fourcc, fps, (width, height))
        
        start_time = time.time()
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            # 处理帧
            processed_frame, detections, current_fps = self.process_frame(frame, target_person)
            
            # 保存
            if writer:
                writer.write(processed_frame)
            
            # 显示
            if show_window:
                cv2.imshow(window_name, processed_frame)
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    break
            
            # 进度
            progress = (self.frame_count / total_frames) * 100
            print(f"\r进度: {progress:.1f}% ({self.frame_count}/{total_frames}) | FPS: {current_fps:.1f}", end='')
        
        elapsed_time = time.time() - start_time
        
        cap.release()
        if writer:
            writer.release()
        if show_window:
            cv2.destroyAllWindows()
        
        print(f"\n\n处理完成!")
        print(f"总帧数: {self.frame_count}")
        print(f"耗时: {elapsed_time:.2f}秒")
        print(f"平均FPS: {self.frame_count / elapsed_time:.2f}")
        if output_path:
            print(f"输出已保存: {output_path}")


class FastGestureClassifier:
    """快速手势分类器（优化版）"""
    
    def classify(self, keypoints):
        """
        快速分类手势
        
        Args:
            keypoints: [17, 3] 关键点数组
            
        Returns:
            手势名称
        """
        if len(keypoints) < 17:
            return "unknown"
        
        # 提取关键点
        nose = keypoints[0]
        left_shoulder = keypoints[5]
        right_shoulder = keypoints[6]
        left_wrist = keypoints[9]
        right_wrist = keypoints[10]
        
        # 检查置信度
        if left_wrist[2] < 0.3 and right_wrist[2] < 0.3:
            return "unknown"
        
        # 快速规则检查（按优先级）
        
        # 1. 举手（手腕高于鼻子）
        if left_wrist[2] > 0.5 and left_wrist[1] < nose[1] - 50:
            return "raise_hand"
        if right_wrist[2] > 0.5 and right_wrist[1] < nose[1] - 50:
            return "raise_hand"
        
        # 2. 挥手（手腕在肩膀上方且接近头部）
        if left_wrist[2] > 0.5 and left_shoulder[2] > 0.5:
            if left_wrist[1] < left_shoulder[1] and left_wrist[1] < nose[1] + 50:
                return "wave"
        
        if right_wrist[2] > 0.5 and right_shoulder[2] > 0.5:
            if right_wrist[1] < right_shoulder[1] and right_wrist[1] < nose[1] + 50:
                return "wave"
        
        # 3. 指向（手臂伸直）
        if left_wrist[2] > 0.5 and left_shoulder[2] > 0.5:
            dist = np.sqrt((left_wrist[0] - left_shoulder[0])**2 + 
                          (left_wrist[1] - left_shoulder[1])**2)
            if dist > 150:
                return "point"
        
        if right_wrist[2] > 0.5 and right_shoulder[2] > 0.5:
            dist = np.sqrt((right_wrist[0] - right_shoulder[0])**2 + 
                          (right_wrist[1] - right_shoulder[1])**2)
            if dist > 150:
                return "point"
        
        # 4. 停止手势（手在肩膀高度）
        if left_wrist[2] > 0.5 and left_shoulder[2] > 0.5:
            if abs(left_wrist[1] - left_shoulder[1]) < 80:
                return "stop"
        
        if right_wrist[2] > 0.5 and right_shoulder[2] > 0.5:
            if abs(right_wrist[1] - right_shoulder[1]) < 80:
                return "stop"
        
        return "neutral"


def register_person_from_camera(db_path='person_db.pkl'):
    """从摄像头注册人员"""
    import pickle
    
    # 加载现有数据库
    if os.path.exists(db_path):
        with open(db_path, 'rb') as f:
            person_db = pickle.load(f)
    else:
        person_db = {}
    
    name = input("请输入人员姓名: ").strip()
    
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("无法打开摄像头")
        return
    
    print(f"摄像头已打开，请面向摄像头，按空格键拍照注册 {name}")
    
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        
        cv2.putText(frame, f"Press SPACE to capture for {name}", 
                   (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        cv2.putText(frame, "Press Q to cancel", 
                   (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
        cv2.imshow('Register Person', frame)
        
        key = cv2.waitKey(1) & 0xFF
        if key == ord(' '):
            # 保存照片
            photo_path = f"person_{name}.jpg"
            cv2.imwrite(photo_path, frame)
            
            # 识别人脸
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            face_encodings = face_recognition.face_encodings(rgb_frame)
            
            if len(face_encodings) > 0:
                person_db[name] = face_encodings[0]
                with open(db_path, 'wb') as f:
                    pickle.dump(person_db, f)
                print(f"✓ {name} 注册成功!")
            else:
                print(f"✗ 未检测到人脸，请重试")
            break
        elif key == ord('q'):
            print("注册已取消")
            break
    
    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    import sys
    
    print("="*60)
    print("实时视频流手势识别系统")
    print("="*60)
    print("\n功能:")
    print("1. 摄像头实时识别")
    print("2. RTSP流识别")
    print("3. 视频文件识别")
    print("4. 注册人员")
    print("5. 退出")
    print("="*60)
    
    choice = input("\n请选择功能 (1-5): ").strip()
    
    if choice == '1':
        # 摄像头实时识别
        recognizer = RealtimeGestureStream(skip_frames=1)
        
        if len(recognizer.person_db) == 0:
            print("\n警告: 未检测到已注册人员")
            reg = input("是否现在注册? (y/n): ").strip().lower()
            if reg == 'y':
                register_person_from_camera()
                recognizer = RealtimeGestureStream(skip_frames=1)
        
        target = input("请输入目标人员姓名（直接回车=所有人员）: ").strip()
        target = target if target else None
        
        recognizer.stream_camera(camera_id=0, target_person=target)
    
    elif choice == '2':
        # RTSP流识别
        rtsp_url = input("请输入RTSP流地址: ").strip()
        recognizer = RealtimeGestureStream(skip_frames=1)
        
        target = input("请输入目标人员姓名（直接回车=所有人员）: ").strip()
        target = target if target else None
        
        recognizer.stream_rtsp(rtsp_url, target_person=target)
    
    elif choice == '3':
        # 视频文件识别
        video_path = input("请输入视频文件路径: ").strip()
        output_path = input("请输入输出路径（直接回车=不保存）: ").strip()
        output_path = output_path if output_path else None
        
        recognizer = RealtimeGestureStream(skip_frames=1)
        
        target = input("请输入目标人员姓名（直接回车=所有人员）: ").strip()
        target = target if target else None
        
        recognizer.stream_video_file(video_path, target_person=target, output_path=output_path)
    
    elif choice == '4':
        # 注册人员
        register_person_from_camera()
    
    elif choice == '5':
        print("再见!")
        sys.exit(0)
    
    else:
        print("无效选择")
