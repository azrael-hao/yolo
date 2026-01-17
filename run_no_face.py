#!/usr/bin/env python
"""
YOLO 手势识别系统 - 快速启动（无人脸识别版本）
适用于无法安装 dlib 的环境
"""
import sys
import os

# 添加项目根目录到 Python 路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

if __name__ == "__main__":
    import sys
    import io
    
    # 设置 UTF-8 输出
    if sys.platform == 'win32':
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    
    print("""
    ╔════════════════════════════════════════════════════════╗
    ║      YOLO 手势识别系统 v2.1                           ║
    ║      无人脸识别版本                                    ║
    ╚════════════════════════════════════════════════════════╝
    
    注意: 此版本不包含人脸识别功能
    将使用跟踪ID标识不同的人 (Person_1, Person_2, ...)
    
    支持的手势 (仅识别胸部以上的手势):
      - wave (挥手)
      - raise_hand (举手)
      - point (指向)
      - thumbs_up (竖大拇指)
      - stop (停止手势)
      - neutral (中性姿态)
    
    提示: 手部必须在胸部以上才会识别手势
    使用 --debug 参数可查看胸部线位置
    
    按 'q' 键退出
    """)
    
    try:
        from src.gesture_recognition_no_face import GestureRecognizerNoFace
        
        # 检查是否开启调试模式
        debug_mode = '--debug' in sys.argv or '-d' in sys.argv
        
        if debug_mode:
            print("\n    [调试模式已开启] 将显示关键点置信度和位置信息\n")
        
        recognizer = GestureRecognizerNoFace(debug=debug_mode)
        recognizer.stream_camera(camera_id=0)
        
    except KeyboardInterrupt:
        print("\n\n程序已退出")
        sys.exit(0)
    except Exception as e:
        print(f"\n错误: {e}")
        import traceback
        traceback.print_exc()
        
        print("\n\n提示:")
        print("如需完整的人脸识别功能，请查看: DLIB_INSTALL_SOLUTION.md")
        print("推荐使用 Anaconda 安装 dlib 和 face-recognition")
        
        sys.exit(1)
