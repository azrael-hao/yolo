#!/usr/bin/env python
"""
YOLO 手势识别系统 - 快速启动入口
一键启动项目的便捷脚本
"""
import sys
import os

# 添加项目根目录到 Python 路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# 导入快速启动脚本
from tools.realtime_quick_start import main

if __name__ == "__main__":
    print("""
    ╔════════════════════════════════════════════════════════╗
    ║      YOLO 手势识别系统 v2.1                           ║
    ║      基于 YOLO11 + 人脸识别                           ║
    ╚════════════════════════════════════════════════════════╝
    """)
    
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\n\n程序已退出")
        sys.exit(0)
    except Exception as e:
        print(f"\n错误: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
