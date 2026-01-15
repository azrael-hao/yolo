"""
YOLO 手势识别系统 - 核心模块
"""

__version__ = '2.0.0'
__author__ = 'azrael-hao'

from .realtime_gesture_stream import RealtimeGestureStream
from .gesture_recognition import PersonGestureRecognizer
from .utils_realtime import (
    FPSCounter,
    PerformanceMonitor,
    GestureEventLogger,
    ScreenshotManager
)

__all__ = [
    'RealtimeGestureStream',
    'PersonGestureRecognizer',
    'FPSCounter',
    'PerformanceMonitor',
    'GestureEventLogger',
    'ScreenshotManager',
]
