# 手势识别模型训练 - 完整索引

本文档索引了所有与手势识别模型训练相关的资源和文件。

---

## 📚 文档目录

### 核心文档

| 文档 | 描述 | 适用人群 |
|------|------|---------|
| [TRAIN_GESTURE_MODEL_GUIDE.md](TRAIN_GESTURE_MODEL_GUIDE.md) | 完整训练指南 | 所有人 ⭐ |
| [QUICK_START_TRAINING.md](QUICK_START_TRAINING.md) | 快速开始教程 | 新手 ⭐⭐⭐ |
| [CUSTOM_GESTURE_GUIDE.md](CUSTOM_GESTURE_GUIDE.md) | 自定义手势指南 | 进阶用户 |
| [GESTURE_QUICK_REFERENCE.md](GESTURE_QUICK_REFERENCE.md) | 快速参考手册 | 所有人 |

### 补充文档

| 文档 | 描述 |
|------|------|
| [README_REALTIME.md](README_REALTIME.md) | 实时识别系统 |
| [DLIB_INSTALL_SOLUTION.md](DLIB_INSTALL_SOLUTION.md) | Dlib安装方案 |

---

## 🛠️ 工具脚本

### 数据收集与准备

| 脚本 | 功能 | 使用方法 |
|------|------|---------|
| `tools/collect_gesture_data.py` | 从摄像头收集手势数据 | `python tools/collect_gesture_data.py --gesture wave --samples 100` |
| `tools/prepare_dataset.py` | 组织数据集为YOLO格式 | `python tools/prepare_dataset.py --source gesture_data --output gesture_dataset` |

### 模型训练

| 脚本 | 功能 | 使用方法 |
|------|------|---------|
| `examples/train_gesture_yolo.py` | 训练YOLO手势识别模型 | `python examples/train_gesture_yolo.py --data gesture_dataset/data.yaml` |
| `examples/train_gesture_classifier.py` | 训练特征分类器 | `python examples/train_gesture_classifier.py` |

### 模型评估与测试

| 脚本 | 功能 | 使用方法 |
|------|------|---------|
| `examples/evaluate_model.py` | 评估模型性能 | `python examples/evaluate_model.py --model best.pt` |
| `examples/test_realtime.py` | 实时测试模型 | `python examples/test_realtime.py --model best.pt` |
| `examples/export_model.py` | 导出模型到其他格式 | `python examples/export_model.py --model best.pt --format onnx` |

### 应用示例

| 脚本 | 功能 | 使用方法 |
|------|------|---------|
| `run_no_face.py` | 运行无人脸识别版本 | `python run_no_face.py` |
| `examples/add_custom_gesture.py` | 运行自定义手势识别 | `python examples/add_custom_gesture.py` |

---

## 📦 项目结构

```
yolo/
├── docs/                              # 文档目录
│   ├── TRAIN_GESTURE_MODEL_GUIDE.md  # 完整训练指南 ⭐
│   ├── QUICK_START_TRAINING.md       # 快速开始 ⭐⭐⭐
│   ├── CUSTOM_GESTURE_GUIDE.md       # 自定义手势指南
│   ├── GESTURE_QUICK_REFERENCE.md    # 快速参考
│   ├── TRAINING_INDEX.md             # 本文件
│   └── ...
│
├── tools/                             # 工具脚本
│   ├── collect_gesture_data.py       # 数据收集工具 ⭐
│   ├── prepare_dataset.py            # 数据集准备工具 ⭐
│   └── ...
│
├── examples/                          # 示例脚本
│   ├── train_gesture_yolo.py         # YOLO训练脚本 ⭐
│   ├── train_gesture_classifier.py   # 分类器训练脚本
│   ├── add_custom_gesture.py         # 自定义手势示例
│   └── ...
│
├── src/                               # 源代码
│   ├── gesture_recognition_no_face.py # 手势识别（无人脸）
│   ├── realtime_gesture_stream.py    # 实时识别流
│   └── __init__.py
│
├── run_no_face.py                     # 快速运行脚本
├── requirements.txt                   # Python依赖
└── README.md                          # 项目说明
```

---

## 🚀 快速导航

### 我想...

#### 1. 快速开始训练模型
→ 阅读 [QUICK_START_TRAINING.md](QUICK_START_TRAINING.md)
→ 运行 `python tools/collect_gesture_data.py`

#### 2. 了解完整训练流程
→ 阅读 [TRAIN_GESTURE_MODEL_GUIDE.md](TRAIN_GESTURE_MODEL_GUIDE.md)

#### 3. 添加自定义手势
→ 阅读 [CUSTOM_GESTURE_GUIDE.md](CUSTOM_GESTURE_GUIDE.md)
→ 运行 `python examples/add_custom_gesture.py`

#### 4. 收集训练数据
→ 运行 `python tools/collect_gesture_data.py --gesture YOUR_GESTURE --samples 100`

#### 5. 准备数据集
→ 运行 `python tools/prepare_dataset.py --source gesture_data --output gesture_dataset`

#### 6. 开始训练
→ 运行 `python examples/train_gesture_yolo.py`

#### 7. 评估模型
→ 运行 `python examples/evaluate_model.py --model best.pt`

#### 8. 实时测试
→ 运行 `python examples/test_realtime.py --model best.pt`

#### 9. 导出模型
→ 运行 `python examples/export_model.py --model best.pt --format onnx`

---

## 📖 学习路径

### 初学者路径

1. **第1天**: 阅读 [QUICK_START_TRAINING.md](QUICK_START_TRAINING.md)
2. **第2天**: 收集数据（5个手势，每个100张）
3. **第3天**: 准备数据集并开始训练
4. **第4天**: 评估和测试模型
5. **第5天**: 部署和应用

### 进阶用户路径

1. **阅读完整指南**: [TRAIN_GESTURE_MODEL_GUIDE.md](TRAIN_GESTURE_MODEL_GUIDE.md)
2. **收集大规模数据**: 每类500+张，多人参与
3. **数据标注**: 使用专业工具标注关键点
4. **超参数调优**: 实验不同配置
5. **模型优化**: 剪枝、量化、蒸馏
6. **生产部署**: 导出并部署到实际应用

---

## 🎯 训练方案对比

| 方案 | 文档 | 脚本 | 难度 | 数据量 | 训练时间 | 精度 |
|------|------|------|------|--------|---------|------|
| **方案1: 规则识别** | [CUSTOM_GESTURE_GUIDE.md](CUSTOM_GESTURE_GUIDE.md) | `add_custom_gesture.py` | ⭐ | 0 | 0 | ⭐⭐⭐ |
| **方案2: 特征+分类器** | [CUSTOM_GESTURE_GUIDE.md](CUSTOM_GESTURE_GUIDE.md) | `train_gesture_classifier.py` | ⭐⭐ | 500 | 分钟 | ⭐⭐⭐⭐ |
| **方案3: 微调YOLO** | [TRAIN_GESTURE_MODEL_GUIDE.md](TRAIN_GESTURE_MODEL_GUIDE.md) | `train_gesture_yolo.py` | ⭐⭐⭐ | 2000 | 2-8小时 | ⭐⭐⭐⭐⭐ |

---

## 📊 数据集要求

### 最小数据集（快速验证）
- **每类**: 50-100张
- **总计**: 250-500张（5类）
- **用途**: 快速验证可行性
- **预期精度**: 60-70%

### 推荐数据集（生产使用）
- **每类**: 500-1000张
- **总计**: 2500-5000张（5类）
- **用途**: 生产环境部署
- **预期精度**: 85-95%

### 大规模数据集（研究级）
- **每类**: 2000+张
- **总计**: 10000+张（5类）
- **用途**: 学术研究、竞赛
- **预期精度**: 95%+

---

## 🔧 训练配置推荐

### 配置1: 快速训练（入门）
```python
model = 'yolo11n-pose.pt'
epochs = 50
batch = 16
imgsz = 640
```
- **时间**: 1-2小时
- **精度**: 中等
- **适合**: 快速验证

### 配置2: 平衡训练（推荐）⭐
```python
model = 'yolo11s-pose.pt'
epochs = 100
batch = 16
imgsz = 640
```
- **时间**: 3-5小时
- **精度**: 高
- **适合**: 大多数场景

### 配置3: 高精度训练（专业）
```python
model = 'yolo11m-pose.pt'
epochs = 200
batch = 32
imgsz = 1280
```
- **时间**: 10-20小时
- **精度**: 很高
- **适合**: 生产环境

---

## 💻 硬件要求

### 最低配置
- **GPU**: NVIDIA GTX 1660 (6GB)
- **CPU**: 4核
- **内存**: 16GB
- **存储**: 50GB SSD

### 推荐配置 ⭐
- **GPU**: NVIDIA RTX 3080 (10GB)
- **CPU**: 8核+
- **内存**: 32GB
- **存储**: 100GB NVMe SSD

### 专业配置
- **GPU**: NVIDIA RTX 4090 (24GB) x2
- **CPU**: 16核+
- **内存**: 64GB+
- **存储**: 500GB NVMe SSD

---

## 📞 获取帮助

### 常见问题
- 查看各文档的"常见问题"章节
- 搜索GitHub Issues

### 社区支持
- [Ultralytics Discussions](https://github.com/ultralytics/ultralytics/discussions)
- [PyTorch Forums](https://discuss.pytorch.org/)

### 相关资源
- [Ultralytics文档](https://docs.ultralytics.com/)
- [YOLO论文](https://arxiv.org/abs/2305.09972)
- [COCO数据集](https://cocodataset.org/)

---

## 🎓 推荐学习顺序

### 第1周: 基础
1. 阅读 [QUICK_START_TRAINING.md](QUICK_START_TRAINING.md)
2. 运行现有的手势识别系统
3. 收集小规模数据（5类 x 50张）
4. 完成第一次训练

### 第2周: 进阶
1. 阅读 [TRAIN_GESTURE_MODEL_GUIDE.md](TRAIN_GESTURE_MODEL_GUIDE.md)
2. 收集大规模数据（5类 x 500张）
3. 学习数据标注
4. 进行完整训练

### 第3周: 优化
1. 阅读 [CUSTOM_GESTURE_GUIDE.md](CUSTOM_GESTURE_GUIDE.md)
2. 添加自定义手势
3. 超参数调优
4. 模型优化（剪枝、量化）

### 第4周: 部署
1. 导出模型到不同格式
2. 编写推理代码
3. 性能测试和优化
4. 部署到生产环境

---

## ✅ 检查清单

### 训练前
- [ ] 已阅读相关文档
- [ ] 已安装所有依赖
- [ ] 已收集足够数据
- [ ] 已准备数据集
- [ ] 已检查GPU可用

### 训练中
- [ ] 监控训练曲线
- [ ] 定期保存检查点
- [ ] 在验证集上测试
- [ ] 记录实验参数

### 训练后
- [ ] 在测试集上评估
- [ ] 可视化结果
- [ ] 分析错误案例
- [ ] 导出模型
- [ ] 编写文档

---

## 🎯 下一步行动

1. **选择您的路径**:
   - 新手 → [QUICK_START_TRAINING.md](QUICK_START_TRAINING.md)
   - 进阶 → [TRAIN_GESTURE_MODEL_GUIDE.md](TRAIN_GESTURE_MODEL_GUIDE.md)

2. **开始收集数据**:
   ```bash
   python tools/collect_gesture_data.py --gesture wave --samples 100
   ```

3. **准备数据集**:
   ```bash
   python tools/prepare_dataset.py
   ```

4. **开始训练**:
   ```bash
   python examples/train_gesture_yolo.py
   ```

**祝您训练顺利！** 🚀

---

*最后更新: 2026-01-17*
