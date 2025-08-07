
import os
import yaml
import time
import json
import pytz
import requests
from datetime import datetime, timedelta

# ========== 配置加载 ==========
def load_path_config(section):
    with open("config/path_config.yaml", 'r', encoding='utf-8') as f:
        return yaml.safe_load(f)[section]

def load_config(path='config/config.yaml'):
    with open(path, 'r', encoding='utf-8') as f:
        return yaml.safe_load(f)

# ========== 路径和全局参数 ==========
path_cfg = load_path_config("weather_check")
DATA_FILE = os.path.abspath(path_cfg["data_file"])
print("DATA_FILE:", DATA_FILE)

MAX_RECORDS = 480

# ========== 天气API采集 ==========
def get_weather(api_key, lat, lon):
    url = f"https://api.openweathermap.org/data/2.5/weather?lat={lat}&lon={lon}&appid={api_key}&units=metric"
    response = requests.get(url)
    data = response.json()
    raw_dir = os.path.dirname(DATA_FILE)
    latest_raw_path = os.path.join(raw_dir, "latest_weather_raw.json")
    with open(latest_raw_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    return data

def print_weather_info(data):
    print("\n📡 当前气象信息（来自 OpenWeatherMap）")
    print(f"🏙 城市: {data.get('name', '-')}")
    print(f"📝 天气类型: {data.get('weather', [{}])[0].get('main', '-')}")
    print(f"📝 天气描述: {data.get('weather', [{}])[0].get('description', '-')}")

    print(f"🌡 当前温度: {data['main'].get('temp', '-')} °C")
    print(f"🤒 体感温度: {data['main'].get('feels_like', '-')} °C")
    print(f"🌡 最低温度: {data['main'].get('temp_min', '-')} °C")
    print(f"🌡 最高温度: {data['main'].get('temp_max', '-')} °C")

    print(f"💧 湿度: {data['main'].get('humidity', '-')} %")
    print(f"📈 气压: {data['main'].get('pressure', '-')} hPa")
    print(f"📉 海平面气压: {data['main'].get('sea_level', '-')} hPa")
    print(f"📉 地面气压: {data['main'].get('grnd_level', '-')} hPa")

    print(f"☁️ 云量: {data.get('clouds', {}).get('all', '-')} %")
    print(f"🌫 能见度: {data.get('visibility', '-')} m")

    print(f"🌬 风速: {data.get('wind', {}).get('speed', '-')} m/s")
    print(f"📐 风向: {data.get('wind', {}).get('deg', '-')}°")
    print(f"🔼 阵风: {data.get('wind', {}).get('gust', '-')} m/s")

    try:
        print(f"🌅 日出: {datetime.fromtimestamp(data['sys']['sunrise']).strftime('%H:%M:%S')}")
        print(f"🌇 日落: {datetime.fromtimestamp(data['sys']['sunset']).strftime('%H:%M:%S')}")
    except:
        print("🌅🌇 日出日落信息解析失败")
    
    print("✅ 完整气象信息打印完毕\n")

# ========== 数据保存 ==========
from dateutil.parser import parse as parse_dt

from dateutil.parser import parse as parse_dt

def save_weather_to_file(data):
    os.makedirs(os.path.dirname(DATA_FILE), exist_ok=True)
    tz = pytz.timezone("Asia/Shanghai")
    now = datetime.now(tz)
    local_time = now.strftime("%Y-%m-%d %H:%M:%S")
    cutoff_dt = now - timedelta(hours=24)

    record = {
        "time": local_time,
        "temp": data["main"].get("temp"),
        "feels_like": data["main"].get("feels_like"),
        "temp_min": data["main"].get("temp_min"),
        "temp_max": data["main"].get("temp_max"),
        "humidity": data["main"].get("humidity"),
        "pressure": data["main"].get("pressure"),
        "sea_level": data["main"].get("sea_level"),
        "grnd_level": data["main"].get("grnd_level"),
        "clouds": data.get("clouds", {}).get("all"),
        "visibility": data.get("visibility"),
        "wind_speed": data.get("wind", {}).get("speed"),
        "wind_deg": data.get("wind", {}).get("deg"),
        "wind_gust": data.get("wind", {}).get("gust"),
        "dt": data.get("dt"),
        "sunrise": data.get("sys", {}).get("sunrise"),
        "sunset": data.get("sys", {}).get("sunset"),
    }

    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                records = json.load(f)
        except:
            records = []
    else:
        records = []

    records.append(record)

    def is_recent(entry):
        try:
            dt = parse_dt(entry.get("time", ""))
            if dt.tzinfo is None:
                dt = tz.localize(dt)
            return dt >= cutoff_dt
        except:
            return False

    records = [r for r in records if is_recent(r)]
    records = records[-MAX_RECORDS:]

    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(records, f, indent=2, ensure_ascii=False)
    print(f"✅ 已保存数据（共 {len(records)} 条），路径: {DATA_FILE}")

# ========== DeepSeek API ==========
def ask_deepseek(api_key, model, url, data):
    prompt = (
        "你是一位天文观测专家。我现在准备进行一次深空观测，\
        请你判断当前天气是否适合观测，并仅回答“适合”或“不适合”。\n"
        f"- 天气描述：{data['weather'][0]['description']}\n"
        f"- 云量：{data['clouds']['all']}%\n"
        f"- 风速：{data['wind']['speed']} m/s\n"
        f"- 阵风：{data['wind'].get('gust', '-')} m/s\n"
        f"- 温度：{data['main']['temp']} °C\n"
        f"- 体感温度：{data['main']['feels_like']} °C\n"
        f"- 气压：{data['main']['pressure']} hPa\n"
        f"- 湿度：{data['main']['humidity']} %\n"
        f"- 能见度：{data.get('visibility', '-')} m"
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
    print("请求 DeepSeek API...")
    res = requests.post(url, headers=headers, json=body)
    print("状态码:", res.status_code)
    print("返回:", res.text)
    return res.json()['choices'][0]['message']['content'].strip()

# ========== 主流程 ==========
def check_weather_and_decide(config):
    wcfg = config['weather']
    dcfg = config['deepseek']
    weather = get_weather(wcfg['api_key'], wcfg['latitude'], wcfg['longitude'])
    print_weather_info(weather)
    save_weather_to_file(weather)
    # decision = ask_deepseek(dcfg['api_key'], dcfg['model'], dcfg['api_url'], weather)
    decision = "未使用deepseek"
    print("AI判断：", decision)
    return decision, weather

# ========== 数据清理 ==========
def clean_old_weather_records(hours=24):
    if not os.path.exists(DATA_FILE):
        return
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
    except Exception as e:
        print("⚠️ 数据读取失败，无法清理旧记录:", e)
        return

    tz = pytz.timezone("Asia/Shanghai")
    now = datetime.now(tz)
    cutoff = now - timedelta(hours=hours)

    def parse_local_time(s):
        try:
            dt = datetime.strptime(s, "%Y-%m-%d %H:%M:%S")
            return tz.localize(dt) if dt.tzinfo is None else dt.astimezone(tz)
        except Exception as e:
            print("⚠️ 时间格式解析失败:", e)
            return datetime.min.replace(tzinfo=tz)

    filtered = [
        row for row in data
        if parse_local_time(row.get("time", "")) >= cutoff
    ]
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(filtered, f, indent=2, ensure_ascii=False)
    print(f"🧹 已清理超出 {hours} 小时前的数据，剩余 {len(filtered)} 条")

# ====== 清理多余字段 ======
def remove_extra_weather_fields(json_path):
    fields_to_remove = [
        "city", "weather_main", "weather_desc", "weather_icon",
        "rain_1h", "rain_3h"
    ]

    if not os.path.exists(json_path):
        print("⚠️ 路径不存在:", json_path)
        return

    try:
        with open(json_path, "r", encoding="utf-8") as f:
            data = json.load(f)
    except Exception as e:
        print("⚠️ 加载失败:", e)
        return

    if not isinstance(data, list):
        print("⚠️ 数据格式错误：预期为 list。")
        return

    for entry in data:
        for field in fields_to_remove:
            entry.pop(field, None)  # 安全移除

    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    
    print(f"✅ 已清理字段：{fields_to_remove}，总记录数：{len(data)}")

if __name__ == "__main__":
    config = load_config()
    print("📍气象数据文件路径:", DATA_FILE)
    while True:
        try:
            check_weather_and_decide(config)
            remove_extra_weather_fields(DATA_FILE)
            clean_old_weather_records(hours=24)  # ✅ 每次采集后清理旧数据
        except Exception as e:
            print("⚠️ 获取天气失败：", e)
        time.sleep(60)

