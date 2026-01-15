"""
快速测试脚本 - 验证系统是否正常工作
"""
import sys

def check_dependencies():
    """检查依赖包是否已安装"""
    print("正在检查依赖包...")
    
    required_packages = {
        'ultralytics': 'YOLO 核心库',
        'cv2': 'OpenCV',
        'face_recognition': '人脸识别',
        'numpy': 'NumPy',
    }
    
    missing_packages = []
    
    for package, description in required_packages.items():
        try:
            if package == 'cv2':
                import cv2
            else:
                __import__(package)
            print(f"✓ {description} ({package})")
        except ImportError:
            print(f"✗ {description} ({package}) - 未安装")
            missing_packages.append(package)
    
    if missing_packages:
        print("\n缺少依赖包，请运行以下命令安装:")
        print("pip install -r requirements_gesture.txt")
        return False
    
    print("\n所有依赖包已安装 ✓")
    return True


def check_yolo_model():
    """检查 YOLO 模型"""
    print("\n正在检查 YOLO 模型...")
    
    try:
        from ultralytics import YOLO
        
        # 尝试加载模型（首次会自动下载）
        print("加载 YOLO11n-Pose 模型...")
        model = YOLO('yolo11n-pose.pt')
        print("✓ YOLO 模型加载成功")
        
        # 检查模型信息
        print(f"  模型类型: {model.task}")
        print(f"  关键点数量: 17 (COCO 格式)")
        
        return True
    except Exception as e:
        print(f"✗ YOLO 模型加载失败: {e}")
        return False


def test_camera():
    """测试摄像头"""
    print("\n正在测试摄像头...")
    
    try:
        import cv2
        
        cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            print("✗ 无法打开摄像头")
            return False
        
        ret, frame = cap.read()
        if not ret:
            print("✗ 无法读取摄像头画面")
            cap.release()
            return False
        
        height, width = frame.shape[:2]
        print(f"✓ 摄像头工作正常")
        print(f"  分辨率: {width}x{height}")
        
        cap.release()
        return True
    except Exception as e:
        print(f"✗ 摄像头测试失败: {e}")
        return False


def test_pose_detection():
    """测试姿态检测"""
    print("\n正在测试姿态检测...")
    
    try:
        from ultralytics import YOLO
        import cv2
        import numpy as np
        
        # 创建测试图像（简单的人形）
        test_image = np.zeros((480, 640, 3), dtype=np.uint8)
        
        model = YOLO('yolo11n-pose.pt')
        results = model(test_image, verbose=False)
        
        print("✓ 姿态检测功能正常")
        print(f"  检测到 {len(results[0].boxes) if results[0].boxes is not None else 0} 个人")
        
        return True
    except Exception as e:
        print(f"✗ 姿态检测测试失败: {e}")
        return False


def test_face_recognition():
    """测试人脸识别"""
    print("\n正在测试人脸识别...")
    
    try:
        import face_recognition
        import numpy as np
        
        # 创建测试图像
        test_image = np.zeros((480, 640, 3), dtype=np.uint8)
        
        # 尝试检测人脸
        face_locations = face_recognition.face_locations(test_image)
        
        print("✓ 人脸识别功能正常")
        print(f"  检测到 {len(face_locations)} 个人脸")
        
        return True
    except Exception as e:
        print(f"✗ 人脸识别测试失败: {e}")
        print("  提示: Windows 用户可能需要安装 dlib-binary")
        print("  运行: pip install dlib-binary")
        return False


def quick_demo():
    """快速演示"""
    print("\n" + "="*50)
    print("快速演示 - 姿态检测（不含人脸识别）")
    print("="*50)
    
    try:
        from ultralytics import YOLO
        import cv2
        
        model = YOLO('yolo11n-pose.pt')
        cap = cv2.VideoCapture(0)
        
        if not cap.isOpened():
            print("无法打开摄像头")
            return
        
        print("\n摄像头已启动，按 'q' 退出")
        print("请在摄像头前做出各种姿势...")
        
        frame_count = 0
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            frame_count += 1
            
            # 每 3 帧检测一次（提高速度）
            if frame_count % 3 == 0:
                results = model(frame, verbose=False)
                
                # 绘制结果
                annotated_frame = results[0].plot()
                
                # 显示关键点数量
                if results[0].keypoints is not None:
                    num_persons = len(results[0].keypoints)
                    cv2.putText(annotated_frame, f"Persons: {num_persons}", 
                               (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
                
                cv2.imshow('Pose Detection Demo', annotated_frame)
            else:
                cv2.imshow('Pose Detection Demo', frame)
            
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
        
        cap.release()
        cv2.destroyAllWindows()
        print("\n演示结束")
        
    except Exception as e:
        print(f"演示失败: {e}")


def main():
    """主函数"""
    print("="*50)
    print("特定人员手势识别系统 - 快速测试")
    print("="*50)
    
    # 检查依赖
    if not check_dependencies():
        sys.exit(1)
    
    # 检查 YOLO 模型
    if not check_yolo_model():
        sys.exit(1)
    
    # 测试摄像头
    camera_ok = test_camera()
    
    # 测试姿态检测
    if not test_pose_detection():
        sys.exit(1)
    
    # 测试人脸识别
    face_ok = test_face_recognition()
    
    # 总结
    print("\n" + "="*50)
    print("测试总结")
    print("="*50)
    print(f"依赖包: ✓")
    print(f"YOLO 模型: ✓")
    print(f"摄像头: {'✓' if camera_ok else '✗'}")
    print(f"姿态检测: ✓")
    print(f"人脸识别: {'✓' if face_ok else '✗ (可选)'}")
    
    if not face_ok:
        print("\n注意: 人脸识别功能不可用")
        print("系统仍可进行姿态检测，但无法识别特定人员")
        print("如需完整功能，请安装 face_recognition:")
        print("  pip install face-recognition")
        print("  或 pip install dlib-binary (Windows)")
    
    # 询问是否运行演示
    if camera_ok:
        print("\n" + "="*50)
        choice = input("是否运行快速演示? (y/n): ").strip().lower()
        if choice == 'y':
            quick_demo()
    
    print("\n系统测试完成!")
    print("下一步:")
    print("1. 运行 'python gesture_demo.py' 使用完整功能")
    print("2. 查看 'GESTURE_GUIDE.md' 了解详细使用方法")


if __name__ == "__main__":
    main()
