#!/usr/bin/env python
"""
自定义手势添加示例
演示如何在现有系统中添加新的手势识别规则
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.gesture_recognition_no_face import GestureRecognizerNoFace, GestureClassifier
import numpy as np


class CustomGestureClassifier(GestureClassifier):
    """扩展的手势分类器 - 添加自定义手势"""
    
    def __init__(self):
        """初始化并添加自定义手势"""
        super().__init__()
        
        # 添加自定义手势
        self.gesture_rules.update({
            'cross_arms': self._is_crossing_arms,      # 双手交叉
            'hands_up': self._is_hands_up,             # 双手举起（投降）
            'salute': self._is_saluting,               # 敬礼
            'heart': self._is_heart_gesture,           # 比心
            'clap': self._is_clapping,                 # 鼓掌
            'prayer': self._is_praying,                # 双手合十
        })
    
    # ==================== 自定义手势检测函数 ====================
    
    def _is_crossing_arms(self, kpts):
        """检测双手交叉胸前"""
        left_wrist = kpts[9]
        right_wrist = kpts[10]
        left_shoulder = kpts[5]
        right_shoulder = kpts[6]
        
        # 检查置信度
        if left_wrist[2] < 0.3 or right_wrist[2] < 0.3:
            return False
        if left_shoulder[2] < 0.3 or right_shoulder[2] < 0.3:
            return False
        
        # 左手腕在右肩附近，右手腕在左肩附近
        left_to_right_shoulder = np.sqrt(
            (left_wrist[0] - right_shoulder[0])**2 + 
            (left_wrist[1] - right_shoulder[1])**2
        )
        right_to_left_shoulder = np.sqrt(
            (right_wrist[0] - left_shoulder[0])**2 + 
            (right_wrist[1] - left_shoulder[1])**2
        )
        
        # 两只手都在对侧肩膀附近（距离小于120像素）
        if left_to_right_shoulder < 120 and right_to_left_shoulder < 120:
            return True
        
        return False
    
    def _is_hands_up(self, kpts):
        """检测双手举起（投降姿势）"""
        left_wrist = kpts[9]
        right_wrist = kpts[10]
        left_elbow = kpts[7]
        right_elbow = kpts[8]
        nose = kpts[0]
        
        # 检查置信度
        if left_wrist[2] < 0.3 or right_wrist[2] < 0.3:
            return False
        if left_elbow[2] < 0.3 or right_elbow[2] < 0.3:
            return False
        if nose[2] < 0.3:
            return False
        
        # 双手都高于肘部，且都高于鼻子
        left_up = left_wrist[1] < left_elbow[1] and left_wrist[1] < nose[1] - 20
        right_up = right_wrist[1] < right_elbow[1] and right_wrist[1] < nose[1] - 20
        
        return left_up and right_up
    
    def _is_saluting(self, kpts):
        """检测敬礼姿势（手在头部侧面）"""
        left_wrist = kpts[9]
        right_wrist = kpts[10]
        nose = kpts[0]
        left_eye = kpts[1]
        right_eye = kpts[2]
        left_ear = kpts[3]
        right_ear = kpts[4]
        
        # 右手敬礼（右手腕在右眼或右耳附近）
        if right_wrist[2] > 0.3 and right_eye[2] > 0.3:
            # 计算到眼睛的距离
            dist_eye = np.sqrt(
                (right_wrist[0] - right_eye[0])**2 + 
                (right_wrist[1] - right_eye[1])**2
            )
            # 计算到耳朵的距离
            dist_ear = np.sqrt(
                (right_wrist[0] - right_ear[0])**2 + 
                (right_wrist[1] - right_ear[1])**2
            ) if right_ear[2] > 0.3 else 999
            
            if dist_eye < 100 or dist_ear < 100:
                return True
        
        # 左手敬礼（左手腕在左眼或左耳附近）
        if left_wrist[2] > 0.3 and left_eye[2] > 0.3:
            dist_eye = np.sqrt(
                (left_wrist[0] - left_eye[0])**2 + 
                (left_wrist[1] - left_eye[1])**2
            )
            dist_ear = np.sqrt(
                (left_wrist[0] - left_ear[0])**2 + 
                (left_wrist[1] - left_ear[1])**2
            ) if left_ear[2] > 0.3 else 999
            
            if dist_eye < 100 or dist_ear < 100:
                return True
        
        return False
    
    def _is_heart_gesture(self, kpts):
        """检测比心手势（双手在头顶形成心形）"""
        left_wrist = kpts[9]
        right_wrist = kpts[10]
        nose = kpts[0]
        
        # 检查置信度
        if left_wrist[2] < 0.3 or right_wrist[2] < 0.3 or nose[2] < 0.3:
            return False
        
        # 双手都在头顶附近或以上
        if left_wrist[1] > nose[1] + 50 or right_wrist[1] > nose[1] + 50:
            return False
        
        # 双手距离适中（形成心形的宽度）
        hands_dist = abs(left_wrist[0] - right_wrist[0])
        if 80 < hands_dist < 200:
            # 双手高度接近（在同一水平线）
            if abs(left_wrist[1] - right_wrist[1]) < 60:
                return True
        
        return False
    
    def _is_clapping(self, kpts):
        """检测鼓掌动作（双手在胸前靠近）"""
        left_wrist = kpts[9]
        right_wrist = kpts[10]
        left_shoulder = kpts[5]
        right_shoulder = kpts[6]
        
        # 检查置信度
        if left_wrist[2] < 0.3 or right_wrist[2] < 0.3:
            return False
        if left_shoulder[2] < 0.3 or right_shoulder[2] < 0.3:
            return False
        
        # 计算双手距离
        hands_dist = np.sqrt(
            (left_wrist[0] - right_wrist[0])**2 + 
            (left_wrist[1] - right_wrist[1])**2
        )
        
        # 双手距离很近（小于80像素）
        if hands_dist < 80:
            # 双手在胸部高度
            shoulder_y = (left_shoulder[1] + right_shoulder[1]) / 2
            hands_y = (left_wrist[1] + right_wrist[1]) / 2
            
            # 手在肩膀下方但不太远（胸前区域）
            if 0 < (hands_y - shoulder_y) < 150:
                return True
        
        return False
    
    def _is_praying(self, kpts):
        """检测双手合十（祈祷姿势）"""
        left_wrist = kpts[9]
        right_wrist = kpts[10]
        nose = kpts[0]
        left_shoulder = kpts[5]
        right_shoulder = kpts[6]
        
        # 检查置信度
        if left_wrist[2] < 0.3 or right_wrist[2] < 0.3:
            return False
        if nose[2] < 0.3:
            return False
        
        # 计算双手距离
        hands_dist = np.sqrt(
            (left_wrist[0] - right_wrist[0])**2 + 
            (left_wrist[1] - right_wrist[1])**2
        )
        
        # 双手非常接近（小于50像素）
        if hands_dist < 50:
            # 手在脸部前方（鼻子附近）
            hands_y = (left_wrist[1] + right_wrist[1]) / 2
            
            # 手在鼻子下方但在肩膀上方
            if left_shoulder[2] > 0.3 and right_shoulder[2] > 0.3:
                shoulder_y = (left_shoulder[1] + right_shoulder[1]) / 2
                if nose[1] < hands_y < shoulder_y + 100:
                    return True
        
        return False


class CustomGestureRecognizer(GestureRecognizerNoFace):
    """使用自定义手势分类器的识别器"""
    
    def __init__(self, gesture_model_path='yolo11n-pose.pt', debug=False):
        """初始化识别器"""
        super().__init__(gesture_model_path, debug)
        
        # 替换为自定义手势分类器
        self.gesture_classifier = CustomGestureClassifier()
        
        print("\n✅ 已加载自定义手势分类器")
        print("支持的手势:")
        for gesture_name in self.gesture_classifier.gesture_rules.keys():
            print(f"  - {gesture_name}")
        print()


if __name__ == "__main__":
    print("="*60)
    print("自定义手势识别系统")
    print("="*60)
    print("\n支持的手势:")
    print("  基础手势:")
    print("    - wave (挥手)")
    print("    - raise_hand (举手)")
    print("    - point (指向)")
    print("    - thumbs_up (竖大拇指)")
    print("    - stop (停止)")
    print("    - neutral (中性)")
    print("\n  自定义手势:")
    print("    - cross_arms (双手交叉)")
    print("    - hands_up (双手举起/投降)")
    print("    - salute (敬礼)")
    print("    - heart (比心)")
    print("    - clap (鼓掌)")
    print("    - prayer (双手合十)")
    print("\n提示: 使用 --debug 参数查看调试信息")
    print("按 'q' 键退出\n")
    
    # 检查是否开启调试模式
    debug_mode = '--debug' in sys.argv or '-d' in sys.argv
    
    if debug_mode:
        print("[调试模式已开启]\n")
    
    try:
        recognizer = CustomGestureRecognizer(debug=debug_mode)
        recognizer.stream_camera(camera_id=0)
        
    except KeyboardInterrupt:
        print("\n\n程序已退出")
        sys.exit(0)
    except Exception as e:
        print(f"\n错误: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
