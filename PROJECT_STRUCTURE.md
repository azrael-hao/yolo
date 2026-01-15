# 项目结构说明

## 📁 目录结构

```
yolo/
│
├── 📂 src/                          # 源代码目录
│   ├── __init__.py                  # 模块初始化文件
│   ├── realtime_gesture_stream.py   # 实时视频流处理引擎（核心模块）
│   ├── gesture_recognition.py       # 基础手势识别系统
│   ├── utils_realtime.py            # 实时处理工具函数集
│   └── advanced_gesture_ml.py       # 高级机器学习模块
│
├── 📂 tools/                        # 工具脚本目录
│   ├── realtime_quick_start.py      # 快速启动脚本（推荐入口）
│   ├── gesture_demo.py              # 交互式演示程序
│   ├── gesture_cli.py               # 命令行工具
│   ├── quick_test.py                # 系统测试脚本
│   └── benchmark_performance.py     # 性能基准测试工具
│
├── 📂 docs/                         # 文档目录
│   ├── INDEX.md                     # 文档索引（导航）
│   ├── README_REALTIME.md           # 实时系统完整指南
│   ├── REALTIME_QUICKSTART.md       # 快速开始指南
│   ├── REALTIME_PERFORMANCE.md      # 性能优化详解
│   ├── GESTURE_GUIDE.md             # 手势识别详细指南
│   └── README_GESTURE.md            # 基础系统说明
│
├── 📂 configs/                      # 配置文件目录
│   └── config_example.py            # 配置示例和说明
│
├── 📂 examples/                     # 示例代码目录
│   ├── README.md                    # 示例说明
│   └── main.py                      # 基础 YOLO 示例
│
├── 📂 tests/                        # 测试代码目录
│   ├── __init__.py                  # 测试模块初始化
│   └── test_basic.py                # 基础功能测试
│
├── 📂 models/                       # 模型文件目录
│   └── (YOLO 模型文件 *.pt)
│
├── 📂 .github/                      # GitHub 配置
│   └── workflows/
│       └── ci.yml                   # CI/CD 配置
│
├── 📄 README.md                     # 项目主页说明
├── 📄 LICENSE                       # 许可证文件
├── 📄 CONTRIBUTING.md               # 贡献指南
├── 📄 PROJECT_STRUCTURE.md          # 本文件
├── 📄 setup.py                      # 安装配置文件
├── 📄 MANIFEST.in                   # 打包配置
├── 📄 requirements.txt              # 依赖包列表
├── 📄 .gitignore                    # Git 忽略规则
└── 📄 (运行时生成的文件)
    ├── person_db.pkl                # 人脸数据库
    └── person_*.jpg                 # 注册照片
```

## 📦 核心模块说明

### src/ - 源代码

所有核心功能代码存放在此目录。

#### 主要模块

1. **realtime_gesture_stream.py** ⭐
   - 实时视频流处理引擎
   - 高性能优化版本（25-40 FPS）
   - 支持摄像头、RTSP流、视频文件
   - **推荐用于生产环境**

2. **gesture_recognition.py**
   - 基础手势识别系统
   - 功能完整，易于理解
   - **推荐用于学习和测试**

3. **utils_realtime.py**
   - FPS计数器
   - 性能监控
   - 事件日志
   - 截图管理
   - 辅助工具函数

4. **advanced_gesture_ml.py**
   - LSTM 手势分类器
   - 训练数据收集工具
   - **用于自定义手势训练**

### tools/ - 工具脚本

提供各种命令行工具和脚本。

#### 主要工具

1. **realtime_quick_start.py** ⭐
   - 一键启动脚本
   - 支持所有功能
   - **推荐的入口点**
   ```bash
   python tools/realtime_quick_start.py
   ```

2. **gesture_demo.py**
   - 交互式图形界面
   - 适合演示和测试
   ```bash
   python tools/gesture_demo.py
   ```

3. **gesture_cli.py**
   - 命令行工具
   - 适合脚本自动化
   ```bash
   python tools/gesture_cli.py list
   ```

4. **quick_test.py**
   - 系统测试
   - 依赖检查
   ```bash
   python tools/quick_test.py
   ```

5. **benchmark_performance.py**
   - 性能基准测试
   - 配置对比
   ```bash
   python tools/benchmark_performance.py
   ```

### docs/ - 文档

完整的文档系统。

#### 文档导航

- **INDEX.md** - 📚 完整索引，从这里开始
- **REALTIME_QUICKSTART.md** - 🚀 新手必读
- **README_REALTIME.md** - 📖 完整指南
- **REALTIME_PERFORMANCE.md** - ⚡ 性能优化
- **GESTURE_GUIDE.md** - 🎯 自定义开发

### configs/ - 配置

配置文件和示例。

#### 使用方法

```python
from configs.config_example import get_config

# 获取配置
config = get_config(preset_name='balanced')
```

### examples/ - 示例

各种使用示例。

### tests/ - 测试

单元测试和集成测试。

```bash
python -m pytest tests/
```

### models/ - 模型

YOLO 模型文件存放位置。

- `yolo11n-pose.pt` - Nano 模型（推荐）
- `yolo11s-pose.pt` - Small 模型
- `yolo11m-pose.pt` - Medium 模型

## 🔄 数据流

### 实时识别流程

```
视频输入 (摄像头/RTSP/文件)
    ↓
RealtimeGestureStream
    ↓
process_frame()
    ├─→ YOLO 姿态估计
    ├─→ 人脸识别（缓存）
    ├─→ 手势分类
    └─→ 时序平滑
    ↓
输出: (处理后的帧, 检测结果, FPS)
```

### 模块依赖关系

```
tools/
  └── 调用 → src/
               ├── realtime_gesture_stream
               ├── gesture_recognition
               └── utils_realtime

configs/
  └── 被使用 ← src/

examples/
  └── 示例 → src/
```

## 📝 文件命名规范

### Python 文件
- 模块文件：`snake_case.py`
- 类文件：包含主要类的文件
- 工具脚本：`verb_noun.py`（如 `quick_test.py`）

### 文档文件
- 主要文档：`UPPER_CASE.md`
- 说明文档：`README.md`
- 指南文档：`*_GUIDE.md`

### 配置文件
- 示例配置：`*_example.py`
- 实际配置：`config.py`（不提交到 git）

## 🚀 快速导航

### 我想...

- **快速开始** → `tools/realtime_quick_start.py`
- **学习使用** → `docs/REALTIME_QUICKSTART.md`
- **了解原理** → `docs/GESTURE_GUIDE.md`
- **性能优化** → `docs/REALTIME_PERFORMANCE.md`
- **查看示例** → `examples/`
- **运行测试** → `python -m pytest tests/`
- **查看完整文档** → `docs/INDEX.md`

### 开发者

- **核心代码** → `src/`
- **添加工具** → `tools/`
- **编写测试** → `tests/`
- **修改配置** → `configs/`
- **贡献代码** → `CONTRIBUTING.md`

## 📊 代码统计

- **核心模块**: 4 个
- **工具脚本**: 5 个
- **文档文件**: 8 个
- **测试文件**: 2+ 个
- **总代码行数**: ~6000 行

## 🔧 维护建议

### 添加新功能

1. 在 `src/` 中实现核心功能
2. 在 `tools/` 中添加工具脚本
3. 在 `tests/` 中添加测试
4. 在 `docs/` 中更新文档
5. 在 `examples/` 中添加示例

### 文件位置规则

- **可复用的代码** → `src/`
- **命令行工具** → `tools/`
- **使用说明** → `docs/`
- **配置参数** → `configs/`
- **示例代码** → `examples/`
- **测试代码** → `tests/`

---

**提示**: 从 `docs/INDEX.md` 开始，可以找到所有文档的导航。
