import os
import shutil
import textwrap
import matplotlib
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib import rcParams
from PIL import Image, ImageDraw, ImageFont

# ✅ 设置 matplotlib 为无界面后端 + 中文字体支持
matplotlib.use("Agg")
rcParams['font.sans-serif'] = ['SimHei', 'Noto Sans CJK']
rcParams['axes.unicode_minus'] = False

def find_font():
    for font in [r"C:\Windows\Fonts\msyh.ttc", r"C:\Windows\Fonts\simsun.ttc"]:
        if os.path.exists(font):
            return font
    raise RuntimeError("⚠️ 无法找到中文字体文件，请检查字体路径")

# ✅ 文本报告渲染为图片
def render_report_text_to_image(report_text, output_path="WebPage/image/report_text_block.png"):
    """
    将多段文字报告绘制为图片。
    """
    font = ImageFont.truetype(find_font(), 20)

    lines = []
    for para in report_text.split("\n"):
        wrapped = textwrap.wrap(para, width=50)
        lines.extend(wrapped if wrapped else [""])

    image_width = 1200
    line_height = 32
    padding = 50
    image_height = padding * 2 + line_height * len(lines)

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    image = Image.new("RGB", (image_width, image_height), "white")
    draw = ImageDraw.Draw(image)

    y = padding
    for line in lines:
        draw.text((padding, y), line, font=font, fill="black")
        y += line_height

    image.save(output_path)
    print(f"✅ 报告图像已保存至: {output_path}")

# ✅ 天气表格渲染为图像
def render_weather_table_to_image(
    df,
    title="观测数据表",
    output_path=os.path.join("WebPage", "image", "weather_table.png"),
    csv_path=os.path.join("WebPage", "report", "weather_table.csv"),
    interval=1
):
    """
    将天气观测 DataFrame 渲染为图片，并保存 CSV，支持：
    - nan 显示为灰底
    - 最大/最小风速高亮显示
    - 自动创建输出目录
    - 支持中文字体显示
    """
    # 筛选数据，每隔一定条数显示一次
    df_filtered = df.iloc[::interval]

    # 保存 CSV 文件
    os.makedirs(os.path.dirname(csv_path) or ".", exist_ok=True)
    df_filtered.to_csv(csv_path, index=False, encoding="utf-8-sig")
    print(f"✅ 数据 CSV 已保存至: {csv_path}")

    # 生成图像
    df_display = df_filtered.copy()
    # 保留1位小数，仅针对 float 类型
    float_cols = df_display.select_dtypes(include=["float"]).columns
    for col in float_cols:
        df_display[col] = df_display[col].map(lambda x: f"{x:.1f}" if pd.notna(x) else "nan")

    df_display = df_display.fillna("nan").astype(str)

    n_rows, n_cols = df_display.shape

    fig_width = max(6, min(1 + n_cols * 1.2, 20))
    fig_height = 0.8 + 0.5 * n_rows
    fig, ax = plt.subplots(figsize=(fig_width, fig_height))
    ax.axis("off")
    plt.title(title, fontsize=16, weight='bold', pad=20)

    table = plt.table(
        cellText=df_display.values,
        colLabels=df_display.columns,
        cellLoc='center',
        colLoc='center',
        loc='center',
        bbox=[0, 0, 1, 1]
    )
    table.auto_set_font_size(False)
    table.set_fontsize(11)

    wind_col = "wind(m/s)"
    max_wind = min_wind = None
    if wind_col in df.columns:
        wind_vals = pd.to_numeric(df[wind_col], errors="coerce")
        max_wind = wind_vals.max()
        min_wind = wind_vals.min()

    for (row, col), cell in table.get_celld().items():
        if row == 0:
            cell.set_text_props(weight='bold')
            cell.set_facecolor("#dddddd")
        else:
            val = df_display.iat[row - 1, col]
            raw_val = df.iloc[row - 1, col]

            if val == "nan":
                cell.set_facecolor("#f0f0f0")

            if df.columns[col] == wind_col:
                try:
                    val_float = float(raw_val)
                    if max_wind is not None and abs(val_float - max_wind) < 1e-3:
                        cell.set_facecolor("#FFCCCC")
                        cell.set_text_props(weight='bold')
                    elif min_wind is not None and abs(val_float - min_wind) < 1e-3:
                        cell.set_facecolor("#CCE5FF")
                        cell.set_text_props(weight='bold')
                except:
                    pass
                
        cell.set_linewidth(0.5)

    os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
    plt.tight_layout()
    plt.savefig(output_path, dpi=200)
    plt.close()
    print(f"✅ 表格图像已保存至: {output_path}")

    # # === 自动复制到 static/，以支持 Flask 前端直接引用 ===
    # import shutil
    # src_path = output_path
    # dst_path = "WebPage/image/weather_table.png"
    # try:
    #     shutil.copy(src_path, dst_path)
    #     print(f"✅ 已复制到 static 目录: {dst_path}")
    # except Exception as e:
    #     print(f"❌ 复制到 static 目录失败: {e}")
