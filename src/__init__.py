"""
YOLO 手势识别系统 - 核心模块
"""

__version__ = '2.0.0'
__author__ = 'azrael-hao'

# 导入不需要 face_recognition 的模块
from .utils_realtime import (
    FPSCounter,
    PerformanceMonitor,
    GestureEventLogger,
    ScreenshotManager
)

# 尝试导入需要 face_recognition 的模块
try:
    from .realtime_gesture_stream import RealtimeGestureStream
    from .gesture_recognition import PersonGestureRecognizer
    _has_face_recognition = True
except ImportError:
    RealtimeGestureStream = None
    PersonGestureRecognizer = None
    _has_face_recognition = False

# 导入无人脸识别版本
from .gesture_recognition_no_face import GestureRecognizerNoFace

__all__ = [
    'FPSCounter',
    'PerformanceMonitor',
    'GestureEventLogger',
    'ScreenshotManager',
    'GestureRecognizerNoFace',
]

if _has_face_recognition:
    __all__.extend([
        'RealtimeGestureStream',
        'PersonGestureRecognizer',
    ])
