"""
测试简单的 ANSI 颜色解析和显示
"""
import tkinter as tk
from src.views.glass_style import GlassStyle
from src.terminal.ansi_parser import ANSIParser
from src.terminal.terminal_view import ANSITerminalView

# 创建窗口
root = tk.Tk()
root.title("ANSI 颜色测试")
root.geometry("600x200")

# 创建样式
glass_style = GlassStyle()

# 创建视图
view = ANSITerminalView(root, glass_style, cols=60, rows=5)
view.pack(fill='both', expand=True, padx=10, pady=10)

# 创建解析器
parser = ANSIParser(cols=60, rows=5, colors=glass_style.colors)

# 测试数据：红色、绿色、蓝色的 "RGB" 文本
test_data = b'\x1b[31mR\x1b[32mG\x1b[34mB'

print("喂入数据:", repr(test_data))

# 喂入数据到解析器
parser.feed(test_data)

# 获取并打印解析结果
lines = parser.get_lines()
print("\n解析结果:")
for y, line in enumerate(lines[:2]):
    non_space_chars = [c for c in line if c['char'] != ' ']
    if non_space_chars:
        print(f"行 {y}:")
        for char_dict in non_space_chars:
            print(f"  字符 '{char_dict['char']}': fg={char_dict['fg']}")

# 更新视图的解析器并重新渲染
view.ansi_parser = parser
view._render_screen()

root.mainloop()
