#!/usr/bin/env python
"""
手势数据收集工具
用于快速收集手势图像数据
"""
import cv2
import os
import argparse
from datetime import datetime
import json


class GestureDataCollector:
    """手势数据收集器"""
    
    def __init__(self, output_dir='gesture_data', gesture_name='unknown'):
        self.output_dir = output_dir
        self.gesture_name = gesture_name
        self.image_dir = os.path.join(output_dir, 'images', gesture_name)
        self.collected_count = 0
        
        # 创建输出目录
        os.makedirs(self.image_dir, exist_ok=True)
        
        # 加载已有的计数
        self.load_count()
    
    def load_count(self):
        """加载已收集的图像数量"""
        if os.path.exists(self.image_dir):
            existing_files = [f for f in os.listdir(self.image_dir) if f.endswith('.jpg')]
            self.collected_count = len(existing_files)
    
    def collect_from_camera(self, camera_id=0, target_samples=100, interval=10):
        """
        从摄像头收集数据
        
        Args:
            camera_id: 摄像头ID
            target_samples: 目标样本数
            interval: 自动采集间隔（帧数）
        """
        cap = cv2.VideoCapture(camera_id)
        
        if not cap.isOpened():
            print(f"❌ 无法打开摄像头 {camera_id}")
            return
        
        print(f"\n{'='*60}")
        print(f"手势数据收集工具")
        print(f"{'='*60}")
        print(f"手势名称: {self.gesture_name}")
        print(f"已收集: {self.collected_count} 张")
        print(f"目标数量: {target_samples} 张")
        print(f"保存路径: {self.image_dir}")
        print(f"\n操作说明:")
        print(f"  空格键 - 手动拍照")
        print(f"  'a' - 开始/停止自动采集（每{interval}帧）")
        print(f"  'q' - 退出")
        print(f"{'='*60}\n")
        
        frame_count = 0
        auto_collect = False
        
        while self.collected_count < target_samples:
            ret, frame = cap.read()
            if not ret:
                print("❌ 无法读取摄像头画面")
                break
            
            frame_count += 1
            
            # 自动采集
            if auto_collect and frame_count % interval == 0:
                self.save_image(frame)
            
            # 绘制界面
            display_frame = frame.copy()
            
            # 状态信息
            status_text = [
                f"Gesture: {self.gesture_name}",
                f"Collected: {self.collected_count}/{target_samples}",
                f"Mode: {'AUTO' if auto_collect else 'MANUAL'}",
                f"Progress: {self.collected_count/target_samples*100:.1f}%"
            ]
            
            y_offset = 30
            for i, text in enumerate(status_text):
                color = (0, 255, 0) if auto_collect else (255, 255, 0)
                cv2.putText(display_frame, text, (10, y_offset + i*30),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)
            
            # 进度条
            bar_width = 400
            bar_height = 20
            bar_x = 10
            bar_y = display_frame.shape[0] - 40
            
            # 背景
            cv2.rectangle(display_frame, (bar_x, bar_y), 
                         (bar_x + bar_width, bar_y + bar_height),
                         (100, 100, 100), -1)
            
            # 进度
            progress = int(bar_width * self.collected_count / target_samples)
            cv2.rectangle(display_frame, (bar_x, bar_y),
                         (bar_x + progress, bar_y + bar_height),
                         (0, 255, 0), -1)
            
            # 显示
            cv2.imshow('Gesture Data Collection', display_frame)
            
            # 按键处理
            key = cv2.waitKey(1) & 0xFF
            
            if key == ord(' '):  # 空格键 - 手动拍照
                self.save_image(frame)
                
            elif key == ord('a'):  # 'a' - 切换自动模式
                auto_collect = not auto_collect
                mode = "自动采集" if auto_collect else "手动采集"
                print(f"切换到{mode}模式")
                
            elif key == ord('q'):  # 'q' - 退出
                print("\n用户退出")
                break
        
        cap.release()
        cv2.destroyAllWindows()
        
        print(f"\n{'='*60}")
        print(f"✅ 数据收集完成！")
        print(f"手势: {self.gesture_name}")
        print(f"总计: {self.collected_count} 张图像")
        print(f"路径: {self.image_dir}")
        print(f"{'='*60}\n")
    
    def save_image(self, frame):
        """保存图像"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
        filename = f"{self.gesture_name}_{timestamp}.jpg"
        filepath = os.path.join(self.image_dir, filename)
        
        cv2.imwrite(filepath, frame)
        self.collected_count += 1
        
        print(f"✓ 已保存: {filename} ({self.collected_count} 张)")
    
    def save_metadata(self):
        """保存元数据"""
        metadata = {
            'gesture_name': self.gesture_name,
            'total_images': self.collected_count,
            'collection_date': datetime.now().isoformat(),
            'image_dir': self.image_dir
        }
        
        metadata_file = os.path.join(self.output_dir, f'{self.gesture_name}_metadata.json')
        with open(metadata_file, 'w', encoding='utf-8') as f:
            json.dump(metadata, f, indent=2, ensure_ascii=False)
        
        print(f"✅ 元数据已保存: {metadata_file}")


def main():
    parser = argparse.ArgumentParser(description='手势数据收集工具')
    parser.add_argument('--gesture', type=str, required=True,
                       help='手势名称（例如: wave, thumbs_up）')
    parser.add_argument('--samples', type=int, default=100,
                       help='目标样本数量（默认: 100）')
    parser.add_argument('--output', type=str, default='gesture_data',
                       help='输出目录（默认: gesture_data）')
    parser.add_argument('--camera', type=int, default=0,
                       help='摄像头ID（默认: 0）')
    parser.add_argument('--interval', type=int, default=10,
                       help='自动采集间隔帧数（默认: 10）')
    
    args = parser.parse_args()
    
    # 创建收集器
    collector = GestureDataCollector(
        output_dir=args.output,
        gesture_name=args.gesture
    )
    
    # 开始收集
    collector.collect_from_camera(
        camera_id=args.camera,
        target_samples=args.samples,
        interval=args.interval
    )
    
    # 保存元数据
    collector.save_metadata()


if __name__ == '__main__':
    main()
