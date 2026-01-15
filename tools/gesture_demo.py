"""
手势识别系统使用示例
演示如何注册人员和进行手势识别
"""
from gesture_recognition import PersonGestureRecognizer
import cv2
import os


def demo_register_person():
    """演示：注册人员"""
    print("=" * 50)
    print("示例 1: 注册人员")
    print("=" * 50)
    
    recognizer = PersonGestureRecognizer()
    
    # 方法1: 从图片文件注册
    # recognizer.register_person("张三", "photos/zhangsan.jpg")
    # recognizer.register_person("李四", "photos/lisi.jpg")
    
    # 方法2: 从摄像头拍照注册
    print("请按照提示从摄像头拍照注册人员")
    name = input("请输入人员姓名: ")
    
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
        if key == ord(' '):  # 空格键拍照
            # 保存照片
            photo_path = f"person_{name}.jpg"
            cv2.imwrite(photo_path, frame)
            print(f"照片已保存: {photo_path}")
            
            # 注册人员
            if recognizer.register_person(name, photo_path):
                recognizer.save_person_db()
                print(f"✓ {name} 注册成功!")
            else:
                print(f"✗ {name} 注册失败，请确保照片中有清晰的人脸")
            break
        elif key == ord('q'):  # Q键取消
            print("注册已取消")
            break
    
    cap.release()
    cv2.destroyAllWindows()


def demo_realtime_recognition():
    """演示：实时手势识别"""
    print("=" * 50)
    print("示例 2: 实时手势识别")
    print("=" * 50)
    
    recognizer = PersonGestureRecognizer()
    
    # 检查是否有已注册的人员
    if len(recognizer.person_db) == 0:
        print("警告: 未检测到已注册的人员")
        print("请先运行 demo_register_person() 注册人员")
        return
    
    print(f"已注册人员: {list(recognizer.person_db.keys())}")
    
    # 询问是否指定目标人员
    target = input("请输入目标人员姓名（直接回车表示识别所有已注册人员）: ").strip()
    target_person = target if target else None
    
    print("\n支持的手势动作:")
    print("  - wave: 挥手")
    print("  - raise_hand: 举手")
    print("  - point: 指向")
    print("  - thumbs_up: 竖大拇指")
    print("  - stop: 停止手势")
    print("  - neutral: 中性姿态")
    print("\n按 'q' 键退出\n")
    
    # 开始实时识别
    recognizer.process_realtime(camera_id=0, target_person=target_person)


def demo_video_recognition():
    """演示：视频文件手势识别"""
    print("=" * 50)
    print("示例 3: 视频文件手势识别")
    print("=" * 50)
    
    recognizer = PersonGestureRecognizer()
    
    # 检查是否有已注册的人员
    if len(recognizer.person_db) == 0:
        print("警告: 未检测到已注册的人员")
        print("请先运行 demo_register_person() 注册人员")
        return
    
    print(f"已注册人员: {list(recognizer.person_db.keys())}")
    
    # 输入视频路径
    video_path = input("请输入视频文件路径: ").strip()
    
    if not os.path.exists(video_path):
        print(f"错误: 视频文件不存在 - {video_path}")
        return
    
    # 询问是否指定目标人员
    target = input("请输入目标人员姓名（直接回车表示识别所有已注册人员）: ").strip()
    target_person = target if target else None
    
    # 输出路径
    output_path = input("请输入输出视频路径（直接回车表示不保存）: ").strip()
    output_path = output_path if output_path else None
    
    print("\n开始处理视频...")
    recognizer.process_video(video_path, output_path, target_person)
    print("视频处理完成!")


def demo_custom_gesture():
    """演示：自定义手势规则"""
    print("=" * 50)
    print("示例 4: 自定义手势规则")
    print("=" * 50)
    
    print("""
    你可以通过修改 GestureClassifier 类来添加自定义手势:
    
    1. 在 gesture_rules 字典中添加新手势:
       self.gesture_rules['my_gesture'] = self._is_my_gesture
    
    2. 实现检测函数:
       def _is_my_gesture(self, kpts):
           # 根据关键点位置判断手势
           # kpts[0]: 鼻子
           # kpts[5]: 左肩, kpts[6]: 右肩
           # kpts[7]: 左肘, kpts[8]: 右肘
           # kpts[9]: 左手腕, kpts[10]: 右手腕
           # 每个关键点: [x, y, confidence]
           
           left_wrist = kpts[9]
           right_wrist = kpts[10]
           
           # 示例：检测双手交叉
           if left_wrist[2] > 0.5 and right_wrist[2] > 0.5:
               if abs(left_wrist[0] - right_wrist[0]) < 50:
                   return True
           return False
    
    3. 重新运行识别系统即可使用新手势
    """)


def main_menu():
    """主菜单"""
    while True:
        print("\n" + "=" * 50)
        print("特定人员手势识别系统 - 演示菜单")
        print("=" * 50)
        print("1. 注册人员（从摄像头拍照）")
        print("2. 实时手势识别（摄像头）")
        print("3. 视频文件手势识别")
        print("4. 查看自定义手势说明")
        print("5. 退出")
        print("=" * 50)
        
        choice = input("请选择功能 (1-5): ").strip()
        
        if choice == '1':
            demo_register_person()
        elif choice == '2':
            demo_realtime_recognition()
        elif choice == '3':
            demo_video_recognition()
        elif choice == '4':
            demo_custom_gesture()
        elif choice == '5':
            print("感谢使用，再见!")
            break
        else:
            print("无效选择，请重新输入")


if __name__ == "__main__":
    print("""
    ╔═══════════════════════════════════════════════════════╗
    ║      特定人员手势识别系统 - YOLO11 + 人脸识别        ║
    ╚═══════════════════════════════════════════════════════╝
    
    系统功能:
    ✓ 人脸识别 - 识别特定注册人员
    ✓ 手势检测 - 识别多种手势动作
    ✓ 实时处理 - 支持摄像头实时识别
    ✓ 视频处理 - 支持视频文件批量处理
    
    支持的手势:
    • wave (挥手)
    • raise_hand (举手)
    • point (指向)
    • thumbs_up (竖大拇指)
    • stop (停止手势)
    • neutral (中性姿态)
    
    """)
    
    main_menu()
