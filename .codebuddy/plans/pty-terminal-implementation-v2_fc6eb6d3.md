---
name: pty-terminal-implementation-v2
overview: 升级现有 Tkinter 玻璃拟态终端，集成 pywinpty 创建伪终端，使用 pyte 解析完整 ANSI 转义序列（颜色、光标移动、清屏等），支持所有交互式命令。
design:
  architecture:
    framework: html
  styleKeywords:
    - Glassmorphism
    - Dark Mode
    - Neon Accents
  fontSystem:
    fontFamily: JetBrains Mono
    heading:
      size: 18px
      weight: 500
    subheading:
      size: 14px
      weight: 400
    body:
      size: 13px
      weight: 400
  colorSystem:
    primary:
      - "#00D4FF"
      - "#7B61FF"
      - "#00FFA3"
    background:
      - "#0A0E17"
      - "#141B2D"
    text:
      - "#E0E6ED"
      - "#9AA5B1"
    functional:
      - "#FF4757"
      - "#2ED573"
      - "#FFA502"
todos:
  - id: explore-codebase
    content: 使用 [subagent:code-explorer] 分析现有代码结构
    status: completed
  - id: create-pty-backend
    content: 实现 pywinpty 伪终端后端模块
    status: completed
    dependencies:
      - explore-codebase
  - id: create-ansi-parser
    content: 实现 pyte ANSI 解析器封装
    status: completed
    dependencies:
      - create-pty-backend
  - id: create-terminal-view
    content: 重写终端视图组件支持 ANSI 渲染
    status: completed
    dependencies:
      - create-ansi-parser
  - id: create-controller
    content: 实现终端控制器协调各模块
    status: completed
    dependencies:
      - create-pty-backend
      - create-ansi-parser
      - create-terminal-view
  - id: integrate-glassmorphism
    content: 集成玻璃拟态样式到新终端组件
    status: completed
    dependencies:
      - create-terminal-view
  - id: test-interaction
    content: 测试交互式命令支持（vim、htop 等）
    status: completed
    dependencies:
      - create-controller
---

## Product Overview

升级现有的 Tkinter 玻璃拟态终端，通过集成 pywinpty 创建伪终端环境，使用 pyte 解析完整的 ANSI 转义序列，实现真正的交互式命令行体验。

## Core Features

- 使用 pywinpty 创建 Windows 伪终端，确保所有命令在真实 PTY 环境中运行
- 使用 pyte 解析完整 ANSI 转义序列（包括颜色代码、光标移动、屏幕清除、光标样式等）
- 支持所有交互式命令（如 vim、htop、python 交互模式等）
- 保持现有的玻璃拟态视觉风格
- 实时同步终端输入输出
- 支持终端尺寸调整和响应式重绘

## Tech Stack

- GUI 框架：Tkinter（Python 标准库）
- 伪终端：pywinpty（Windows PTY 支持）
- ANSI 解析：pyte（完整的 VT220 兼容终端模拟器）
- 编程语言：Python 3.7+

## Tech Architecture

### System Architecture

- 架构模式：事件驱动架构，主线程负责 UI 渲染，子线程处理 PTY I/O
- 组件关系：TerminalView（UI 组件）←→ TerminalController（控制器）←→ PTYBackend（pywinpty 后端）←→ pyte.Screen（终端状态管理）

```mermaid
graph TB
    A[用户输入] --> B[Tkinter TerminalView]
    B -->|键盘事件| C[TerminalController]
    C -->|写入| D[pywinpty.PTY]
    D -->|读取| E[pyte.Stream]
    E -->|解析| F[pyte.Screen]
    F -->|渲染指令| G[TerminalView]
    G -->|更新显示| H[用户界面]
```

### Module Division

- **PTYBackend Module**：封装 pywinpty 操作，管理伪终端生命周期、进程启动、数据读写
- **ANSIParser Module**：封装 pyte 解析器，处理 ANSI 转义序列，维护终端屏幕状态（字符、颜色、光标位置）
- **TerminalView Module**：Tkinter 界面组件，负责文本渲染、颜色映射、光标显示、滚动管理
- **TerminalController Module**：协调 PTY、解析器和视图，处理线程同步、事件循环

### Data Flow

用户输入 → TerminalController 捕获 → 写入 pywinpty → Shell 响应 → 读取输出 → pyte.Stream 解析 → 更新 pyte.Screen → TerminalView 读取 Screen 状态 → 渲染到 Tkinter Canvas

## Implementation Details

### Core Directory Structure

```
project-root/
├── src/
│   ├── terminal/
│   │   ├── pty_backend.py      # pywinpty 封装，伪终端管理
│   │   ├── ansi_parser.py      # pyte 解析器封装
│   │   ├── terminal_view.py    # Tkinter 终端视图组件
│   │   └── terminal_controller.py  # 核心控制器
│   ├── styles/
│   │   └── glassmorphism.py    # 玻璃拟态样式定义
│   └── utils/
│       └── color_mapper.py     # ANSI 颜色到 RGB 的映射
├── requirements.txt             # 新增 pywinpty, pyte 依赖
└── main.py                     # 应用入口
```

### Key Code Structures

**PTYBackend 类**：管理伪终端的创建、读写和销毁。

```python
class PTYBackend:
    def __init__(self, cols: int, rows: int):
        self.pty = pywinpty.PtyProcess.spawn(cmd, dimensions=(rows, cols))
    
    def write(self, data: str) -> None:
        self.pty.write(data)
    
    def read(self) -> str:
        return self.pty.read()
```

**ANSIParser 类**：使用 pyte 解析 ANSI 序列。

```python
class ANSIParser:
    def __init__(self, cols: int, rows: int):
        self.screen = pyte.Screen(cols, rows)
        self.stream = pyte.ByteStream(self.screen)
    
    def feed(self, data: bytes) -> None:
        self.stream.feed(data)
    
    def get_display(self) -> List[Line]:
        return self.screen.display
```

### Technical Implementation Plan

1. **集成 pywinpty 伪终端**

- 问题：需要创建真实的 Windows 伪终端环境
- 解决方案：使用 pywinPTY.PtyProcess.spawn() 启动 shell，设置合理的默认尺寸
- 技术：pywinpty 库，多线程处理 I/O

2. **ANSI 序列解析**

- 问题：需要完整解析颜色、光标、清屏等所有 ANSI 转义序列
- 解决方案：使用 pyte 的 Screen 和 Stream 组件，pyte 内置完整的 VT220 兼容性
- 技术：pyte 库，维护屏幕缓冲区状态

3. **终端渲染优化**

- 问题：Tkinter 文本组件性能有限，需要高效渲染大量字符
- 解决方案：使用 Canvas 绘制字符，实现增量渲染（只更新变化区域）
- 技术：Tkinter Canvas，颜色缓存，脏矩形算法

### Integration Points

- **PTY 后端 ↔ ANSI 解析器**：通过字节数据传输，使用 UTF-8 编码
- **ANSI 解析器 ↔ 视图**：读取 pyte.Screen 的 display、cursor、colors 属性
- **视图 ↔ 控制器**：事件绑定（键盘、窗口大小变化）

## Design Style

保持玻璃拟态（Glassmorphism）风格，在深色背景下实现半透明磨砂玻璃效果。终端界面采用圆角卡片设计，带有模糊背景、微妙的边框高光和细腻的阴影。保持现代感和科技感，同时确保长时间使用的视觉舒适性。

## Agent Extensions

### SubAgent

- **code-explorer**
- Purpose: 分析现有 Tkinter 玻璃拟态终端的代码结构、组件设计和样式实现
- Expected outcome: 理解现有项目架构，识别需要修改的模块，确保新功能与现有设计无缝集成