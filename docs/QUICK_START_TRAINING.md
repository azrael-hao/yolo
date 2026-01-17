# 手势识别模型训练快速开始

5分钟快速上手训练您的第一个手势识别模型！

---

## 🚀 快速开始（3步完成）

### 步骤1: 收集数据（10分钟）

```bash
# 收集"挥手"手势数据（100张）
python tools/collect_gesture_data.py --gesture wave --samples 100

# 收集"举手"手势数据
python tools/collect_gesture_data.py --gesture raise_hand --samples 100

# 收集"竖大拇指"手势数据
python tools/collect_gesture_data.py --gesture thumbs_up --samples 100

# 收集"停止"手势数据
python tools/collect_gesture_data.py --gesture stop --samples 100

# 收集"指向"手势数据
python tools/collect_gesture_data.py --gesture point --samples 100
```

**操作提示**：
- 按**空格键**手动拍照
- 按**'a'键**开启自动采集模式
- 按**'q'键**退出

**采集建议**：
- 在不同光照下采集
- 尝试不同角度和距离
- 穿不同颜色的衣服
- 在不同背景下采集

---

### 步骤2: 准备数据集（1分钟）

```bash
# 将收集的数据组织成YOLO格式
python tools/prepare_dataset.py --source gesture_data --output gesture_dataset
```

这会创建以下结构：
```
gesture_dataset/
├── images/
│   ├── train/      # 70%训练集
│   ├── val/        # 15%验证集
│   └── test/       # 15%测试集
├── labels/
│   ├── train/
│   ├── val/
│   └── test/
├── data.yaml       # 配置文件
└── README.md
```

---

### 步骤3: 开始训练（2-4小时）

```bash
# 使用nano模型训练（最快）
python examples/train_gesture_yolo.py

# 或使用small模型（更高精度）
python examples/train_gesture_yolo.py --model yolo11s-pose.pt

# 或使用medium模型（高精度）
python examples/train_gesture_yolo.py --model yolo11m-pose.pt
```

**训练监控**：
```bash
# 在另一个终端打开TensorBoard
tensorboard --logdir runs/gesture

# 然后在浏览器打开: http://localhost:6006
```

---

## 📊 训练完成后

### 查看结果

训练完成后，模型保存在：
```
runs/gesture/exp/weights/
├── best.pt         # 最佳模型
└── last.pt         # 最后一轮模型
```

### 测试模型

```bash
# 在测试集上评估
python examples/evaluate_model.py --model runs/gesture/exp/weights/best.pt

# 实时测试
python examples/test_realtime.py --model runs/gesture/exp/weights/best.pt
```

---

## 🎯 完整示例（一键运行）

创建一个脚本 `quick_train.sh`:

```bash
#!/bin/bash

echo "==================================="
echo "手势识别模型训练 - 快速开始"
echo "==================================="

# 1. 收集数据
echo "\n步骤1: 收集数据..."
python tools/collect_gesture_data.py --gesture wave --samples 100
python tools/collect_gesture_data.py --gesture raise_hand --samples 100
python tools/collect_gesture_data.py --gesture thumbs_up --samples 100
python tools/collect_gesture_data.py --gesture stop --samples 100
python tools/collect_gesture_data.py --gesture point --samples 100

# 2. 准备数据集
echo "\n步骤2: 准备数据集..."
python tools/prepare_dataset.py --source gesture_data --output gesture_dataset

# 3. 开始训练
echo "\n步骤3: 开始训练..."
python examples/train_gesture_yolo.py

echo "\n==================================="
echo "✅ 训练完成！"
echo "模型保存在: runs/gesture/exp/weights/best.pt"
echo "==================================="
```

运行：
```bash
chmod +x quick_train.sh
./quick_train.sh
```

---

## ⚙️ 训练参数调整

### 基础参数

```python
# 在 train_gesture_yolo.py 中修改

# 训练轮数（更多轮数 = 更好效果，但更慢）
epochs=100          # 推荐: 50-200

# 批次大小（根据GPU显存调整）
batch=16            # 6GB显存: 8-16
                    # 12GB显存: 16-32
                    # 24GB显存: 32-64

# 图像大小（更大 = 更精确，但更慢）
imgsz=640           # 推荐: 640 或 1280

# 学习率
lr0=0.001           # 初始学习率
lrf=0.01            # 最终学习率
```

### 数据增强

```python
# 增强强度（0-1）
hsv_h=0.015         # 色调变化
hsv_s=0.7           # 饱和度变化
hsv_v=0.4           # 亮度变化
degrees=10          # 旋转角度
translate=0.1       # 平移
scale=0.5           # 缩放
fliplr=0.5          # 左右翻转概率
```

---

## 🔧 常见问题

### Q1: CUDA out of memory（显存不足）

**解决方案**：
```python
# 减小批次大小
batch=8  # 或更小

# 减小图像大小
imgsz=416  # 或 320
```

### Q2: 训练速度太慢

**解决方案**：
1. 使用更小的模型（yolo11n）
2. 减小图像大小
3. 使用更少的训练轮数
4. 使用GPU而不是CPU

### Q3: 精度不够高

**解决方案**：
1. 收集更多数据
2. 增加训练轮数
3. 使用更大的模型（yolo11m/l）
4. 调整数据增强参数
5. 确保数据标注准确

### Q4: 模型过拟合

**症状**：训练集精度高，验证集精度低

**解决方案**：
1. 增加数据增强
2. 收集更多训练数据
3. 使用更小的模型
4. 增加Dropout
5. 提前停止训练

---

## 📈 训练技巧

### 1. 渐进式训练

```bash
# 第一阶段：快速训练（50轮）
python train_gesture_yolo.py --epochs 50

# 第二阶段：精细调优（继续训练50轮）
python train_gesture_yolo.py --epochs 50 --resume runs/gesture/exp/weights/last.pt
```

### 2. 学习率查找

```python
# 使用Ultralytics的学习率查找器
from ultralytics import YOLO

model = YOLO('yolo11n-pose.pt')
model.tune(
    data='gesture_dataset/data.yaml',
    epochs=30,
    iterations=300
)
```

### 3. 多GPU训练

```bash
# 使用2个GPU
python -m torch.distributed.run --nproc_per_node 2 train_gesture_yolo.py

# 使用4个GPU
python -m torch.distributed.run --nproc_per_node 4 train_gesture_yolo.py
```

---

## 📱 模型部署

### 导出模型

```python
from ultralytics import YOLO

model = YOLO('runs/gesture/exp/weights/best.pt')

# 导出为ONNX（通用格式）
model.export(format='onnx')

# 导出为TensorRT（NVIDIA GPU加速）
model.export(format='engine', half=True)

# 导出为TFLite（Android）
model.export(format='tflite', int8=True)

# 导出为CoreML（iOS）
model.export(format='coreml')
```

### 使用导出的模型

```python
# ONNX推理
from ultralytics import YOLO

model = YOLO('best.onnx')
results = model('image.jpg')
```

---

## 🎓 进阶学习

### 推荐资源

1. **Ultralytics文档**
   - https://docs.ultralytics.com/

2. **YOLO论文**
   - YOLOv8: https://arxiv.org/abs/2305.09972

3. **计算机视觉课程**
   - Stanford CS231n: https://cs231n.github.io/

4. **PyTorch教程**
   - https://pytorch.org/tutorials/

### 相关项目

- [MediaPipe Hands](https://google.github.io/mediapipe/solutions/hands.html)
- [OpenPose](https://github.com/CMU-Perceptual-Computing-Lab/openpose)
- [MMPose](https://github.com/open-mmlab/mmpose)

---

## 💡 最佳实践

### 数据收集

✅ **推荐做法**：
- 每类至少100张图像
- 多人参与采集
- 不同光照和背景
- 不同角度和距离
- 数据多样性

❌ **避免**：
- 数据量太少
- 只在单一环境采集
- 只有一个人的数据
- 图像模糊或遮挡

### 训练策略

✅ **推荐做法**：
- 从小模型开始
- 使用预训练权重
- 监控训练曲线
- 定期在验证集上测试
- 保存最佳模型

❌ **避免**：
- 直接用最大模型
- 从头训练
- 过度训练
- 忽略验证集表现

---

## 🎯 检查清单

训练前确认：

- [ ] 已安装CUDA和PyTorch
- [ ] 已安装Ultralytics
- [ ] 已收集足够的数据（每类100+张）
- [ ] 已准备好数据集结构
- [ ] 已创建data.yaml配置文件
- [ ] GPU显存足够（至少6GB）
- [ ] 有足够的存储空间（50GB+）

训练中监控：

- [ ] 训练损失持续下降
- [ ] 验证损失不上升
- [ ] GPU利用率高（>80%）
- [ ] 没有CUDA错误
- [ ] 定期保存检查点

训练后评估：

- [ ] 在测试集上评估
- [ ] 测试推理速度
- [ ] 可视化预测结果
- [ ] 分析错误案例
- [ ] 导出模型

---

## 🚀 开始您的训练之旅！

```bash
# 1. 收集第一个手势数据
python tools/collect_gesture_data.py --gesture wave --samples 100

# 2. 准备数据集
python tools/prepare_dataset.py

# 3. 开始训练
python examples/train_gesture_yolo.py

# 4. 测试模型
python examples/test_realtime.py --model runs/gesture/exp/weights/best.pt
```

**祝您训练顺利！** 🎉

有问题随时查看完整文档：`docs/TRAIN_GESTURE_MODEL_GUIDE.md`
