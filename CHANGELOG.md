# 更新日志

所有重要的项目更改都会记录在此文件中。

格式基于 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.0.0/)，
版本号遵循 [语义化版本](https://semver.org/lang/zh-CN/)。

## [2.1.0] - 2026-01-15

### 🗂️ 重构
- 重新组织项目结构，采用标准 Python 项目布局
- 创建 `src/` 目录存放核心代码
- 创建 `tools/` 目录存放工具脚本
- 创建 `docs/` 目录集中管理文档
- 创建 `configs/` 目录存放配置文件
- 创建 `examples/` 目录存放示例代码
- 创建 `tests/` 目录存放测试代码

### ✨ 新增
- 添加 `setup.py` 安装配置文件
- 添加 `LICENSE` (MIT) 许可证
- 添加 `CONTRIBUTING.md` 贡献指南
- 添加 `PROJECT_STRUCTURE.md` 项目结构说明
- 添加 `MANIFEST.in` 打包配置
- 添加 GitHub Actions CI/CD 配置
- 添加基础测试用例 `tests/test_basic.py`
- 添加 `src/__init__.py` 模块初始化
- 添加 `examples/README.md` 示例说明

### 📚 文档
- 所有文档移至 `docs/` 目录
- 更新 README.md 反映新的项目结构
- 更新所有文档中的路径引用

### 🔧 改进
- 统一依赖文件命名为 `requirements.txt`
- 改进 `.gitignore` 规则
- 添加命令行入口点配置

### 📁 文件移动
- `*.py` → `src/` (核心模块)
- `*_cli.py`, `*_test.py` → `tools/` (工具脚本)
- `*.md` → `docs/` (文档)
- `config_*.py` → `configs/` (配置)
- `main.py` → `examples/` (示例)

## [2.0.0] - 2026-01-15

### ✨ 新增
- 实时视频流处理引擎 (`realtime_gesture_stream.py`)
- 性能优化：跳帧、缓存、GPU加速
- RTSP 视频流支持
- 多种性能模式（高精度/平衡/高性能）
- 快速启动脚本 (`realtime_quick_start.py`)
- 性能基准测试工具 (`benchmark_performance.py`)
- 实时工具函数集 (`utils_realtime.py`)

### 📚 文档
- 添加 `INDEX.md` 完整索引
- 添加 `REALTIME_QUICKSTART.md` 快速开始指南
- 添加 `README_REALTIME.md` 实时系统完整指南
- 添加 `REALTIME_PERFORMANCE.md` 性能优化详解

### ⚡ 性能
- FPS 从 8-15 提升到 25-40
- 延迟从 65-125ms 降低到 25-45ms
- 多种优化技术组合使用

## [1.0.0] - 2026-01-14

### ✨ 新增
- 基础手势识别系统 (`gesture_recognition.py`)
- 人脸识别集成
- 摄像头和视频文件支持
- 交互式演示程序 (`gesture_demo.py`)
- 命令行工具 (`gesture_cli.py`)
- 系统测试脚本 (`quick_test.py`)
- 高级机器学习模块 (`advanced_gesture_ml.py`)

### 📚 文档
- 添加 `README_GESTURE.md` 基础系统说明
- 添加 `GESTURE_GUIDE.md` 手势识别详细指南

### 🎯 功能
- 支持 6 种基础手势识别
- 人员注册和管理
- 手势事件日志
- 自定义手势规则

---

## 版本说明

### 版本号格式
- **主版本号** (Major): 不兼容的 API 修改
- **次版本号** (Minor): 向下兼容的功能性新增
- **修订号** (Patch): 向下兼容的问题修正

### 变更类型
- **Added** - 新增功能
- **Changed** - 已有功能的变更
- **Deprecated** - 即将移除的功能
- **Removed** - 已移除的功能
- **Fixed** - 问题修复
- **Security** - 安全性修复

---

[2.1.0]: https://github.com/azrael-hao/yolo/compare/v2.0.0...v2.1.0
[2.0.0]: https://github.com/azrael-hao/yolo/compare/v1.0.0...v2.0.0
[1.0.0]: https://github.com/azrael-hao/yolo/releases/tag/v1.0.0
