# PTY 终端测试指南

## 安装依赖

在运行测试之前，请先安装新的依赖包：

```bash
pip install pywinpty pyte
```

或者在项目根目录运行：

```bash
pip install -r requirements.txt
```

## 测试步骤

### 1. 启动应用

```bash
python main.py
```

### 2. 测试基本命令

在终端中输入以下命令测试基本功能：

- `dir` - 列出当前目录内容
- `echo "Hello World"` - 输出文本
- `cd ..` - 切换到上级目录
- `pwd` - 显示当前目录（需要在 PowerShell 或 Git Bash 中）

### 3. 测试 ANSI 颜色

测试颜色渲染：

```bash
# Windows CMD
echo [32mGreen Text[0m
echo [31mRed Text[0m
echo [34mBlue Text[0m

# 或者使用 PowerShell
Write-Host "Green Text" -ForegroundColor Green
Write-Host "Red Text" -ForegroundColor Red
Write-Host "Blue Text" -ForegroundColor Blue
```

### 4. 测试交互式命令

测试交互式命令（这是 PTY 的核心功能）：

#### Python 交互模式

```bash
python -i
```

然后输入：

```python
print("Hello from PTY!")
2 + 2
exit()
```

#### Node.js REPL

```bash
node
```

然后输入：

```javascript
console.log("Hello from PTY!");
Math.sqrt(16)
.exit
```

#### IPython（如果已安装）

```bash
ipython
```

### 5. 测试特殊键

测试特殊键处理：

- `Ctrl+C` - 中断当前命令
- `Ctrl+D` - 发送 EOF（退出 Python REPL）
- `Ctrl+L` - 清屏（如果支持）

### 6. 测试 Vim（如果已安装）

```bash
vim
```

然后：

- 按 `i` 进入插入模式
- 输入一些文本
- 按 `Esc` 退出插入模式
- 输入 `:q!` 退出 Vim（不保存）

### 7. 测试复杂应用程序

如果安装了其他终端应用程序，可以测试：

```bash
# htop（需要安装）
htop

# tmux（如果已安装）
tmux

# git log（测试分页）
git log
```

## 预期结果

### 成功的迹象

1. ✅ 命令正常执行
2. ✅ 输出正确显示（包括换行、制表符等）
3. ✅ ANSI 颜色正确渲染
4. ✅ 交互式命令可以正常输入输出
5. ✅ 光标位置正确
6. ✅ 特殊键（Ctrl+C, Ctrl+D）正常工作
7. ✅ 应用程序（如 Python REPL、vim）界面正常

### 可能的问题

#### 问题 1: pywinpty 未安装

**错误信息**: `ModuleNotFoundError: No module named 'winpty'`

**解决方案**:
```bash
pip install pywinpty
```

#### 问题 2: 字符渲染不正确

**症状**: 字符重叠或位置偏移

**解决方案**: 检查 `ANSITerminalView` 中的 `char_width` 和 `char_height` 常量，根据字体大小调整。

#### 问题 3: 颜色不正确

**症状**: 颜色未显示或显示错误

**解决方案**: 检查 `ANSIParser` 中的颜色映射表，确保颜色代码正确。

#### 问题 4: PTY 进程未启动

**症状**: 输入命令后无响应

**解决方案**:
1. 检查 shell 命令是否正确（cmd.exe 或 powershell.exe）
2. 检查 PTY 进程是否存活：`print(self.pty_controller.is_alive())`

## 调试技巧

### 启用详细日志

在代码中添加 print 语句来跟踪执行流程：

```python
# 在 TerminalController._on_pty_output 中
print(f"[DEBUG] PTY Output: {data[:50]}...")

# 在 ANSITerminalView.feed_ansi 中
print(f"[DEBUG] Feeding {len(data)} bytes to ANSI parser")
```

### 检查 PTY 状态

```python
# 检查 PTY 是否存活
print(f"PTY Alive: {self.terminal_controller.is_pty_alive()}")

# 获取 PTY 大小
cols, rows = self.terminal_controller.terminal_view.ansi_parser.get_size()
print(f"PTY Size: {cols}x{rows}")
```

## 已知限制

1. **性能**: Canvas 渲染可能比 Text widget 慢，尤其是大量字符时
2. **字体**: 需要等宽字体（如 Consolas）
3. **滚动**: 当前实现不支持滚动历史记录
4. **选择**: 不支持文本选择和复制

## 未来改进

1. 使用 Text widget 替代 Canvas 以获得更好的性能和功能
2. 添加滚动历史记录支持
3. 实现文本选择和复制
4. 添加自动补全功能
5. 支持多个终端标签页

## 反馈

如果遇到问题或有改进建议，请：

1. 记录错误信息和复现步骤
2. 截图显示问题
3. 提供系统信息（Windows 版本、Python 版本）
