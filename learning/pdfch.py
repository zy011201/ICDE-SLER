import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm
import numpy as np
import os

# 设置 Times New Roman 粗体（用于标题、轴标签、图例、虚线标签）
font_path = None
for font in fm.findSystemFonts():
    if 'times' in font.lower() and 'roman' in font.lower() and 'medium' in font.lower():
        font_path = font
        break
if font_path:
    font_prop = fm.FontProperties(fname=font_path, weight='medium', size=4.5)
else:
    font_prop = fm.FontProperties(family='serif', weight='medium', size=4.5)
plt.rcParams['font.family'] = 'serif'
plt.rcParams['font.serif'] = ['Times New Roman'] + plt.rcParams['font.serif']
plt.rcParams['font.weight'] = 'medium'

# 设置 Times New Roman 中等粗度（用于刻度标签）
tick_font_path = None
for font in fm.findSystemFonts():
    if 'times' in font.lower() and 'roman' in font.lower() and 'regular' in font.lower():
        tick_font_path = font
        break
if tick_font_path:
    tick_font_prop = fm.FontProperties(fname=tick_font_path, weight='medium')
else:
    tick_font_prop = fm.FontProperties(family='serif', weight='medium')

# 配置
output_dir = "/home/zy/sler/sler_data/chart"
output_pdf = "/home/zy/sler/sler_data/chart/char.pdf"
files = [
    ("cumulative_sorted_200.csv", "Sorted 200", 200, "solid"),
    ("cumulative_sorted_300.csv", "Sorted 300", 300, "solid"),
    ("cumulative_sorted_700.csv", "Sorted 700", 700, "solid"),
    ("cumulative_random_200.csv", "Random 200", 200, "dashed"),
    ("cumulative_random_300.csv", "Random 300", 300, "dashed"),
    ("cumulative_random_700.csv", "Random 700", 700, "dashed"),
]
colors = {
    700: "#1f77b4",
    200: "#ff7f0e",
    300: "#2ca02c"
}
vertical_lines = {
    "Sorted 700": 295,
    "Sorted 200": 49,
    "Random 700": 650,
    "Sorted 300": 131,
    "Random 200": 197,
    "Random 300": 299
}

# 创建图表，单栏宽度 (3.5 英寸 × 2.16 英寸)
fig, ax = plt.subplots(figsize=(3.5, 1.5))
plt.subplots_adjust(top=0.8)

# 调细 x 轴和 y 轴实黑线
ax.spines['left'].set_linewidth(0.3)    # y 轴
ax.spines['bottom'].set_linewidth(0.3)  # x 轴
ax.spines['top'].set_linewidth(0.3) 
ax.spines['right'].set_linewidth(0.3) 


data_pairs = [
    ("Sorted 700", "Random 700", 700),
    ("Sorted 200", "Random 200", 200),
    ("Sorted 300", "Random 300", 300)
]
dfs = {}

# 绘制折线并存储数据
for file_name, label, rule_size, line_style in files:
    file_path = os.path.join(output_dir, file_name)
    if not os.path.exists(file_path):
        print(f"错误：{file_path} 不存在")
        continue
    df = pd.read_csv(file_path)
    # 过滤 rule_number <= 700
    df = df[df['rule_number'] <= 700]
    if df.empty:
        print(f"警告：{file_name} 中没有 rule_number <= 700 的数据")
        continue
    # 确保数据单调递增
    df = df.sort_values('rule_number')
    # 延伸到 x=700
    last_rule = df['rule_number'].max()
    last_cumulative = df['cumulative'].iloc[-1]
    if last_rule < 700:
        df = pd.concat([df, pd.DataFrame([{'rule_number': 700, 'cumulative': last_cumulative}])], ignore_index=True)
    dfs[label] = df
    # 绘制折线
    ax.plot(df['rule_number'], df['cumulative'], label=label, color=colors[rule_size], 
            linestyle=line_style, linewidth=0.6)
    # # 添加虚线
    # if label in vertical_lines:
    #     x_pos = vertical_lines[label]
    #     ax.axvline(x=x_pos, color=colors[rule_size], linestyle='--', linewidth=0.5)
    #     # 添加标签，调整 y 位置
    #     y_offset = 3100 - (list(vertical_lines.keys()).index(label) * 50)
    # #     ax.text(x_pos, y_offset, f"{label}", color=colors[rule_size], fontsize=8, 
    # #             fontproperties=font_prop, ha='right', va='top', rotation=45, 
    # #             bbox=dict(facecolor='white', alpha=0.8, edgecolor='none'))

# 填充实线和虚线之间
for sorted_label, random_label, rule_size in data_pairs:
    if sorted_label in dfs and random_label in dfs:
        df_sorted = dfs[sorted_label]
        df_random = dfs[random_label]
        # 找到共同的 x 轴点
        x_common = np.union1d(df_sorted['rule_number'], df_random['rule_number'])
        x_common = x_common[x_common <= 700]
        # 插值
        y_sorted = np.interp(x_common, df_sorted['rule_number'], df_sorted['cumulative'])
        y_random = np.interp(x_common, df_random['rule_number'], df_random['cumulative'])
        # 填充
        ax.fill_between(x_common, y_sorted, y_random, color=colors[rule_size], alpha=0.2)
        print(f"填充 {sorted_label} 和 {random_label}：x 范围 {x_common.min()} 到 {x_common.max()}")


# 配置轴和标题
# plt.title("Cumulative Rewritten SQLs by Rule Number", fontsize=8, pad=10)
plt.xlabel("Rule Number", fontsize=6)
plt.ylabel("Cumulative Rewritten SQLs", fontsize=6)
plt.xlim(0, 700)
plt.ylim(0, 3100)
# xticks = list(range(0, 300, 50)) + list(range(350, 700, 50))
# plt.xticks(xticks, fontsize=5, rotation=45)
# 设置 x 轴和 y 轴刻度线线宽
ax.tick_params(axis='both', width=0.3)  # 统一设置 x 和 y 的主刻度线线宽为 0.3

plt.xticks(range(0, 701, 100), fontsize=5, rotation=45)  # 旋转 x 轴刻度以适配小图
plt.yticks(range(0, 3100, 1000),fontsize=5)


plt.legend(loc='lower right', bbox_to_anchor=(1.0, 0.0), ncol=2, fontsize=4, 
          frameon=True, handlelength=1.5, prop=font_prop)
# 图例：标题下方，图表上方，横向排列
# plt.legend(loc='upper center', bbox_to_anchor=(0.5, 1.2), ncol=6, fontsize=4.5, 
#            frameon=False, handlelength=1.5)
plt.grid(True, linestyle=':', alpha=0.5, linewidth=0.3)
# plt.legend(loc="upper left", fontsize=4)
# plt.grid(True, linestyle=':', alpha=0.5)

# 保存为矢量 PDF
plt.savefig(output_pdf, format="pdf", bbox_inches='tight', dpi=300)  # 设置高 DPI 确保清晰
plt.close()
print(f"矢量 PDF 已保存至 {output_pdf}")