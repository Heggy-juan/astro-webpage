import os
import yaml
import threading
import time
import schedule
import atexit
from report_utils import(
    ensure_report_generated, 
    split_and_render_report, 
    generate_pdf_with_images, 
    send_report_email_with_pdf,
    )

CONFIG_PATH = "config/auto_send.yaml"
BASE_DIR = os.path.abspath(os.path.dirname(__file__))

def load_auto_config():
    if not os.path.exists(CONFIG_PATH):
        return {
            "enable_daily": False,
            "daily_time": "",
            "daily_email": "",
            "enable_onexit": False
        }
    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def save_auto_config(data):
    os.makedirs(os.path.dirname(CONFIG_PATH), exist_ok=True)
    with open(CONFIG_PATH, "w", encoding="utf-8") as f:
        yaml.dump(data, f)

def auto_send_report(to_email: str):
    try:
        print(f"📤 正在发送自动报告至 {to_email}...")

        os.makedirs(os.path.join(BASE_DIR, "outputs"), exist_ok=True)

        report = ensure_report_generated()
        if not isinstance(report, str) or "⚠️" in report:
            print(f"❌ 报告生成失败: {report}")
            return

        img1 = split_and_render_report(report)
        table_img = os.path.join(BASE_DIR, "WebPage", "image", "weather_table.png")
        pdf_path = os.path.join(BASE_DIR, "outputs", "report.pdf")
        generate_pdf_with_images(img1, table_img, pdf_path)

        if not os.path.exists(pdf_path):
            print("❌ PDF 文件未生成！")
            return

        send_report_email_with_pdf(to_email, report)
        print(f"✅ 自动报告已发送至 {to_email}")
    except Exception as e:
        err_str = str(e)
        if "(-1, b'\\x00\\x00\\x00')" in err_str or "b'\\x00\\x00\\x00'" in err_str:
            print(f"✅: 自动报告已发送至 {to_email}, 但出现了可忽略警告！")
        else:
            print(f"❌ 自动发送失败: {e}")

def auto_send_report_from_config():
    config = load_auto_config()
    if config.get("enable_daily") and config.get("daily_email"):
        auto_send_report(config["daily_email"])

def setup_daily_scheduler():
    config = load_auto_config()
    if config.get("enable_daily") and config.get("daily_time") and config.get("daily_email"):
        schedule.every().day.at(config["daily_time"]).do(auto_send_report, to_email=config["daily_email"])
        print(f"⏰ 每日发送任务已安排：{config['daily_time']} → {config['daily_email']}")

def on_exit_send_if_enabled():
    config = load_auto_config()
    if config.get("enable_onexit") and config.get("daily_email"):
        auto_send_report(config["daily_email"])

def start_scheduler_loop():
    def loop():
        while True:
            schedule.run_pending()
            time.sleep(30)
    threading.Thread(target=loop, daemon=True).start()

# 注册退出钩子
atexit.register(on_exit_send_if_enabled)
