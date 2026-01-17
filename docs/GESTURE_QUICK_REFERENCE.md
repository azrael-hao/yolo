# 手势识别快速参考

## 🎯 快速开始

### 运行自定义手势识别

```bash
# 基础版本（6种手势）
python run_no_face.py

# 扩展版本（12种手势）
python examples/add_custom_gesture.py

# 调试模式
python examples/add_custom_gesture.py --debug
```

---

## 📋 支持的手势列表

### 基础手势（6种）

| 手势 | 英文名 | 描述 | 如何做 |
|------|--------|------|--------|
| 挥手 | wave | 打招呼 | 手举到头旁边，高于肩膀 |
| 举手 | raise_hand | 提问/发言 | 手臂完全举起，超过头顶 |
| 指向 | point | 指示方向 | 手臂伸直向前或侧面 |
| 竖大拇指 | thumbs_up | 点赞/赞同 | 手臂弯曲，手腕与肘部同高 |
| 停止 | stop | 停止/拒绝 | 手掌向前，手腕与肩膀同高 |
| 中性 | neutral | 默认状态 | 手自然下垂 |

### 扩展手势（6种）

| 手势 | 英文名 | 描述 | 如何做 |
|------|--------|------|--------|
| 双手交叉 | cross_arms | 防御/思考 | 双手交叉在胸前 |
| 双手举起 | hands_up | 投降/惊讶 | 双手同时举过头顶 |
| 敬礼 | salute | 致敬 | 手放在额头或太阳穴旁 |
| 比心 | heart | 表达爱意 | 双手在头顶形成心形 |
| 鼓掌 | clap | 鼓励/赞赏 | 双手在胸前合拢 |
| 双手合十 | prayer | 祈祷/感谢 | 双手合十在胸前 |

---

## 🔧 添加自定义手势

### 步骤1: 创建检测函数

```python
def _is_your_gesture(self, kpts):
    """检测您的自定义手势"""
    # 获取关键点
    left_wrist = kpts[9]
    right_wrist = kpts[10]
    # ... 其他关键点
    
    # 检查置信度
    if left_wrist[2] < 0.3:
        return False
    
    # 实现您的检测逻辑
    # 例如：检查位置、距离、角度等
    
    return True  # 或 False
```

### 步骤2: 注册手势

```python
self.gesture_rules['your_gesture'] = self._is_your_gesture
```

### 步骤3: 测试

```bash
python examples/add_custom_gesture.py --debug
```

---

## 📊 关键点索引参考

```
人体17个关键点（YOLO Pose）:

头部:
  0: 鼻子 (nose)
  1: 左眼 (left_eye)
  2: 右眼 (right_eye)
  3: 左耳 (left_ear)
  4: 右耳 (right_ear)

上半身:
  5: 左肩 (left_shoulder)    ⭐ 常用
  6: 右肩 (right_shoulder)   ⭐ 常用
  7: 左肘 (left_elbow)       ⭐ 常用
  8: 右肘 (right_elbow)      ⭐ 常用
  9: 左手腕 (left_wrist)     ⭐⭐ 核心
 10: 右手腕 (right_wrist)    ⭐⭐ 核心

下半身:
 11: 左髋 (left_hip)
 12: 右髋 (right_hip)
 13: 左膝 (left_knee)
 14: 右膝 (right_knee)
 15: 左脚踝 (left_ankle)
 16: 右脚踝 (right_ankle)
```

### 关键点数据格式

```python
keypoint = [x, y, confidence]
# x: 横坐标（像素）
# y: 纵坐标（像素，越小越靠上）
# confidence: 置信度（0-1，建议>0.3）
```

---

## 💡 常用检测模式

### 1. 位置检测

```python
# 手在头顶以上
if wrist[1] < nose[1]:
    return True

# 手在肩膀高度
if abs(wrist[1] - shoulder[1]) < 50:
    return True
```

### 2. 距离检测

```python
# 计算两点距离
dist = np.sqrt(
    (point1[0] - point2[0])**2 + 
    (point1[1] - point2[1])**2
)

# 两点接近
if dist < 100:
    return True
```

### 3. 双手检测

```python
# 双手都满足条件
left_ok = check_left_hand(kpts)
right_ok = check_right_hand(kpts)

if left_ok and right_ok:
    return True
```

### 4. 置信度检查

```python
# 检查关键点是否可靠
if keypoint[2] < 0.3:
    return False  # 置信度太低，不可靠
```

---

## 🎨 手势设计建议

### ✅ 好的手势特征

1. **明显的位置特征**
   - 手在特定位置（头顶、胸前、侧面）
   - 容易与其他手势区分

2. **稳定的姿态**
   - 可以保持1-2秒
   - 不需要快速移动

3. **对称或单侧**
   - 双手对称（如鼓掌）
   - 或只用一只手（如敬礼）

4. **符合直觉**
   - 自然的肢体语言
   - 容易记忆和执行

### ❌ 避免的手势特征

1. **过于细微**
   - YOLO只能检测手腕，无法识别手指细节
   - 需要手指细节请使用MediaPipe

2. **快速动态**
   - 挥动、旋转等快速动作
   - 需要时序分析

3. **相似姿态**
   - 与已有手势太接近
   - 容易误识别

---

## 🔍 调试技巧

### 使用调试模式

```bash
python examples/add_custom_gesture.py --debug
```

**调试模式显示**：
- 关键点位置坐标
- 关键点置信度
- 胸部线位置（黄色线）
- 肩膀线位置（绿色线）

### 调试输出示例

```
--- Person_1 调试信息 ---
手势: wave
肩膀线: y=245.3
胸部线: y=395.3
左手腕: y=180.5, 置信度=0.85 [✓ 胸部以上]
右手腕: y=420.1, 置信度=0.78 [✗ 胸部以下]
左肘部: 位置(150.2, 280.3), 置信度=0.92
右肘部: 位置(450.8, 290.1), 置信度=0.88
```

---

## 📞 常见问题

### Q: 手势识别不准确怎么办？

1. 确保光线充足
2. 距离摄像头1-3米
3. 上半身完整在画面中
4. 动作明显，保持1-2秒
5. 使用调试模式查看关键点置信度

### Q: 如何识别手指细节（OK、数字等）？

使用MediaPipe方案，参考 `docs/CUSTOM_GESTURE_GUIDE.md`

### Q: 如何提高识别速度？

1. 使用更小的模型（yolo11n-pose）
2. 降低输入分辨率
3. 减少手势规则数量

### Q: 如何识别动态手势（挥手动作）？

需要添加时序分析，收集多帧数据进行判断

---

## 🚀 下一步

1. **运行示例**
   ```bash
   python examples/add_custom_gesture.py
   ```

2. **添加自己的手势**
   - 编辑 `examples/add_custom_gesture.py`
   - 添加新的检测函数
   - 注册到 `gesture_rules`

3. **查看完整指南**
   - `docs/CUSTOM_GESTURE_GUIDE.md`

4. **升级模型**
   - 试试 `yolo11s-pose.pt` 提高精度

---

**祝您使用愉快！** 🎉
