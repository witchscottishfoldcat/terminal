---
name: glass-terminal-app
overview: 开发一个具有玻璃拟态视觉效果的开发者终端应用，集成Git、包管理器等开发工具，支持Windows CMD和PowerShell命令，提供命令历史记录和搜索功能。
design:
  styleKeywords:
    - Glassmorphism
    - Cyberpunk
    - Neon UI
    - 半透明
    - 模糊效果
    - 动态渐变
    - 高对比度
    - 微动画
  fontSystem:
    fontFamily: JetBrains Mono
    heading:
      size: 20px
      weight: 600
    subheading:
      size: 16px
      weight: 500
    body:
      size: 14px
      weight: 400
  colorSystem:
    primary:
      - "#00D4FF"
      - "#7B2CBF"
      - "#E0AAFF"
    background:
      - "#0A0E17"
      - "#1A1F2E"
    text:
      - "#E8EAF6"
      - "#B0B8C6"
    functional:
      - "#FF4757"
      - "#FFA502"
      - "#2ED573"
todos:
  - id: setup-project
    content: 创建项目目录结构和基础配置文件
    status: completed
  - id: implement-database
    content: 实现SQLite数据库模型和历史记录存储
    status: completed
    dependencies:
      - setup-project
  - id: build-glass-style
    content: 开发玻璃拟态样式系统和动画效果
    status: completed
    dependencies:
      - setup-project
  - id: create-terminal-ui
    content: 构建主终端页面UI组件和布局
    status: completed
    dependencies:
      - build-glass-style
  - id: implement-command-executor
    content: 实现命令执行引擎和subprocess集成
    status: completed
    dependencies:
      - create-terminal-ui
  - id: build-history-view
    content: 构建历史记录页面和搜索功能
    status: completed
    dependencies:
      - implement-database
      - build-glass-style
  - id: build-settings-view
    content: 构建设置页面和主题配置功能
    status: completed
    dependencies:
      - build-glass-style
---

## Product Overview

glass-terminal-app是一个具有玻璃拟态视觉效果的开发者终端应用，专为开发者打造。应用采用半透明模糊面板、动态渐变背景和细腻的微交互动画，提供出色的视觉体验。

## Core Features

- 终端命令执行：支持Windows CMD和PowerShell命令执行及结果展示
- 命令历史记录：自动记录执行历史，支持搜索和快速复用
- 开发工具集成：集成Git、包管理器（npm, pip）等常用开发工具
- 玻璃拟态UI：采用Glassmorphism设计风格，实现半透明模糊面板效果
- 设置管理：支持自定义主题、字体大小、透明度等配置
- 命令高亮：命令输出内容语法高亮显示，提升可读性

## Tech Stack

- UI框架：Python + Tkinter
- 数据存储：SQLite
- 系统交互：subprocess模块

## Architecture Design

### System Architecture

架构模式：MVC架构（Model-View-Controller）

- Model层：数据模型和持久化
- View层：Tkinter界面组件和玻璃拟态样式
- Controller层：命令执行和业务逻辑控制

```mermaid
graph TB
    A[用户输入命令] --> B[TerminalController]
    B --> C[subprocess执行]
    C --> D[结果返回]
    D --> E[TerminalView更新]
    B --> F[HistoryModel记录]
    F --> G[SQLite存储]
    E --> H[玻璃拟态渲染]
```

### Module Division

- **UI模块**：终端界面组件、玻璃拟态样式、动画效果
- **Command模块**：命令执行引擎、进程管理、结果解析
- **History模块**：历史记录存储、搜索、过滤
- **Integration模块**：Git、包管理器等工具集成
- **Settings模块**：配置管理、主题切换

### Data Flow

用户输入命令 → 命令验证 → subprocess执行 → 输出捕获 → 结果解析 → 界面渲染 → 历史记录存储

## Implementation Details

### Core Directory Structure

```
glass-terminal-app/
├── src/
│   ├── models/          # 数据模型
│   │   ├── history.py   # 历史记录模型
│   │   └── settings.py  # 设置模型
│   ├── views/           # UI组件
│   │   ├── terminal_view.py    # 终端主界面
│   │   ├── glass_style.py      # 玻璃拟态样式
│   │   └── history_view.py    # 历史记录界面
│   ├── controllers/     # 业务逻辑
│   │   ├── command_controller.py  # 命令执行控制
│   │   └── app_controller.py      # 应用主控
│   ├── utils/           # 工具函数
│   │   ├── command_parser.py
│   │   └── theme_manager.py
│   └── database.py      # SQLite数据库
├── resources/           # 资源文件
│   └── themes/          # 主题配置
└── main.py              # 应用入口
```

### Key Code Structures

**CommandHistory数据结构**：定义命令历史记录的完整信息，包括命令内容、执行时间、执行状态和输出结果，支持时间戳追踪和结果存档。

```python
class CommandHistory:
    id: int
    command: str
    timestamp: datetime
    status: str  # success/failed
    output: str
```

**CommandExecutor类**：核心命令执行引擎，封装subprocess调用，处理不同shell环境，捕获标准输出和错误输出，并提供统一的执行接口。

```python
class CommandExecutor:
    def execute(self, command: str, shell_type: str) -> CommandResult:
        """执行命令并返回结果"""
        pass
    def execute_git(self, git_command: str) -> CommandResult:
        """执行Git命令"""
        pass
    def execute_package_manager(self, cmd: str) -> CommandResult:
        """执行包管理器命令"""
        pass
```

### Technical Implementation Plan

**玻璃拟态UI实现**

1. 使用Tkinter的attributes('-alpha')设置窗口透明度
2. 应用模糊效果（通过背景图像模糊或自定义样式）
3. 实现渐变背景和动态色彩变换
4. 添加微动画（hover效果、淡入淡出）

**命令执行集成**

1. 封装subprocess调用，支持CMD和PowerShell
2. 实现实时输出流式捕获
3. 处理长命令的异步执行
4. 实现命令自动补全和历史搜索

**数据持久化**

1. 设计SQLite数据库表结构
2. 实现历史记录增删查改
3. 添加索引优化搜索性能

## Design Style

采用**Cyberpunk Neon UI**与**Glassmorphism**融合的现代科技风格。深色背景搭配半透明玻璃面板，使用动态渐变色彩营造赛博朋克氛围。界面强调层次感，通过模糊效果和细腻的阴影实现深度。交互元素加入霓虹光晕和流光效果，在悬停和点击时提供即时视觉反馈。

## Page Planning

设计4个核心页面：

1. **主终端页面**：命令输入、输出显示、快捷工具栏
2. **历史记录页面**：命令历史列表、搜索过滤、详情查看
3. **设置页面**：主题配置、字体设置、透明度调节
4. **主题配置页面**：颜色方案选择、背景自定义、动画开关

### Single Page Block Design

**主终端页面**：

- **顶部导航栏**：玻璃拟态设计，包含应用logo、页面切换按钮和设置入口
- **终端输出区**：大面积半透明面板，模糊背景，显示命令执行结果和语法高亮
- **命令输入区**：底部固定栏，包含提示符、输入框和命令历史快捷按钮
- **工具侧边栏**：右侧可收缩面板，集成Git、包管理器等工具的快捷操作

**历史记录页面**：

- **顶部导航栏**：与主页面保持一致
- **搜索过滤栏**：玻璃面板，包含搜索框、日期筛选和状态过滤
- **历史列表**：卡片式布局，每条记录包含命令、时间戳和状态标签，悬停显示详情
- **操作栏**：底部固定，包含清空历史、导出记录等功能按钮

**设置页面**：

- **顶部导航栏**：与主页面保持一致
- **主题配置区块**：颜色选择器、背景预览、透明度滑块
- **字体设置区块**：字体选择、字号调节、行高配置
- **动画效果区块**：动画开关、效果强度调节、预览展示
- **应用信息区块**：版本号、关于信息、快捷键说明

**主题配置页面**：

- **顶部导航栏**：与主页面保持一致
- **预设主题区**：网格布局展示预设主题卡片，实时预览效果
- **自定义色彩区**：主色调、背景色、强调色选择器
- **背景设置区**：纯色/渐变切换、背景图片上传、动画效果配置
- **保存应用栏**：底部固定，包含预览、保存、重置按钮