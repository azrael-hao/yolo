"""
配置文件示例
可以根据不同场景自定义配置参数
"""

# ============================================================
# 基础配置
# ============================================================

# 人脸数据库路径
PERSON_DB_PATH = 'person_db.pkl'

# YOLO模型路径
MODEL_PATH = 'yolo11n-pose.pt'

# 可选模型:
# - yolo11n-pose.pt: Nano模型（最快，推荐）
# - yolo11s-pose.pt: Small模型（平衡）
# - yolo11m-pose.pt: Medium模型（高精度）
# - yolo11l-pose.pt: Large模型（最高精度，最慢）

# ============================================================
# 性能配置
# ============================================================

# 预设配置
PERFORMANCE_PRESETS = {
    'high_accuracy': {
        'skip_frames': 0,
        'face_check_interval': 15,
        'enable_gpu': True,
        'description': '高精度模式 (15-20 FPS)'
    },
    'balanced': {
        'skip_frames': 1,
        'face_check_interval': 30,
        'enable_gpu': True,
        'description': '平衡模式 (25-30 FPS) [推荐]'
    },
    'high_performance': {
        'skip_frames': 2,
        'face_check_interval': 60,
        'enable_gpu': True,
        'description': '高性能模式 (35-40 FPS)'
    },
    'cpu_mode': {
        'skip_frames': 2,
        'face_check_interval': 60,
        'enable_gpu': False,
        'description': 'CPU模式 (8-12 FPS)'
    }
}

# 默认性能配置
DEFAULT_PRESET = 'balanced'

# ============================================================
# 摄像头配置
# ============================================================

# 默认摄像头ID
DEFAULT_CAMERA_ID = 0

# 摄像头分辨率
CAMERA_WIDTH = 640
CAMERA_HEIGHT = 480

# 摄像头FPS
CAMERA_FPS = 30

# ============================================================
# RTSP配置
# ============================================================

# RTSP重连设置
RTSP_MAX_RECONNECT = 5
RTSP_RECONNECT_DELAY = 2  # 秒

# RTSP超时设置
RTSP_TIMEOUT = 10  # 秒

# ============================================================
# 手势识别配置
# ============================================================

# 手势历史缓存长度（用于时序平滑）
GESTURE_HISTORY_LENGTH = 5

# 关键点置信度阈值
KEYPOINT_CONFIDENCE_THRESHOLD = 0.3

# YOLO检测置信度阈值
DETECTION_CONFIDENCE_THRESHOLD = 0.5

# ============================================================
# 人脸识别配置
# ============================================================

# 人脸识别容忍度（越小越严格）
FACE_RECOGNITION_TOLERANCE = 0.6

# 人脸图像缩放比例（用于加速）
FACE_IMAGE_SCALE = 0.5

# ============================================================
# 显示配置
# ============================================================

# 是否显示FPS
SHOW_FPS = True

# 是否显示关键点
SHOW_KEYPOINTS = False

# 边界框颜色 (BGR)
BBOX_COLOR_KNOWN = (0, 255, 0)    # 绿色 - 已识别人员
BBOX_COLOR_UNKNOWN = (128, 128, 128)  # 灰色 - 未识别人员

# 文字颜色 (BGR)
TEXT_COLOR = (0, 0, 0)  # 黑色

# 文字大小
TEXT_SCALE = 0.6
TEXT_THICKNESS = 2

# ============================================================
# 输出配置
# ============================================================

# 视频输出编码器
VIDEO_CODEC = 'mp4v'  # 或 'avc1', 'XVID'

# 截图保存路径
SCREENSHOT_PATH = 'screenshots/'

# 日志级别
LOG_LEVEL = 'INFO'  # DEBUG, INFO, WARNING, ERROR

# ============================================================
# 手势定义
# ============================================================

# 支持的手势列表
SUPPORTED_GESTURES = [
    'wave',           # 挥手
    'raise_hand',     # 举手
    'point',          # 指向
    'thumbs_up',      # 竖大拇指
    'stop',           # 停止
    'neutral'         # 中性
]

# 手势阈值配置
GESTURE_THRESHOLDS = {
    'wave': {
        'wrist_above_shoulder': True,
        'wrist_near_head_offset': 50,  # 像素
    },
    'raise_hand': {
        'wrist_above_nose_offset': 50,  # 像素
    },
    'point': {
        'arm_extension_distance': 150,  # 像素
    },
    'stop': {
        'wrist_shoulder_height_tolerance': 80,  # 像素
    }
}

# ============================================================
# 应用场景预设
# ============================================================

APPLICATION_SCENARIOS = {
    'meeting_room': {
        'preset': 'balanced',
        'target_person': None,  # 识别所有人
        'show_fps': False,
        'description': '会议室场景'
    },
    'security_monitoring': {
        'preset': 'high_performance',
        'target_person': None,
        'show_fps': True,
        'description': '安全监控场景'
    },
    'interactive_demo': {
        'preset': 'high_accuracy',
        'target_person': None,
        'show_fps': True,
        'description': '交互演示场景'
    },
    'video_analysis': {
        'preset': 'balanced',
        'target_person': None,
        'show_fps': False,
        'description': '视频分析场景'
    }
}

# ============================================================
# 高级配置
# ============================================================

# 是否启用多线程处理
ENABLE_MULTITHREADING = False

# 处理队列大小
PROCESSING_QUEUE_SIZE = 2

# 是否启用性能监控
ENABLE_PERFORMANCE_MONITORING = True

# 性能统计窗口大小
PERFORMANCE_WINDOW_SIZE = 30

# ============================================================
# 调试配置
# ============================================================

# 是否启用调试模式
DEBUG_MODE = False

# 是否保存调试帧
SAVE_DEBUG_FRAMES = False

# 调试帧保存路径
DEBUG_FRAMES_PATH = 'debug_frames/'

# 是否打印详细日志
VERBOSE_LOGGING = False


# ============================================================
# 配置加载函数
# ============================================================

def get_config(preset_name=None, scenario_name=None):
    """
    获取配置
    
    Args:
        preset_name: 性能预设名称
        scenario_name: 应用场景名称
        
    Returns:
        配置字典
    """
    config = {
        'person_db_path': PERSON_DB_PATH,
        'model_path': MODEL_PATH,
        'camera_id': DEFAULT_CAMERA_ID,
        'camera_width': CAMERA_WIDTH,
        'camera_height': CAMERA_HEIGHT,
        'camera_fps': CAMERA_FPS,
        'show_fps': SHOW_FPS,
    }
    
    # 应用性能预设
    if preset_name and preset_name in PERFORMANCE_PRESETS:
        config.update(PERFORMANCE_PRESETS[preset_name])
    elif DEFAULT_PRESET in PERFORMANCE_PRESETS:
        config.update(PERFORMANCE_PRESETS[DEFAULT_PRESET])
    
    # 应用场景预设
    if scenario_name and scenario_name in APPLICATION_SCENARIOS:
        scenario = APPLICATION_SCENARIOS[scenario_name]
        if 'preset' in scenario:
            config.update(PERFORMANCE_PRESETS[scenario['preset']])
        config['target_person'] = scenario.get('target_person')
        config['show_fps'] = scenario.get('show_fps', SHOW_FPS)
    
    return config


def print_config(config):
    """打印配置信息"""
    print("="*60)
    print("当前配置")
    print("="*60)
    for key, value in config.items():
        print(f"{key:30} : {value}")
    print("="*60)


if __name__ == "__main__":
    # 示例：获取并打印不同配置
    
    print("\n1. 默认配置:")
    config = get_config()
    print_config(config)
    
    print("\n2. 高性能配置:")
    config = get_config(preset_name='high_performance')
    print_config(config)
    
    print("\n3. 会议室场景配置:")
    config = get_config(scenario_name='meeting_room')
    print_config(config)
    
    print("\n4. 可用的性能预设:")
    for name, preset in PERFORMANCE_PRESETS.items():
        print(f"  - {name}: {preset['description']}")
    
    print("\n5. 可用的应用场景:")
    for name, scenario in APPLICATION_SCENARIOS.items():
        print(f"  - {name}: {scenario['description']}")
