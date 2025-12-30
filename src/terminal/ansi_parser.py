"""
ANSI Parser
使用 pyte 解析 ANSI 转义序列，支持完整的 VT220 终端模拟
"""

import pyte
from typing import List, Tuple, Optional, Dict, Any


class ANSIParser:
    """ANSI 转义序列解析器（使用 pyte）"""

    # pyte 颜色字符串到 RGB 的映射
    COLOR_MAP = {
        # 标准 8 色（pyte 返回的名称）
        'black': '#000000',
        'red': '#CD0000',
        'green': '#00CD00',
        'brown': '#CDCD00',      # pyte 用 'brown' 而不是 'yellow'
        'yellow': '#CDCD00',     # 兼容
        'blue': '#0000EE',
        'magenta': '#CD00CD',
        'cyan': '#00CDCD',
        'white': '#E5E5E5',
        # 亮色（bold=True 时使用）
        'bright-black': '#7F7F7F',
        'bright-red': '#FF0000',
        'bright-green': '#00FF00',
        'bright-yellow': '#FFFF00',
        'bright-blue': '#5C5CFF',
        'bright-magenta': '#FF00FF',
        'bright-cyan': '#00FFFF',
        'bright-white': '#FFFFFF',
        # 默认
        'default': '#F5F5F7',
        'DEFAULT': '#F5F5F7',
    }

    def __init__(self, cols: int = 120, rows: int = 30,
                 colors: Optional[Dict[str, str]] = None):
        """
        初始化 ANSI 解析器

        Args:
            cols: 终端列数
            rows: 终端行数
            colors: 自定义颜色映射
        """
        self.cols = cols
        self.rows = rows
        # 合并自定义颜色，映射玻璃样式键到 ANSI 键
        if colors:
            self.colors = {
                'foreground': colors.get('text', colors.get('foreground', '#F5F5F7')),
                'background': colors.get('background', '#000000'),
                'cursor': colors.get('cursor', '#0A84FF'),
                'bold_foreground': colors.get('bold_foreground', '#FFFFFF'),
                'bold_background': colors.get('bold_background', '#1C1C1E'),
            }
        else:
            self.colors = {
                'foreground': '#F5F5F7',
                'background': '#000000',
                'cursor': '#0A84FF',
                'bold_foreground': '#FFFFFF',
                'bold_background': '#1C1C1E',
            }

        # 创建 pyte Screen 对象
        self.screen = pyte.Screen(cols, rows)
        # 重置屏幕到初始状态
        self.screen.reset()
        # 创建 pyte ByteStream 对象，用于解析 ANSI 序列
        self.stream = pyte.ByteStream(self.screen)

    def feed(self, data: bytes) -> None:
        """
        喂入原始字节流，pyte 会自动解析 ANSI 序列

        Args:
            data: 原始字节流（通常来自 PTY 输出）
        """
        self.stream.feed(data)

    def get_display(self) -> List[str]:
        """
        获取当前屏幕的文本内容

        Returns:
            每行的文本列表
        """
        return self.screen.display

    def get_cursor_position(self) -> Tuple[int, int]:
        """
        获取光标位置（0-based）

        Returns:
            (x, y) 坐标
        """
        return self.screen.cursor.x, self.screen.cursor.y

    def get_lines(self) -> List[List[Dict[str, Any]]]:
        """
        获取格式化后的行数据，包含每个字符的样式信息

        Returns:
            行列表，每行包含字符字典：
            {
                'char': str,        # 字符
                'fg': str,         # 前景色
                'bg': str,         # 背景色
                'bold': bool,      # 是否粗体
                'underline': bool, # 是否下划线
                'reverse': bool,   # 是否反色
            }
        """
        formatted_lines = []

        # 直接使用 screen.display 来获取文本内容
        # 这是 pyte 推荐的方式，会自动处理所有边界情况
        display_lines = self.screen.display

        for y in range(self.rows):
            line_chars = []

            # 使用 display 来获取该行的文本
            if y < len(display_lines):
                line_text = display_lines[y]
            else:
                line_text = ''

            # 逐个字符处理，从 buffer 获取样式信息
            for x in range(self.cols):
                # 获取字符（从 display 或使用空格）
                if x < len(line_text):
                    char_text = line_text[x]
                else:
                    char_text = ' '

                # 尝试从 buffer 获取样式
                if y < len(self.screen.buffer) and x < len(self.screen.buffer[y]):
                    char = self.screen.buffer[y][x]
                    if char:
                        # 使用 buffer 中的字符数据
                        char_text = char.data
                        fg = self._get_color(char.fg, char.bold, is_foreground=True)
                        bg = self._get_color(char.bg, False, is_foreground=False)
                        bold = char.bold
                        underline = char.underscore
                        reverse = char.reverse
                    else:
                        # 使用默认样式
                        fg = self.colors['foreground']
                        bg = self.colors['background']
                        bold = False
                        underline = False
                        reverse = False
                else:
                    # 超出 buffer 范围，使用默认样式
                    fg = self.colors['foreground']
                    bg = self.colors['background']
                    bold = False
                    underline = False
                    reverse = False

                char_dict = {
                    'char': char_text,
                    'fg': fg,
                    'bg': bg,
                    'bold': bold,
                    'underline': underline,
                    'reverse': reverse,
                }
                line_chars.append(char_dict)

            formatted_lines.append(line_chars)

        return formatted_lines

    def _get_color(self, color_code, is_bold: bool = False, is_foreground: bool = True) -> str:
        """
        将 ANSI 颜色码转换为 RGB 颜色

        Args:
            color_code: pyte 颜色字符串（如 'red', 'bright-green'）或整数
            is_bold: 是否粗体（可能影响颜色亮度）
            is_foreground: 是否为前景色（用于默认颜色选择）

        Returns:
            RGB 颜色字符串（如 '#FF0000'）
        """
        # 处理 'default' 或 None 的情况
        if color_code is None or color_code == 'default':
            if is_foreground:
                return self.colors['foreground'] if not is_bold else self.colors['bold_foreground']
            else:
                return self.colors['background']

        # 将颜色码转换为字符串（pyte 返回字符串）
        color_str = str(color_code).lower()

        # 如果颜色码在映射中，直接返回
        if color_str in self.COLOR_MAP:
            color = self.COLOR_MAP[color_str]

            # 粗体使基础颜色变为亮色
            if is_bold and color_str in ['black', 'red', 'green', 'brown', 'yellow',
                                        'blue', 'magenta', 'cyan', 'white']:
                # 映射到对应的亮色
                bright_map = {
                    'black': 'bright-black',
                    'red': 'bright-red',
                    'green': 'bright-green',
                    'brown': 'bright-yellow',
                    'yellow': 'bright-yellow',
                    'blue': 'bright-blue',
                    'magenta': 'bright-magenta',
                    'cyan': 'bright-cyan',
                    'white': 'bright-white',
                }
                bright_color = bright_map.get(color_str)
                if bright_color and bright_color in self.COLOR_MAP:
                    return self.COLOR_MAP[bright_color]

            return color

        # 对于未知的颜色，返回默认颜色
        if is_foreground:
            return self.colors['foreground'] if not is_bold else self.colors['bold_foreground']
        else:
            return self.colors['background']

    def resize(self, cols: int, rows: int) -> None:
        """
        调整终端大小

        Args:
            cols: 新的列数
            rows: 新的行数
        """
        self.screen.resize(rows, cols)
        self.cols = cols
        self.rows = rows

    def reset(self) -> None:
        """重置屏幕状态（相当于清屏）"""
        self.screen.reset()

    def clear(self) -> None:
        """清除屏幕内容"""
        self.screen.reset()

    def get_size(self) -> Tuple[int, int]:
        """
        获取当前终端尺寸

        Returns:
            (cols, rows)
        """
        return (self.cols, self.rows)

    def is_cursor_visible(self) -> bool:
        """
        检查光标是否可见

        Returns:
            光标是否可见
        """
        return not self.screen.cursor.hidden
