import os
import yaml
import time
import json
from flask import Flask
from core import core_bp
from main import main_bp
from flask import jsonify
from subpage import sub_bp
from flask import send_file
from threading import Thread
from datetime import datetime
from resample_seeing import resample_seeing
from fits_to_png_converter import get_latest_fits_png_bytes
from fits_to_png_converter import convert_latest_fits_to_png
from auto_send import setup_daily_scheduler, start_scheduler_loop
from weather_check import check_weather_and_decide, clean_old_weather_records

app = Flask(__name__, template_folder="templates", static_folder="static")
app.register_blueprint(core_bp, url_prefix="/")
app.register_blueprint(main_bp, url_prefix="/main")
app.register_blueprint(sub_bp, url_prefix="/sub")

def start_background_threads():
    def weather_loop():
        config = yaml.safe_load(open("config/config.yaml", encoding="utf-8"))
        while True:
            try:
                check_weather_and_decide(config)
                clean_old_weather_records(hours=24)
            except Exception as e:
                print("[天气采集异常]", e)
            time.sleep(60)

    Thread(target=weather_loop, daemon=True).start()

    # ✅ 自动发送功能，必须在后台线程中调度
    setup_daily_scheduler()
    Thread(target=start_scheduler_loop, daemon=True).start()

def load_latest_weather_record():
    path = "data/weather_data.json"
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        if not data:
            return {}
        latest = data[-1]
        time_str = latest.get("time", "")
        dt = datetime.strptime(time_str, "%Y-%m-%d %H:%M:%S")
        latest["date"] = dt.strftime("%Y-%m-%d")
        latest["time"] = dt.strftime("%H:%M:%S")
        latest["hum"] = latest.get("humidity")
        latest["wind"] = latest.get("wind_speed")
        latest["wind_dir"] = latest.get("wind_deg")
        latest["uv"] = "0 index"
        latest["dew_point"] = "--"
        latest["solar_radiation"] = "0 W/m²"
        return latest
    except Exception as e:
        print("⚠️ 加载 weather_data.json 失败:", e)
        return {}
    
def start_background_threads():
    def weather_loop():
        config = yaml.safe_load(open("config/config.yaml", encoding="utf-8"))
        while True:
            try:
                check_weather_and_decide(config)
                clean_old_weather_records(hours=24)
            except Exception as e:
                print("[天气采集异常]", e)
            time.sleep(60)

    def seeing_resample_loop():
        while True:
            try:
                resample_seeing()
            except Exception as e:
                print("[视宁度重采样失败]", e)
            time.sleep(60)  # 每分钟运行一次

    Thread(target=weather_loop, daemon=True).start()
    Thread(target=seeing_resample_loop, daemon=True).start()  # ✅ 加入新线程
    setup_daily_scheduler()
    Thread(target=start_scheduler_loop, daemon=True).start()

@app.route("/api/latest_image.png")
def serve_latest_image_png():
    buf, mtime = get_latest_fits_png_bytes()
    if buf:
        return send_file(buf, mimetype='image/png')
    else:
        return "No FITS image found", 404

@app.route("/api/weather_realtime")
def get_realtime_weather():
    try:
        with open("WebPage/data/weather_data.json", "r", encoding="utf-8") as f:
            data = json.load(f)
        return jsonify(data)
    except Exception as e:
        return jsonify({"temp": None, "humidity": None, "clouds": None, "error": str(e)})
    
@app.route("/api/seeing_realtime")
def get_latest_seeing_and_history():
    try:
        with open("WebPage/data/seeing_data.json", "r", encoding="utf-8") as f:
            data = json.load(f)
            latest = data[-1] if data else {}
            history = data[-300:] if len(data) > 300 else data
            return jsonify({
                "seeing": latest.get("seeing", None),
                "history": history
            })
    except Exception as e:
        return jsonify({
            "seeing": None,
            "history": [],
            "error": str(e)
        })

@app.route("/api/qvis_realtime")
def get_realtime_qvis():
    try:
        with open("data/qvis_mean_log.json", "r", encoding="utf-8") as f:
            data = json.load(f)
        return jsonify(data)
    except Exception as e:
        return jsonify({"qvis": None, "error": str(e)})

if __name__ == "__main__":
    start_background_threads()
    app.run(debug=True, port=5000)
