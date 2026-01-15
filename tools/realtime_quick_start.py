#!/usr/bin/env python
"""
实时手势识别 - 快速启动脚本
一键启动实时识别，无需复杂配置
"""
import argparse
import sys
from realtime_gesture_stream import RealtimeGestureStream, register_person_from_camera


def main():
    parser = argparse.ArgumentParser(
        description='实时视频流手势识别 - 快速启动',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
使用示例:
  # 摄像头实时识别（默认）
  python realtime_quick_start.py
  
  # 指定目标人员
  python realtime_quick_start.py --person 张三
  
  # 高性能模式
  python realtime_quick_start.py --fast
  
  # RTSP流识别
  python realtime_quick_start.py --rtsp rtsp://192.168.1.100:554/stream
  
  # 视频文件识别
  python realtime_quick_start.py --video input.mp4 --output output.mp4
  
  # 注册新人员
  python realtime_quick_start.py --register
  
  # CPU模式（无GPU）
  python realtime_quick_start.py --cpu

性能模式:
  --fast      高性能模式 (skip_frames=2, 35-40 FPS)
  --balanced  平衡模式 (skip_frames=1, 25-30 FPS) [默认]
  --accurate  高精度模式 (skip_frames=0, 15-20 FPS)
        """
    )
    
    # 输入源
    source_group = parser.add_mutually_exclusive_group()
    source_group.add_argument('--camera', type=int, default=0,
                             help='摄像头ID (默认: 0)')
    source_group.add_argument('--rtsp', type=str,
                             help='RTSP流地址')
    source_group.add_argument('--video', type=str,
                             help='视频文件路径')
    
    # 输出
    parser.add_argument('--output', type=str,
                       help='输出视频路径（仅用于视频文件）')
    
    # 人员
    parser.add_argument('--person', type=str,
                       help='目标人员姓名（不指定则识别所有已注册人员）')
    parser.add_argument('--register', action='store_true',
                       help='注册新人员')
    
    # 性能模式
    perf_group = parser.add_mutually_exclusive_group()
    perf_group.add_argument('--fast', action='store_true',
                           help='高性能模式 (35-40 FPS)')
    perf_group.add_argument('--balanced', action='store_true',
                           help='平衡模式 (25-30 FPS) [默认]')
    perf_group.add_argument('--accurate', action='store_true',
                           help='高精度模式 (15-20 FPS)')
    
    # 其他选项
    parser.add_argument('--cpu', action='store_true',
                       help='使用CPU模式（禁用GPU）')
    parser.add_argument('--no-window', action='store_true',
                       help='不显示窗口（仅用于视频文件）')
    parser.add_argument('--db', default='person_db.pkl',
                       help='人脸数据库路径 (默认: person_db.pkl)')
    parser.add_argument('--model', default='yolo11n-pose.pt',
                       help='YOLO模型路径 (默认: yolo11n-pose.pt)')
    
    args = parser.parse_args()
    
    # 注册人员
    if args.register:
        print("="*60)
        print("注册新人员")
        print("="*60)
        register_person_from_camera(db_path=args.db)
        return 0
    
    # 确定性能模式
    if args.fast:
        skip_frames = 2
        face_check_interval = 60
        mode_name = "高性能"
    elif args.accurate:
        skip_frames = 0
        face_check_interval = 15
        mode_name = "高精度"
    else:  # balanced (默认)
        skip_frames = 1
        face_check_interval = 30
        mode_name = "平衡"
    
    # 创建识别器
    print("="*60)
    print("实时视频流手势识别系统")
    print("="*60)
    print(f"性能模式: {mode_name}")
    print(f"跳帧设置: {skip_frames}")
    print(f"人脸识别间隔: {face_check_interval}帧")
    print(f"GPU加速: {'禁用' if args.cpu else '启用'}")
    print(f"模型: {args.model}")
    print("="*60)
    
    try:
        recognizer = RealtimeGestureStream(
            person_db_path=args.db,
            model_path=args.model,
            skip_frames=skip_frames,
            face_check_interval=face_check_interval,
            enable_gpu=not args.cpu
        )
    except Exception as e:
        print(f"\n错误: 初始化识别器失败 - {e}")
        return 1
    
    # 检查人脸数据库
    if len(recognizer.person_db) == 0:
        print("\n警告: 未检测到已注册人员")
        print("提示: 使用 --register 注册新人员")
        print("      或使用 --db 指定人脸数据库路径")
        
        choice = input("\n继续运行（仅手势检测，不识别人员）? (y/n): ").strip().lower()
        if choice != 'y':
            return 0
    else:
        print(f"\n已注册人员: {list(recognizer.person_db.keys())}")
    
    target_person = args.person
    if target_person and target_person not in recognizer.person_db:
        print(f"\n错误: 人员 '{target_person}' 未注册")
        return 1
    
    print(f"目标人员: {target_person or '所有已注册人员'}")
    print("\n启动识别...")
    print("-"*60)
    
    # 根据输入源启动识别
    try:
        if args.rtsp:
            # RTSP流
            print(f"输入源: RTSP流 ({args.rtsp})")
            recognizer.stream_rtsp(args.rtsp, target_person=target_person)
        
        elif args.video:
            # 视频文件
            print(f"输入源: 视频文件 ({args.video})")
            if args.output:
                print(f"输出: {args.output}")
            
            recognizer.stream_video_file(
                video_path=args.video,
                target_person=target_person,
                output_path=args.output,
                show_window=not args.no_window
            )
        
        else:
            # 摄像头（默认）
            print(f"输入源: 摄像头 (ID: {args.camera})")
            print("\n快捷键:")
            print("  q - 退出")
            print("  p - 暂停/继续")
            print("  s - 截图")
            print()
            
            recognizer.stream_camera(
                camera_id=args.camera,
                target_person=target_person
            )
    
    except KeyboardInterrupt:
        print("\n\n用户中断")
        return 0
    
    except Exception as e:
        print(f"\n\n错误: {e}")
        import traceback
        traceback.print_exc()
        return 1
    
    print("\n识别完成!")
    return 0


if __name__ == "__main__":
    sys.exit(main())
