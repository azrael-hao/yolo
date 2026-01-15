#!/usr/bin/env python
"""
手势识别命令行工具
提供简单的命令行接口进行手势识别
"""
import argparse
import sys
import os
from gesture_recognition import PersonGestureRecognizer


def cmd_register(args):
    """注册人员命令"""
    recognizer = PersonGestureRecognizer(person_db_path=args.db)
    
    if not os.path.exists(args.image):
        print(f"错误: 图片文件不存在 - {args.image}")
        return 1
    
    if recognizer.register_person(args.name, args.image):
        recognizer.save_person_db(args.db)
        print(f"✓ 成功注册: {args.name}")
        return 0
    else:
        print(f"✗ 注册失败: {args.name}")
        return 1


def cmd_list(args):
    """列出已注册人员"""
    recognizer = PersonGestureRecognizer(person_db_path=args.db)
    
    if len(recognizer.person_db) == 0:
        print("暂无已注册人员")
        return 0
    
    print("已注册人员:")
    for i, name in enumerate(recognizer.person_db.keys(), 1):
        print(f"  {i}. {name}")
    
    return 0


def cmd_camera(args):
    """摄像头实时识别"""
    recognizer = PersonGestureRecognizer(
        person_db_path=args.db,
        gesture_model_path=args.model
    )
    
    if len(recognizer.person_db) == 0:
        print("警告: 未检测到已注册人员")
        print("请先使用 'register' 命令注册人员")
        return 1
    
    print(f"已注册人员: {list(recognizer.person_db.keys())}")
    
    target = args.person if args.person else None
    if target and target not in recognizer.person_db:
        print(f"错误: 人员 '{target}' 未注册")
        return 1
    
    print(f"\n目标人员: {target if target else '所有已注册人员'}")
    print("摄像头实时识别已启动，按 'q' 退出\n")
    
    recognizer.process_realtime(camera_id=args.camera, target_person=target)
    return 0


def cmd_video(args):
    """视频文件识别"""
    recognizer = PersonGestureRecognizer(
        person_db_path=args.db,
        gesture_model_path=args.model
    )
    
    if len(recognizer.person_db) == 0:
        print("警告: 未检测到已注册人员")
        print("请先使用 'register' 命令注册人员")
        return 1
    
    if not os.path.exists(args.input):
        print(f"错误: 视频文件不存在 - {args.input}")
        return 1
    
    print(f"已注册人员: {list(recognizer.person_db.keys())}")
    
    target = args.person if args.person else None
    if target and target not in recognizer.person_db:
        print(f"错误: 人员 '{target}' 未注册")
        return 1
    
    output = args.output if args.output else None
    
    print(f"\n输入视频: {args.input}")
    print(f"输出视频: {output if output else '不保存'}")
    print(f"目标人员: {target if target else '所有已注册人员'}\n")
    
    recognizer.process_video(args.input, output, target)
    return 0


def main():
    """主函数"""
    parser = argparse.ArgumentParser(
        description='特定人员手势识别系统 - 命令行工具',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
使用示例:
  # 注册人员
  python gesture_cli.py register 张三 photo.jpg
  
  # 列出已注册人员
  python gesture_cli.py list
  
  # 摄像头实时识别（所有已注册人员）
  python gesture_cli.py camera
  
  # 摄像头实时识别（指定人员）
  python gesture_cli.py camera --person 张三
  
  # 视频文件识别
  python gesture_cli.py video input.mp4 --output output.mp4 --person 张三

支持的手势: wave, raise_hand, point, thumbs_up, stop, neutral
        """
    )
    
    # 全局参数
    parser.add_argument('--db', default='person_db.pkl',
                       help='人脸数据库路径 (默认: person_db.pkl)')
    parser.add_argument('--model', default='yolo11n-pose.pt',
                       help='YOLO 模型路径 (默认: yolo11n-pose.pt)')
    
    # 子命令
    subparsers = parser.add_subparsers(dest='command', help='可用命令')
    
    # register 命令
    parser_register = subparsers.add_parser('register', help='注册新人员')
    parser_register.add_argument('name', help='人员姓名')
    parser_register.add_argument('image', help='人脸照片路径')
    
    # list 命令
    parser_list = subparsers.add_parser('list', help='列出已注册人员')
    
    # camera 命令
    parser_camera = subparsers.add_parser('camera', help='摄像头实时识别')
    parser_camera.add_argument('--camera', type=int, default=0,
                              help='摄像头ID (默认: 0)')
    parser_camera.add_argument('--person', help='目标人员姓名（不指定则识别所有人员）')
    
    # video 命令
    parser_video = subparsers.add_parser('video', help='视频文件识别')
    parser_video.add_argument('input', help='输入视频路径')
    parser_video.add_argument('--output', help='输出视频路径（不指定则不保存）')
    parser_video.add_argument('--person', help='目标人员姓名（不指定则识别所有人员）')
    
    # 解析参数
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return 0
    
    # 执行命令
    try:
        if args.command == 'register':
            return cmd_register(args)
        elif args.command == 'list':
            return cmd_list(args)
        elif args.command == 'camera':
            return cmd_camera(args)
        elif args.command == 'video':
            return cmd_video(args)
    except KeyboardInterrupt:
        print("\n\n用户中断")
        return 0
    except Exception as e:
        print(f"\n错误: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())
