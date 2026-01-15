# 贡献指南

感谢你对 YOLO 手势识别系统的关注！

## 🤝 如何贡献

### 报告 Bug

如果你发现了 bug，请创建一个 Issue 并包含：

1. 问题描述
2. 重现步骤
3. 预期行为
4. 实际行为
5. 系统环境（Python版本、操作系统等）
6. 错误日志（如有）

### 提出新功能

如果你有新功能建议：

1. 创建一个 Issue 标记为 `enhancement`
2. 描述功能的用途和价值
3. 提供可能的实现方案（可选）

### 提交代码

1. **Fork 仓库**

2. **创建分支**
   ```bash
   git checkout -b feature/your-feature-name
   ```

3. **编写代码**
   - 遵循现有代码风格
   - 添加必要的注释
   - 更新文档

4. **测试代码**
   ```bash
   python -m pytest tests/
   ```

5. **提交更改**
   ```bash
   git add .
   git commit -m "feat: 添加新功能描述"
   ```

6. **推送到 Fork**
   ```bash
   git push origin feature/your-feature-name
   ```

7. **创建 Pull Request**

## 📝 代码规范

### Python 代码风格

- 遵循 PEP 8 规范
- 使用 4 空格缩进
- 函数和类添加文档字符串
- 变量名使用小写下划线命名法
- 类名使用大驼峰命名法

### 提交信息规范

使用语义化提交信息：

- `feat:` 新功能
- `fix:` Bug 修复
- `docs:` 文档更新
- `style:` 代码格式调整
- `refactor:` 代码重构
- `test:` 测试相关
- `chore:` 构建/工具相关

示例：
```
feat: 添加手势录制功能
fix: 修复摄像头无法打开的问题
docs: 更新安装说明
```

## 🧪 测试

在提交 PR 前，请确保：

1. 所有测试通过
   ```bash
   python -m pytest tests/
   ```

2. 代码无 linting 错误
   ```bash
   flake8 src/ tools/
   ```

3. 手动测试主要功能

## 📚 文档

如果你的更改影响到用户使用：

1. 更新 README.md
2. 更新相关文档文件
3. 添加使用示例（如适用）

## 🎯 开发环境设置

1. **克隆仓库**
   ```bash
   git clone https://github.com/azrael-hao/yolo.git
   cd yolo
   ```

2. **创建虚拟环境**
   ```bash
   python -m venv venv
   source venv/bin/activate  # Linux/Mac
   venv\Scripts\activate     # Windows
   ```

3. **安装依赖**
   ```bash
   pip install -r requirements.txt
   pip install pytest flake8  # 开发依赖
   ```

4. **运行测试**
   ```bash
   python -m pytest tests/
   ```

## 💡 开发建议

### 添加新手势

1. 在 `src/gesture_recognition.py` 或 `src/realtime_gesture_stream.py` 中
2. 在 `GestureClassifier` 类添加检测方法
3. 更新手势列表文档
4. 添加测试用例

### 性能优化

1. 使用性能测试工具
   ```bash
   python tools/benchmark_performance.py
   ```

2. 对比优化前后的性能数据
3. 在 PR 中附上性能对比

### 添加新功能

1. 考虑向后兼容性
2. 添加配置选项
3. 编写文档
4. 添加测试

## ❓ 问题

如有任何问题，欢迎：

- 创建 Issue
- 发送邮件
- 参与讨论

## 📄 许可证

贡献代码即表示你同意将代码以 MIT 许可证开源。

感谢你的贡献！ 🎉
