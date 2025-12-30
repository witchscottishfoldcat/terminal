# 🔮 玻璃拟态终端应用

一个具有现代玻璃拟态视觉效果的开发者终端应用，专为开发者打造。

## ✨ 特性

- **玻璃拟态UI** - 半透明毛玻璃效果、渐变边框、现代设计
- **命令执行** - 支持Windows CMD和PowerShell命令
- **历史记录** - 自动记录执行历史，支持搜索和快速复用
- **开发工具集成** - 集成Git、npm、pip等常用开发工具
- **可定制设置** - 支持主题切换、字体大小、透明度调节等

## 🎨 视觉设计

采用Cyberpunk Neon风格与Glassmorphism融合：
- 🔮 半透明毛玻璃背景
- 💎 渐变色边框和光泽效果
- 🌈 多层次叠加和深度感
- ✨ 流畅动画过渡

## 📁 项目结构

```
terminal/
├── src/
│   ├── models/              # 数据模型
│   │   ├── history.py       # 历史记录模型
│   │   ├── settings.py      # 设置模型
│   │   └── bookmark.py      # 项目书签模型
│   ├── views/               # UI组件
│   │   ├── glass_style.py   # 玻璃拟态样式
│   │   ├── terminal_view.py # 终端主界面
│   │   ├── history_view.py  # 历史记录界面
│   │   └── settings_view.py # 设置界面
│   ├── controllers/         # 业务逻辑
│   │   ├── command_controller.py # 命令执行控制
│   │   └── app_controller.py     # 应用主控
│   ├── utils/               # 工具函数
│   │   └── theme_manager.py # 主题管理器
│   └── database.py          # SQLite数据库
├── resources/               # 资源文件
│   └── themes/              # 主题配置
│       └── default_theme.json
├── config/                  # 配置文件（运行时生成）
│   └── settings.json
├── data/                    # 数据文件（运行时生成）
│   └── terminal.db
├── main.py                  # 应用入口
└── requirements.txt         # Python依赖

```

## 🚀 快速开始

### 环境要求

- Python 3.7+
- Windows操作系统

### 安装运行

1. 克隆或下载项目到本地

2. 运行应用：
```bash
python main.py
```

## 📖 使用指南

### 主界面

应用包含三个主要页面：

#### 🖥️ 终端页面

- **命令输入**：在底部输入框输入命令，按回车执行
- **历史浏览**：使用上/下箭头键浏览历史命令
- **工具栏**：
  - 清屏 - 清空输出区域
  - 复制 - 复制输出内容

#### 📜 历史记录页面

- **搜索**：输入关键词搜索历史命令
- **过滤**：按状态（成功/失败）或收藏筛选
- **操作**：
  - 双击或点击"运行"按钮重新执行命令
  - 收藏常用命令
  - 复制命令到剪贴板

#### ⚙️ 设置页面

- **主题设置**：选择不同的视觉主题
- **字体设置**：调整字体家族和大小
- **透明度设置**：调节玻璃面板和窗口透明度
- **动画效果**：开关界面动画
- **Shell配置**：选择默认命令行（CMD/PowerShell）

## 🎯 功能说明

### 命令执行

支持所有Windows CMD和PowerShell命令：

```bash
# CMD命令
dir
cd C:\Users
ipconfig

# PowerShell命令
Get-Process
Get-ChildItem
```

### 开发工具集成

#### Git命令
```bash
git status
git add .
git commit -m "message"
```

#### npm命令
```bash
npm install
npm run build
```

#### pip命令
```bash
pip install package_name
pip list
```

### 历史记录管理

- 所有执行的命令自动记录到SQLite数据库
- 支持搜索关键词快速查找
- 可收藏常用命令以便快速访问
- 显示执行时间、退出码、耗时等信息

## 🎨 主题系统

支持自定义主题配置：

```json
{
  "theme": "cyberpunk_neon",
  "colors": {
    "primary": "#00D4FF",
    "background": "#0A0E17",
    "text": "#E8EAF6"
  },
  "glass": {
    "opacity": 0.85,
    "blur_radius": 20
  }
}
```

## ⌨️ 快捷键

- `Enter` - 执行命令
- `↑` - 上一条历史命令
- `↓` - 下一条历史命令
- `Tab` - 自动补全（预留）

## 🔧 技术栈

- **UI框架**：Python + Tkinter
- **数据存储**：SQLite
- **系统交互**：subprocess模块
- **架构模式**：MVC

## 📝 开发说明

### 添加新功能

1. 在相应的模块中添加代码
2. 更新数据库模型（如需）
3. 更新UI界面
4. 测试功能

### 自定义主题

编辑 `resources/themes/default_theme.json` 或创建新的主题文件。

## 🐛 已知问题

- Tkinter在某些窗口主题下可能显示效果略有差异
- 长时间运行可能占用较多内存（历史记录积累）

## 📄 许可证

MIT License

## 👨‍💻 作者

ADM

---

**享受使用玻璃拟态终端！** 🎉
