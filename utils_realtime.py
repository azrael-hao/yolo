"""
实时手势识别工具函数集
提供常用的辅助功能
"""
import cv2
import numpy as np
import time
import json
import os
from datetime import datetime
from collections import deque


class FPSCounter:
    """FPS计数器"""
    
    def __init__(self, window_size=30):
        self.timestamps = deque(maxlen=window_size)
    
    def update(self):
        """更新时间戳"""
        self.timestamps.append(time.time())
    
    def get_fps(self):
        """获取当前FPS"""
        if len(self.timestamps) < 2:
            return 0.0
        
        elapsed = self.timestamps[-1] - self.timestamps[0]
        if elapsed == 0:
            return 0.0
        
        return (len(self.timestamps) - 1) / elapsed


class PerformanceMonitor:
    """性能监控器"""
    
    def __init__(self):
        self.metrics = {
            'fps': deque(maxlen=100),
            'latency': deque(maxlen=100),
            'detection_count': deque(maxlen=100),
        }
        self.start_time = time.time()
    
    def update(self, fps, latency, detection_count):
        """更新性能指标"""
        self.metrics['fps'].append(fps)
        self.metrics['latency'].append(latency)
        self.metrics['detection_count'].append(detection_count)
    
    def get_stats(self):
        """获取统计信息"""
        stats = {}
        for key, values in self.metrics.items():
            if len(values) > 0:
                stats[key] = {
                    'mean': np.mean(values),
                    'std': np.std(values),
                    'min': np.min(values),
                    'max': np.max(values)
                }
        
        stats['runtime'] = time.time() - self.start_time
        return stats
    
    def print_stats(self):
        """打印统计信息"""
        stats = self.get_stats()
        
        print("\n" + "="*60)
        print("性能统计")
        print("="*60)
        print(f"运行时间: {stats['runtime']:.2f}秒")
        
        if 'fps' in stats:
            print(f"\nFPS:")
            print(f"  平均: {stats['fps']['mean']:.2f}")
            print(f"  最小: {stats['fps']['min']:.2f}")
            print(f"  最大: {stats['fps']['max']:.2f}")
        
        if 'latency' in stats:
            print(f"\n延迟 (毫秒):")
            print(f"  平均: {stats['latency']['mean']:.2f}")
            print(f"  最小: {stats['latency']['min']:.2f}")
            print(f"  最大: {stats['latency']['max']:.2f}")
        
        if 'detection_count' in stats:
            print(f"\n检测数量:")
            print(f"  平均: {stats['detection_count']['mean']:.2f}")
        
        print("="*60)


class GestureEventLogger:
    """手势事件日志记录器"""
    
    def __init__(self, log_file='gesture_events.json'):
        self.log_file = log_file
        self.events = []
    
    def log_event(self, person, gesture, timestamp=None, metadata=None):
        """记录手势事件"""
        if timestamp is None:
            timestamp = datetime.now().isoformat()
        
        event = {
            'timestamp': timestamp,
            'person': person,
            'gesture': gesture,
            'metadata': metadata or {}
        }
        
        self.events.append(event)
    
    def save(self):
        """保存日志到文件"""
        with open(self.log_file, 'w', encoding='utf-8') as f:
            json.dump(self.events, f, indent=2, ensure_ascii=False)
        
        print(f"事件日志已保存: {self.log_file} ({len(self.events)} 个事件)")
    
    def get_summary(self):
        """获取事件摘要"""
        if len(self.events) == 0:
            return {}
        
        summary = {
            'total_events': len(self.events),
            'persons': {},
            'gestures': {}
        }
        
        for event in self.events:
            person = event['person']
            gesture = event['gesture']
            
            if person not in summary['persons']:
                summary['persons'][person] = 0
            summary['persons'][person] += 1
            
            if gesture not in summary['gestures']:
                summary['gestures'][gesture] = 0
            summary['gestures'][gesture] += 1
        
        return summary
    
    def print_summary(self):
        """打印事件摘要"""
        summary = self.get_summary()
        
        print("\n" + "="*60)
        print("手势事件摘要")
        print("="*60)
        print(f"总事件数: {summary.get('total_events', 0)}")
        
        print("\n按人员统计:")
        for person, count in summary.get('persons', {}).items():
            print(f"  {person}: {count}")
        
        print("\n按手势统计:")
        for gesture, count in summary.get('gestures', {}).items():
            print(f"  {gesture}: {count}")
        
        print("="*60)


class VideoWriter:
    """视频写入器封装"""
    
    def __init__(self, output_path, fps, width, height, codec='mp4v'):
        self.output_path = output_path
        self.fps = fps
        self.width = width
        self.height = height
        self.codec = codec
        
        fourcc = cv2.VideoWriter_fourcc(*codec)
        self.writer = cv2.VideoWriter(output_path, fourcc, fps, (width, height))
        
        if not self.writer.isOpened():
            raise RuntimeError(f"无法创建视频写入器: {output_path}")
    
    def write(self, frame):
        """写入一帧"""
        if frame.shape[1] != self.width or frame.shape[0] != self.height:
            frame = cv2.resize(frame, (self.width, self.height))
        
        self.writer.write(frame)
    
    def release(self):
        """释放资源"""
        self.writer.release()


class ScreenshotManager:
    """截图管理器"""
    
    def __init__(self, output_dir='screenshots'):
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
    
    def save(self, frame, prefix='screenshot'):
        """保存截图"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{prefix}_{timestamp}.jpg"
        filepath = os.path.join(self.output_dir, filename)
        
        cv2.imwrite(filepath, frame)
        print(f"截图已保存: {filepath}")
        
        return filepath


def draw_text_with_background(frame, text, position, font_scale=0.6, 
                              thickness=2, text_color=(0, 0, 0), 
                              bg_color=(0, 255, 0), padding=5):
    """
    绘制带背景的文字
    
    Args:
        frame: 图像帧
        text: 文字内容
        position: 位置 (x, y)
        font_scale: 字体大小
        thickness: 字体粗细
        text_color: 文字颜色 (BGR)
        bg_color: 背景颜色 (BGR)
        padding: 内边距
    """
    x, y = position
    
    # 获取文字大小
    (text_width, text_height), baseline = cv2.getTextSize(
        text, cv2.FONT_HERSHEY_SIMPLEX, font_scale, thickness
    )
    
    # 绘制背景矩形
    cv2.rectangle(
        frame,
        (x - padding, y - text_height - padding),
        (x + text_width + padding, y + baseline + padding),
        bg_color,
        -1
    )
    
    # 绘制文字
    cv2.putText(
        frame,
        text,
        (x, y),
        cv2.FONT_HERSHEY_SIMPLEX,
        font_scale,
        text_color,
        thickness
    )


def draw_fps(frame, fps, position=(10, 30)):
    """绘制FPS"""
    draw_text_with_background(
        frame,
        f"FPS: {fps:.1f}",
        position,
        font_scale=0.8,
        bg_color=(0, 255, 0)
    )


def draw_detection_info(frame, detections, position=(10, 60)):
    """绘制检测信息"""
    x, y = position
    
    for i, det in enumerate(detections):
        person = det.get('person', 'Unknown')
        gesture = det.get('gesture', 'unknown')
        
        text = f"{i+1}. {person}: {gesture}"
        draw_text_with_background(
            frame,
            text,
            (x, y + i * 30),
            font_scale=0.6,
            bg_color=(255, 200, 0)
        )


def check_system_requirements():
    """检查系统要求"""
    print("="*60)
    print("系统要求检查")
    print("="*60)
    
    # 检查Python版本
    import sys
    python_version = sys.version_info
    print(f"Python版本: {python_version.major}.{python_version.minor}.{python_version.micro}")
    
    if python_version < (3, 8):
        print("  ⚠️  警告: 建议使用Python 3.8或更高版本")
    else:
        print("  ✓ Python版本符合要求")
    
    # 检查GPU
    try:
        import torch
        has_cuda = torch.cuda.is_available()
        
        if has_cuda:
            gpu_name = torch.cuda.get_device_name(0)
            print(f"\nGPU: {gpu_name}")
            print("  ✓ 检测到CUDA GPU")
        else:
            print("\nGPU: 未检测到")
            print("  ⚠️  建议使用GPU以获得更好性能")
    except ImportError:
        print("\nGPU: 无法检测（PyTorch未安装）")
    
    # 检查摄像头
    print("\n摄像头:")
    cap = cv2.VideoCapture(0)
    if cap.isOpened():
        ret, frame = cap.read()
        if ret:
            h, w = frame.shape[:2]
            print(f"  ✓ 检测到摄像头 (分辨率: {w}x{h})")
        else:
            print("  ⚠️  摄像头打开但无法读取画面")
        cap.release()
    else:
        print("  ✗ 未检测到摄像头")
    
    # 检查依赖包
    print("\n依赖包:")
    required_packages = [
        'ultralytics',
        'cv2',
        'numpy',
        'face_recognition'
    ]
    
    for package in required_packages:
        try:
            if package == 'cv2':
                import cv2
                version = cv2.__version__
            else:
                mod = __import__(package)
                version = getattr(mod, '__version__', 'unknown')
            
            print(f"  ✓ {package} ({version})")
        except ImportError:
            print(f"  ✗ {package} (未安装)")
    
    print("="*60)


def create_video_grid(frames, grid_size=None):
    """
    创建视频网格（用于多路视频显示）
    
    Args:
        frames: 帧列表
        grid_size: 网格大小 (rows, cols)，None表示自动计算
        
    Returns:
        网格图像
    """
    if len(frames) == 0:
        return None
    
    # 自动计算网格大小
    if grid_size is None:
        n = len(frames)
        cols = int(np.ceil(np.sqrt(n)))
        rows = int(np.ceil(n / cols))
        grid_size = (rows, cols)
    
    rows, cols = grid_size
    
    # 获取单个帧的大小
    h, w = frames[0].shape[:2]
    
    # 创建空白网格
    grid = np.zeros((h * rows, w * cols, 3), dtype=np.uint8)
    
    # 填充帧
    for i, frame in enumerate(frames):
        if i >= rows * cols:
            break
        
        row = i // cols
        col = i % cols
        
        # 调整帧大小（如果需要）
        if frame.shape[:2] != (h, w):
            frame = cv2.resize(frame, (w, h))
        
        grid[row*h:(row+1)*h, col*w:(col+1)*w] = frame
    
    return grid


def calculate_angle(p1, p2, p3):
    """
    计算三点之间的角度
    
    Args:
        p1, p2, p3: 点坐标 [x, y]
        
    Returns:
        角度（度）
    """
    v1 = np.array(p1) - np.array(p2)
    v2 = np.array(p3) - np.array(p2)
    
    cos_angle = np.dot(v1, v2) / (np.linalg.norm(v1) * np.linalg.norm(v2) + 1e-6)
    angle = np.arccos(np.clip(cos_angle, -1.0, 1.0))
    
    return np.degrees(angle)


def calculate_distance(p1, p2):
    """计算两点之间的距离"""
    return np.sqrt((p1[0] - p2[0])**2 + (p1[1] - p2[1])**2)


def smooth_keypoints(keypoints_history, window_size=3):
    """
    平滑关键点序列
    
    Args:
        keypoints_history: 关键点历史 (list of keypoints)
        window_size: 平滑窗口大小
        
    Returns:
        平滑后的关键点
    """
    if len(keypoints_history) < window_size:
        return keypoints_history[-1] if keypoints_history else None
    
    recent = keypoints_history[-window_size:]
    return np.mean(recent, axis=0)


if __name__ == "__main__":
    # 测试工具函数
    print("实时手势识别工具函数测试\n")
    
    # 测试FPS计数器
    print("1. FPS计数器测试:")
    fps_counter = FPSCounter()
    for _ in range(10):
        time.sleep(0.03)
        fps_counter.update()
    print(f"   FPS: {fps_counter.get_fps():.2f}")
    
    # 测试性能监控器
    print("\n2. 性能监控器测试:")
    monitor = PerformanceMonitor()
    for _ in range(5):
        monitor.update(fps=30.0, latency=33.0, detection_count=2)
    monitor.print_stats()
    
    # 测试系统要求检查
    print("\n3. 系统要求检查:")
    check_system_requirements()
    
    print("\n所有测试完成!")
