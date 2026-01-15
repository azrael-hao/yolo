"""
性能基准测试脚本
测试不同配置下的识别性能
"""
import time
import numpy as np
from realtime_gesture_stream import RealtimeGestureStream
import cv2
import sys


def benchmark_config(config_name, skip_frames, face_check_interval, enable_gpu, duration=30):
    """
    测试特定配置的性能
    
    Args:
        config_name: 配置名称
        skip_frames: 跳帧数
        face_check_interval: 人脸识别间隔
        enable_gpu: 是否使用GPU
        duration: 测试时长（秒）
    """
    print(f"\n{'='*60}")
    print(f"测试配置: {config_name}")
    print(f"{'='*60}")
    print(f"跳帧: {skip_frames}")
    print(f"人脸识别间隔: {face_check_interval}")
    print(f"GPU: {'启用' if enable_gpu else '禁用'}")
    print(f"测试时长: {duration}秒")
    print("-"*60)
    
    # 创建识别器
    try:
        recognizer = RealtimeGestureStream(
            skip_frames=skip_frames,
            face_check_interval=face_check_interval,
            enable_gpu=enable_gpu
        )
    except Exception as e:
        print(f"错误: 初始化失败 - {e}")
        return None
    
    # 打开摄像头
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("错误: 无法打开摄像头")
        return None
    
    # 设置分辨率
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    
    # 统计数据
    fps_list = []
    latency_list = []
    frame_count = 0
    detection_count = 0
    
    start_time = time.time()
    
    print("开始测试...")
    
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        
        # 测量处理时间
        frame_start = time.time()
        
        processed_frame, detections, fps = recognizer.process_frame(frame, show_fps=False)
        
        frame_end = time.time()
        latency = (frame_end - frame_start) * 1000  # 毫秒
        
        frame_count += 1
        if detections:
            detection_count += len(detections)
        
        if fps > 0:
            fps_list.append(fps)
        latency_list.append(latency)
        
        # 显示进度
        elapsed = time.time() - start_time
        print(f"\r进度: {elapsed:.1f}/{duration}s | FPS: {fps:.1f} | 延迟: {latency:.1f}ms", end='')
        
        # 检查是否达到测试时长
        if elapsed >= duration:
            break
        
        # 显示窗口（可选）
        cv2.imshow('Benchmark', processed_frame)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
    
    cap.release()
    cv2.destroyAllWindows()
    
    # 计算统计数据
    total_time = time.time() - start_time
    
    if len(fps_list) == 0 or len(latency_list) == 0:
        print("\n错误: 未收集到性能数据")
        return None
    
    results = {
        'config_name': config_name,
        'skip_frames': skip_frames,
        'face_check_interval': face_check_interval,
        'enable_gpu': enable_gpu,
        'total_frames': frame_count,
        'total_time': total_time,
        'avg_fps': np.mean(fps_list),
        'min_fps': np.min(fps_list),
        'max_fps': np.max(fps_list),
        'std_fps': np.std(fps_list),
        'avg_latency': np.mean(latency_list),
        'min_latency': np.min(latency_list),
        'max_latency': np.max(latency_list),
        'std_latency': np.std(latency_list),
        'detection_count': detection_count
    }
    
    # 打印结果
    print(f"\n\n{'='*60}")
    print(f"测试结果: {config_name}")
    print(f"{'='*60}")
    print(f"总帧数: {frame_count}")
    print(f"总时长: {total_time:.2f}秒")
    print(f"检测次数: {detection_count}")
    print(f"\nFPS统计:")
    print(f"  平均: {results['avg_fps']:.2f}")
    print(f"  最小: {results['min_fps']:.2f}")
    print(f"  最大: {results['max_fps']:.2f}")
    print(f"  标准差: {results['std_fps']:.2f}")
    print(f"\n延迟统计 (毫秒):")
    print(f"  平均: {results['avg_latency']:.2f}")
    print(f"  最小: {results['min_latency']:.2f}")
    print(f"  最大: {results['max_latency']:.2f}")
    print(f"  标准差: {results['std_latency']:.2f}")
    
    return results


def run_full_benchmark(duration=30):
    """运行完整的性能基准测试"""
    print("="*60)
    print("实时手势识别 - 性能基准测试")
    print("="*60)
    print(f"\n每个配置将测试 {duration} 秒")
    print("请确保摄像头已连接并正常工作")
    
    input("\n按回车键开始测试...")
    
    # 测试配置列表
    configs = [
        ("高精度模式 (GPU)", 0, 15, True),
        ("平衡模式 (GPU)", 1, 30, True),
        ("高性能模式 (GPU)", 2, 60, True),
        ("平衡模式 (CPU)", 1, 30, False),
    ]
    
    all_results = []
    
    for i, (name, skip, face_interval, gpu) in enumerate(configs, 1):
        print(f"\n\n{'#'*60}")
        print(f"测试 {i}/{len(configs)}")
        print(f"{'#'*60}")
        
        result = benchmark_config(name, skip, face_interval, gpu, duration)
        
        if result:
            all_results.append(result)
        
        if i < len(configs):
            print("\n等待 3 秒后开始下一个测试...")
            time.sleep(3)
    
    # 生成对比报告
    print("\n\n" + "="*60)
    print("性能对比报告")
    print("="*60)
    
    if len(all_results) == 0:
        print("未收集到测试数据")
        return
    
    # 表头
    print(f"\n{'配置':<20} {'平均FPS':<12} {'平均延迟(ms)':<15} {'GPU':<8}")
    print("-"*60)
    
    # 数据行
    for result in all_results:
        print(f"{result['config_name']:<20} "
              f"{result['avg_fps']:<12.2f} "
              f"{result['avg_latency']:<15.2f} "
              f"{'是' if result['enable_gpu'] else '否':<8}")
    
    # 找出最佳配置
    print("\n" + "="*60)
    print("推荐配置")
    print("="*60)
    
    best_fps = max(all_results, key=lambda x: x['avg_fps'])
    best_latency = min(all_results, key=lambda x: x['avg_latency'])
    
    print(f"\n最高FPS: {best_fps['config_name']}")
    print(f"  平均FPS: {best_fps['avg_fps']:.2f}")
    print(f"  平均延迟: {best_fps['avg_latency']:.2f}ms")
    
    print(f"\n最低延迟: {best_latency['config_name']}")
    print(f"  平均FPS: {best_latency['avg_fps']:.2f}")
    print(f"  平均延迟: {best_latency['avg_latency']:.2f}ms")
    
    # 保存结果
    import json
    timestamp = time.strftime("%Y%m%d_%H%M%S")
    filename = f"benchmark_results_{timestamp}.json"
    
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(all_results, f, indent=2, ensure_ascii=False)
    
    print(f"\n测试结果已保存到: {filename}")


def quick_test(duration=10):
    """快速测试当前配置"""
    print("="*60)
    print("快速性能测试")
    print("="*60)
    
    # 检测GPU
    try:
        import torch
        has_gpu = torch.cuda.is_available()
        if has_gpu:
            print(f"检测到GPU: {torch.cuda.get_device_name(0)}")
        else:
            print("未检测到GPU，将使用CPU模式")
    except:
        has_gpu = False
        print("未安装PyTorch或未检测到GPU")
    
    # 使用推荐配置
    config_name = "推荐配置 (平衡模式)"
    skip_frames = 1
    face_check_interval = 30
    
    benchmark_config(config_name, skip_frames, face_check_interval, has_gpu, duration)


if __name__ == "__main__":
    print("""
    ╔════════════════════════════════════════════════════════╗
    ║      实时手势识别 - 性能基准测试工具                  ║
    ╚════════════════════════════════════════════════════════╝
    
    选项:
    1. 快速测试 (10秒)
    2. 完整基准测试 (每个配置30秒)
    3. 自定义测试
    4. 退出
    """)
    
    choice = input("请选择 (1-4): ").strip()
    
    if choice == '1':
        quick_test(duration=10)
    
    elif choice == '2':
        duration = input("每个配置测试时长（秒，默认30）: ").strip()
        duration = int(duration) if duration else 30
        run_full_benchmark(duration=duration)
    
    elif choice == '3':
        print("\n自定义测试配置:")
        config_name = input("配置名称: ").strip() or "自定义配置"
        skip_frames = int(input("跳帧数 (0-3): ").strip() or "1")
        face_check_interval = int(input("人脸识别间隔 (帧数): ").strip() or "30")
        enable_gpu = input("启用GPU? (y/n): ").strip().lower() == 'y'
        duration = int(input("测试时长 (秒): ").strip() or "30")
        
        benchmark_config(config_name, skip_frames, face_check_interval, enable_gpu, duration)
    
    elif choice == '4':
        print("退出")
        sys.exit(0)
    
    else:
        print("无效选择")
