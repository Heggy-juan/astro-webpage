import os
import json
import time
import yaml
import smtplib
import requests
import pandas as pd
from fpdf import FPDF
from docx import Document
from datetime import datetime
from matplotlib import rcParams
from email.header import Header
import matplotlib.pyplot as plt
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.application import MIMEApplication
from render_image_utils import (
    render_report_text_to_image,
    render_weather_table_to_image
)
rcParams['font.sans-serif'] = ['SimHei']       # 设置中文字体
rcParams['axes.unicode_minus'] = False         # 允许负号正常显示

# ==== 报告模板 ====
TEMPLATE = """
每日观测报告总结

观测日期: {date}

观测时间: {time_range} (共计 {duration} 小时)

记录间隔: 30分钟, 总计 {num_records} 条记录

1.整体观测条件评估:
    本次夜间观测期间:
    温度范围为: {temp_range}℃
    湿度波动在: {humidity_range}% 之间
    风向主要为: {wind_dir}
    平均风速为: {wind_avg} m/s
    最大风速为: {wind_max} m/s
    最小风速为: {wind_min} m/s
    能见度范围: {visibility_range} m
    气压范围为: {pressure_range} hPa
    阵风范围为: {wind_gust_range} m/s
    体感温度范围: {feels_like_range}℃

    视宁度整体表现为: {seeing_stability}, 均值约为: {seeing_mean}, 波动幅度: {seeing_fluctuation};

2.最佳观测时段：
    从 {best_start} 到 {best_end} 期间, seeing 值达到全晚最佳，
    最低记录为 {seeing_best}"。此时段风速较低 (约 {best_wind} m/s),
    湿度适中 (约 {best_humidity}%)，视宁度表现优秀，适宜进行高分辨率天体成像或精密测光观测;

3.适宜性判定：
    根据气象数据与 seeing 表现，本晚整体观测条件 {suitability},
    风速、湿度与光学扰动均在可接受范围内，适合进行常规观测任务，尤其适用于 {suggested_tasks};

4.异常情况记录：
    在 {abnormal_time}, wind gust 短时升高至 {abnormal_wind} m/s, 
    seeing 突升至 {abnormal_seeing}", 可能受突发风扰或高空湍流影响,
    建议回顾该时间段图像质量，如有必要可标记为“低质量数据”;

5.总体结论与建议：
    整晚观测环境 {stability}, 推荐将 {highlight_period} 的观测数据作为本夜的重点分析时段,
    建议继续关注未来夜间的高空气流状态, 结合本地风速变化规律优化目标选择与曝光策略;

6.观测数据表（每30分钟记录一次，共{num_records}条）：
________________________________________________________________________________
| time  | temp | feels | hum | wind | gust | wind_dir |  vis  |  pres  | seeing |
{table_block}
+===============================================================================+
 ↑ max_wind : {wind_max} m/s
 ↓ min_wind : {wind_min} m/s
"""

# ==== AI 生成报告 ====
def ask_deepseek_generate_report(api_key, model, url, template, filled_data):
    prompt = (
        "你是一位专业的天文观测助理，请根据下面的【模板】和【观测数据】，自动填写所有字段，"
        "生成一份完整的、结构清晰、格式规范的观测总结报告：\n\n"
        "【模板】如下（包含 {{变量名}} 占位符）：\n"
        f"{template}\n\n"
        "【观测数据】如下：\n"
        f"{json.dumps(filled_data, indent=2, ensure_ascii=False)}"
        "在最后生成一段字数大约在200字左右的总结性话语，与上面的观测数据相关联，"
        "但是不影响根据模板生成的内容"
        "总结该次观测的主要结果、趋势和建议。"
    )
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    body = {
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.2
    }
    res = requests.post(url, headers=headers, json=body)
    if res.status_code != 200:
        raise RuntimeError("DeepSeek 请求失败")
    return res.json()["choices"][0]["message"]["content"]

# ==== 数据处理 ====
def load_and_resample(weather_path, qvis_path, seeing_path="WebPage/data/seeing_resampled.json"):
    with open(weather_path, "r", encoding="utf-8") as f:
        weather_raw = json.load(f)
    with open(qvis_path, "r", encoding="utf-8") as f:
        qvis_raw = json.load(f)
    with open(seeing_path, "r", encoding="utf-8") as f:
        seeing_raw = json.load(f)

    wdf = pd.DataFrame(weather_raw)
    qdf = pd.DataFrame(qvis_raw)
    sdf = pd.DataFrame(seeing_raw)

    if wdf.empty or qdf.empty or sdf.empty:
        return pd.DataFrame([])

    wdf['time'] = pd.to_datetime(wdf['time'])
    qdf['time'] = pd.to_datetime(qdf['time'])
    sdf['time'] = pd.to_datetime(sdf['time'])

    wdf.set_index('time', inplace=True)
    qdf.set_index('time', inplace=True)
    sdf.set_index('time', inplace=True)

    w = wdf.resample("30min").mean().reset_index()
    q = qdf.resample("30min").mean().reset_index()
    s = sdf.resample("30min").mean().reset_index()

    if w.empty or q.empty or s.empty:
        return pd.DataFrame([])

    df = pd.DataFrame([{
        "time": row_w["time"].strftime("%H:%M"),
        "temp": row_w.get("temp", 0),
        "feels_like": row_w.get("feels_like", 0),
        "hum": row_w.get("humidity", 0),
        "wind": row_w.get("winds_avg", 0),
        "wind_gust": row_w.get("wind_gust", 0),
        "wind_dir": row_w.get("windd_avg", 0),
        "visibility": row_w.get("visibility", 10000),
        "pressure": row_w.get("pressure", 1010),
        "seeing": round(row_s.get("seeing", 1.0), 2)
    } for row_w, row_s in zip(w.to_dict(orient="records"), s.to_dict(orient="records"))])
    return df

# ==== 表格格式化 ====
def format_table_block(df: pd.DataFrame) -> str:
    widths = [5, 4, 5, 3, 4, 4, 8, 5, 6, 6]
    def format_cell(val, width):
        return str(val).center(width)
    lines = []
    sep_line = "|" + "|".join("-" * (w + 2) for w in widths) + "|"
    lines.append(sep_line)
    value_cols = [col for col in df.columns if col != "time"]
    for _, row in df.iterrows():
        if row[value_cols].isnull().all():
            continue
        vals = [
            row["time"],
            f"{row['temp']:.1f}" if pd.notna(row["temp"]) else "nan",
            f"{row['feels_like']:.1f}" if pd.notna(row["feels_like"]) else "nan",
            f"{row['hum']:.0f}" if pd.notna(row["hum"]) else "nan",
            f"{row['wind']:.1f}" if pd.notna(row["wind"]) else "nan",
            f"{row['wind_gust']:.1f}" if pd.notna(row["wind_gust"]) else "nan",
            f"{row['wind_dir']:.0f}" if pd.notna(row["wind_dir"]) else "nan",
            f"{int(row['visibility'])}" if pd.notna(row["visibility"]) else "nan",
            f"{row['pressure']:.1f}" if pd.notna(row["pressure"]) else "nan",
            f"{row['seeing']:.2f}" if pd.notna(row["seeing"]) else "nan"
        ]
        row_line = "| " + " | ".join(format_cell(v, w) for v, w in zip(vals, widths)) + " |"
        lines.append(row_line)
    return "\n".join(lines)

# ==== 摘要生成 ====
def generate_summary_from_data(
    date, time_range, duration, num_records, temp_range, humidity_range, wind_avg, wind_dir,
    wind_max, wind_min, seeing_stability, seeing_mean, seeing_fluctuation, visibility_range,
    pressure_range, feels_like_range, wind_gust_range, best_start, best_end, seeing_best,
    best_wind, best_humidity, suitability, suggested_tasks, abnormal_time, abnormal_wind,
    abnormal_seeing, stability, highlight_period, table_block
):
    return TEMPLATE.format(
        date=date,
        time_range=time_range,
        duration=duration,
        num_records=num_records,
        temp_range=temp_range,
        humidity_range=humidity_range,
        wind_avg=wind_avg,
        wind_max=wind_max,
        wind_min=wind_min,
        wind_dir=wind_dir,
        seeing_stability=seeing_stability,
        seeing_mean=seeing_mean,
        seeing_fluctuation=seeing_fluctuation,
        visibility_range=visibility_range,
        pressure_range=pressure_range,
        feels_like_range=feels_like_range,
        wind_gust_range=wind_gust_range,
        best_start=best_start,
        best_end=best_end,
        seeing_best=seeing_best,
        best_wind=best_wind,
        best_humidity=best_humidity,
        suitability=suitability,
        suggested_tasks=suggested_tasks,
        abnormal_time=abnormal_time,
        abnormal_wind=abnormal_wind,
        abnormal_seeing=abnormal_seeing,
        stability=stability,
        highlight_period=highlight_period,
        table_block=table_block
    )

# ==== 自动生成摘要 ====
def auto_generate_summary(weather_path, qvis_path):
    df = load_and_resample(weather_path, qvis_path)
    if df.empty:
        return "⚠️ 暂无可用观测数据，报告未生成。"
    best_idx = df['seeing'].idxmin()
    worst_idx = df['seeing'].idxmax()
    def safe_range(series, fmt=".1f", fallback="缺失"):
        if series.dropna().empty:
            return fallback
        return f"{format(series.min(), fmt)}~{format(series.max(), fmt)}"
    summary = generate_summary_from_data(
        date=datetime.now().strftime("%Y-%m-%d"),
        time_range=f"{df.iloc[0]['time']} – {df.iloc[-1]['time']}",
        duration=round(len(df) * 0.5),
        num_records=len(df),
        temp_range=safe_range(df['temp']),
        humidity_range=safe_range(df['hum'], ".0f"),
        wind_avg=f"{df['wind'].mean():.1f}",
        wind_max=f"{df['wind'].max():.1f}",
        wind_min=f"{df['wind'].min():.1f}",
        wind_dir="南偏西方向",
        seeing_stability="较为稳定" if df['seeing'].std() < 0.1 else "波动明显",
        seeing_mean=f"{df['seeing'].mean():.2f}",
        seeing_fluctuation="较小" if df['seeing'].std() < 0.1 else "较大",
        visibility_range=safe_range(df['visibility'], ".0f"),
        pressure_range=safe_range(df['pressure'], ".0f"),
        feels_like_range=safe_range(df['feels_like']),
        wind_gust_range=safe_range(df['wind_gust']),
        best_start=df.iloc[best_idx]['time'],
        best_end=df.iloc[min(best_idx + 1, len(df)-1)]['time'],
        seeing_best=f"{df.iloc[best_idx]['seeing']:.2f}",
        best_wind=f"{df.iloc[best_idx]['wind']:.1f}",
        best_humidity=f"{df.iloc[best_idx]['hum']}",
        suitability="良好",
        suggested_tasks="深空成像、恒星测光",
        abnormal_time=df.iloc[worst_idx]['time'],
        abnormal_wind=f"{df.iloc[worst_idx]['wind']:.1f}",
        abnormal_seeing=f"{df.iloc[worst_idx]['seeing']:.2f}",
        stability="基本稳定",
        highlight_period=f"{df.iloc[best_idx]['time']} – {df.iloc[min(best_idx + 1, len(df)-1)]['time']}",
        table_block=format_table_block(df)
    )
    return summary

# ==== 分割报告并渲染图片 ====
def split_and_render_report(report_content):
    lines = report_content.splitlines()
    idx = -1
    for i, line in enumerate(lines):
        if line.strip().startswith("6."):
            idx = i
            break
    if idx == -1:
        raise RuntimeError("未找到第6部分！")
    text_part = "\n".join(lines[:idx])
    render_report_text_to_image(text_part, output_path="image/report_text_block.png")
    return "image/report_text_block.png"

def load_path_config(section):
    with open("config/path_config.yaml", 'r', encoding='utf-8') as f:
        return yaml.safe_load(f)[section]
    
# ==== 项目根目录 ====
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
# ==== 页面配置 ====
WEB_DIR = os.path.join(BASE_DIR, "WebPage")
REPORT_DIR = os.path.join(WEB_DIR, "report")
path_cfg = load_path_config("app")

WEATHER_PATH   = os.path.join(WEB_DIR, path_cfg["weather_data_json"])
QVIS_MEAN_PATH = os.path.join(BASE_DIR, path_cfg["qvis_mean"])
QVIS_TIME_PATH = os.path.join(BASE_DIR, path_cfg["qvis_time_series"])
TEMPLATE_DIR   = os.path.join(WEB_DIR, "templates")
REPORT_PATH    = os.path.join(WEB_DIR, path_cfg["latest_report"])
IMAGE_DIR      = os.path.join(WEB_DIR, "image")

CSV_PATH = os.path.join(REPORT_DIR, "weather_table.csv")
# print("CSV_PATH:", CSV_PATH)
PDF_PATH = os.path.join(REPORT_DIR, "report.pdf")
# print("PDF_PATH:", PDF_PATH)
TXT_PATH = os.path.join(REPORT_DIR, "report.txt")
# print("TXT_PATH:", TXT_PATH)
DOC_PATH = os.path.join(REPORT_DIR, "report.docx")
# print("DOC_PATH:", DOC_PATH)

# ==== 确保报告生成 ====
def ensure_report_generated():
    if os.path.exists(REPORT_PATH) and is_report_recent(REPORT_PATH):
        with open(REPORT_PATH, "r", encoding="utf-8") as f:
            content = f.read()
            if isinstance(content, str) and len(content.strip()) > 50:
                return content
    try:
        df_obs = load_and_resample(WEATHER_PATH, QVIS_MEAN_PATH)

        # ✅ 正确保存图片路径
        image_path = os.path.join(IMAGE_DIR, "weather_table.png")
        render_weather_table_to_image(df_obs, output_path=image_path)

        # ✅ 保存 CSV 表格
        save_csv_table(df_obs)  # 默认保存到 CSV_PATH

    except Exception as e:
        return f"⚠️ 无法加载观测数据: {e}"

    try:
        filled_data = auto_generate_summary(WEATHER_PATH, QVIS_MEAN_PATH)
    except Exception as e:
        return f"⚠️ 报告摘要生成失败: {e}"

    if not filled_data or isinstance(filled_data, str):
        return filled_data if isinstance(filled_data, str) else "⚠️ 暂无有效观测数据"

    try:
        report = TEMPLATE.format(**filled_data)
    except Exception as e:
        return f"⚠️ 模板填充失败: {e}"

    with open(REPORT_PATH, "w", encoding="utf-8") as f:
        f.write(report)
    return report

# ==== TXT 生成 ====
def generate_report_text(report_text, output_txt_path=TXT_PATH):
    with open(output_txt_path, "w", encoding="utf-8") as f:
        f.write(report_text)
    print(f"✅ 文本报告已保存：{output_txt_path}")

# ==== CSV 保存 ====
def save_csv_table(df, path=CSV_PATH):
    if not df.empty:
        df.to_csv(path, index=False)
        print(f"✅ CSV 表格已保存：{path}")
    else:
        print("⚠️ CSV 保存失败：DataFrame 为空")

# ==== DOCX 生成 ====
def generate_docx_report(content: str, output_doc_path=DOC_PATH):
    doc = Document()
    doc.add_heading("天文观测日报", 0)
    for line in content.splitlines():
        doc.add_paragraph(line)
    doc.save(output_doc_path)
    print(f"✅ Word 报告已生成：{output_doc_path}")

# ==== PDF 生成 ====
def generate_pdf_with_images(report_img_path, table_img_path, output_pdf_path=PDF_PATH):
    pdf = FPDF()
    pdf.add_page()
    if os.path.exists(report_img_path):
        pdf.image(report_img_path, x=10, w=190)
    if os.path.exists(table_img_path):
        pdf.add_page()
        pdf.image(table_img_path, x=10, w=190)
    pdf.output(output_pdf_path)
    print(f"PDF已生成: {output_pdf_path}")

# ==== PDF 邮件发送 ====
def send_report_email_with_pdf(to_email, report_content, subject="🌌 天文观测日报（含 PDF）"):
    import shutil
    with open("config/config.yaml", "r", encoding="utf-8") as f:
        config = yaml.safe_load(f)
    smtp_cfg = config["email"]
    from_email = smtp_cfg["from"]
    password = smtp_cfg["password"]
    smtp_server = smtp_cfg["smtp_server"]
    smtp_port = smtp_cfg["smtp_port"]

    base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    text_img_path = split_and_render_report(report_content)  # 文本图片
    table_img_path = os.path.join(base_dir, "WebPage", "image", "weather_table.png")  # 表格图片
    pdf_output = os.path.join(base_dir, "WebPage", "report", "report.pdf")
    csv_path = os.path.join(base_dir, "WebPage", "report", "weather_table.csv")

    generate_pdf_with_images(text_img_path, table_img_path, pdf_output)

    msg = MIMEMultipart()
    msg["Subject"] = Header(subject, "utf-8")
    msg["From"] = from_email
    msg["To"] = to_email
    msg.attach(MIMEText(report_content, "plain", "utf-8"))

    if os.path.exists(pdf_output):
        with open(pdf_output, "rb") as f:
            pdf_part = MIMEApplication(f.read(), _subtype="pdf")
            pdf_part.add_header("Content-Disposition", "attachment", filename="观测日报.pdf")
            msg.attach(pdf_part)
    if os.path.exists(csv_path):
        with open(csv_path, "rb") as f:
            csv_part = MIMEApplication(f.read(), _subtype="csv")
            csv_part.add_header("Content-Disposition", "attachment", filename="weather_table.csv")
            msg.attach(csv_part)

    with smtplib.SMTP_SSL(smtp_server, smtp_port, timeout=30) as server:
        server.login(from_email, password)
        server.send_message(msg)
    print(f"📧 已发送报告至 {to_email}（含PDF+CSV）")

# ==== TXT 邮件发送 ====
def send_report_email_with_txt(to_email, report_content, subject="🌌 天文观测日报（TXT 附件）"):
    with open("config/config.yaml", "r", encoding="utf-8") as f:
        config = yaml.safe_load(f)
    smtp_cfg = config["email"]
    from_email = smtp_cfg["from"]
    password = smtp_cfg["password"]
    smtp_server = smtp_cfg["smtp_server"]
    smtp_port = smtp_cfg["smtp_port"]

    # 保存为 TXT 文件
    txt_path = "WebPage/report/report.txt"
    with open(txt_path, "w", encoding="utf-8") as f:
        f.write(report_content)

    msg = MIMEMultipart()
    msg["Subject"] = Header(subject, "utf-8")
    msg["From"] = from_email
    msg["To"] = to_email
    msg.attach(MIMEText(report_content, "plain", "utf-8"))

    with open(txt_path, "rb") as f:
        txt_part = MIMEApplication(f.read(), _subtype="plain")
        txt_part.add_header("Content-Disposition", "attachment", filename="观测日报.txt")
        msg.attach(txt_part)

    # 在 report_utils.py 的发送邮件函数中添加 timeout 参数
    with smtplib.SMTP_SSL(smtp_server, smtp_port, timeout=30) as server:
        server.login(from_email, password)
        server.send_message(msg)
    print(f"📧 已发送 TXT 报告至 {to_email}")

# ==== CSV 邮件发送 ====
def send_report_email_with_csv(to_email, csv_path, subject="📄 天气数据 CSV 附件"):
    with open("config/config.yaml", "r", encoding="utf-8") as f:
        config = yaml.safe_load(f)
    smtp_cfg = config["email"]
    from_email = smtp_cfg["from"]
    password = smtp_cfg["password"]
    smtp_server = smtp_cfg["smtp_server"]
    smtp_port = smtp_cfg["smtp_port"]

    msg = MIMEMultipart()
    msg["Subject"] = Header(subject, "utf-8")
    msg["From"] = from_email
    msg["To"] = to_email
    msg.attach(MIMEText("请查收天气观测数据（CSV 附件）", "plain", "utf-8"))

    with open(csv_path, "rb") as f:
        part = MIMEApplication(f.read(), _subtype="csv")
        part.add_header("Content-Disposition", "attachment", filename="weather_table.csv")
        msg.attach(part)

    # 在 report_utils.py 的发送邮件函数中添加 timeout 参数
    with smtplib.SMTP_SSL(smtp_server, smtp_port, timeout=30) as server:
        server.login(from_email, password)
        server.send_message(msg)

    print(f"📧 已发送 CSV 至 {to_email}")

# ==== DOCX 邮件发送 ====
def send_report_email_with_docx(to_email, report_content, subject="📄 天文观测日报（Word 附件）"):
    from_email, password, smtp_server, smtp_port = None, None, None, None

    with open("config/config.yaml", "r", encoding="utf-8") as f:
        config = yaml.safe_load(f)
        smtp_cfg = config["email"]
        from_email = smtp_cfg["from"]
        password = smtp_cfg["password"]
        smtp_server = smtp_cfg["smtp_server"]
        smtp_port = smtp_cfg["smtp_port"]

    docx_path = "WebPage/report/report.docx"
    generate_docx_report(report_content, docx_path)

    msg = MIMEMultipart()
    msg["Subject"] = Header(subject, "utf-8")
    msg["From"] = from_email
    msg["To"] = to_email
    msg.attach(MIMEText(report_content, "plain", "utf-8"))

    with open(docx_path, "rb") as f:
        docx_part = MIMEApplication(f.read(), _subtype="vnd.openxmlformats-officedocument.wordprocessingml.document")
        docx_part.add_header("Content-Disposition", "attachment", filename="观测日报.docx")
        msg.attach(docx_part)

    # 在 report_utils.py 的发送邮件函数中添加 timeout 参数
    with smtplib.SMTP_SSL(smtp_server, smtp_port, timeout=30) as server:
        server.login(from_email, password)
        server.send_message(msg)
    print(f"📧 已发送 Word 报告至 {to_email}")

# ==== 基地址 ====
def get_base_dir():
    return os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

# ==== 缓存检查 ====
def is_report_recent(filepath="data/latest_report.txt", max_age_seconds=300):
    if not os.path.exists(filepath):
        return False
    file_time = os.path.getmtime(filepath)
    return (time.time() - file_time) < max_age_seconds