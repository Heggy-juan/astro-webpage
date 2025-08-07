# ui_dashboard.py
import os
import json
import pytz
import pandas as pd
from datetime import datetime, timedelta
from collections import defaultdict
from flask import render_template
import plotly.graph_objs as go
import plotly.offline as pyo

def load_weather_data(weather_path, hours=8):
    if not os.path.exists(weather_path):
        return pd.DataFrame([])
    with open(weather_path, "r", encoding="utf-8") as f:
        try:
            raw = json.load(f)
        except:
            return pd.DataFrame([])
    df = pd.DataFrame(raw)
    if "time" not in df.columns:
        return pd.DataFrame([])
    df["time"] = pd.to_datetime(df["time"], errors="coerce")
    df = df.dropna(subset=["time"])
    df["time"] = df["time"].dt.tz_localize("Asia/Shanghai", ambiguous="NaT", nonexistent="NaT")
    now = datetime.now(pytz.timezone("Asia/Shanghai"))
    cutoff = now - timedelta(hours=hours)
    df = df[df["time"] >= cutoff]

    value_cols = [col for col in df.columns if col != "time"]
    for col in value_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df = df.dropna(how="all", subset=value_cols)
    df = df.sort_values("time")
    return df

def render_dashboard_page(weather_path, qvis_mean_path, qvis_time_path):
    df_orig = load_weather_data(weather_path, hours=8)
    if df_orig.empty:
        return "⚠️ 当前天气数据为空，请稍后刷新页面。"

    last = df_orig.iloc[-1]
    latest_temp = last.get("temp", "--")
    latest_humidity = last.get("humidity", "--")
    latest_clouds = last.get("clouds", "--")

    try:
        with open(qvis_mean_path, "r", encoding="utf-8") as f:
            qvis_mean_data = json.load(f)
        latest_qvis = qvis_mean_data[-1]["mean_qvis"] if qvis_mean_data else "-"
    except:
        latest_qvis = "-"

    numeric_cols = df_orig.select_dtypes(include="number").columns.tolist()
    df = df_orig[["time"] + numeric_cols].set_index("time").resample("10min").mean().reset_index()

    weather_data = df.to_dict(orient="records")
    times = [d["time"].strftime("%H:%M") for d in weather_data]
    temps = [d.get("temp", None) for d in weather_data]
    humidity = [d.get("humidity", None) for d in weather_data]
    clouds = [d.get("clouds", None) for d in weather_data]

    traces_weather = [
        go.Scatter(x=times, y=temps, mode="lines+markers", name="温度 (°C)", line=dict(color='#e74c3c', width=2), marker=dict(size=8)),
        go.Scatter(x=times, y=humidity, mode="lines+markers", name="湿度 (%)", line=dict(color='#3498db', width=2), marker=dict(size=8)),
        go.Scatter(x=times, y=clouds, mode="lines+markers", name="云量 (%)", line=dict(color='#f39c12', width=2), marker=dict(size=8)),
    ]
    fig_weather = go.Figure(data=traces_weather)
    fig_weather.update_layout(
        title="🌤 实时气象记录", height=400,
        hovermode="x unified",
        plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)'
    )
    plot_div = pyo.plot(fig_weather, output_type="div", include_plotlyjs=False)

    # ================= Qvis 均值曲线 =================
    div1 = ""
    try:
        with open(qvis_mean_path, "r", encoding="utf-8") as f:
            qvis_mean_data = json.load(f)
        if qvis_mean_data:
            sorted_items = sorted({d["time"]: d["mean_qvis"] for d in qvis_mean_data}.items())
            x, y = zip(*sorted_items)
            fig1 = go.Figure([go.Scatter(x=x, y=y, mode="lines+markers", name="Qvis 均值")])
            fig1.update_layout(title="📈 Qvis 均值变化趋势", height=400)
            div1 = pyo.plot(fig1, output_type="div", include_plotlyjs=False)
    except:
        pass

    # ================= Qvis 各区域曲线 =================
    div2 = ""
    try:
        with open(qvis_time_path, "r", encoding="utf-8") as f:
            qvis_time_data = json.load(f)
        if qvis_time_data:
            pix_data = defaultdict(lambda: {"time": [], "Qvis": []})
            for entry in qvis_time_data:
                pix = entry["pix"]
                pix_data[pix]["time"].append(entry["time"])
                pix_data[pix]["Qvis"].append(entry["Qvis"])
            fig2 = go.Figure()
            colors = ['#3498db', '#e74c3c', '#2ecc71', '#f39c12', '#9b59b6', '#1abc9c']
            buttons = []
            pix_list = list(pix_data.keys())
            for i, pix in enumerate(pix_list):
                fig2.add_trace(go.Scatter(
                    x=pix_data[pix]["time"], y=pix_data[pix]["Qvis"], mode="lines+markers",
                    name=f"区域 {pix}", visible=(i == 0),
                    line=dict(color=colors[i % len(colors)], width=2)
                ))
            for i, pix in enumerate(pix_list):
                visibility = [j == i for j in range(len(pix_list))]
                buttons.append(dict(label=f"区域 {pix}", method="update",
                    args=[{"visible": visibility}, {"title": f"🧭 Qvis 时间变化图 - 区域 {pix}"}]))
            buttons.insert(0, dict(label="显示全部", method="update",
                args=[{"visible": [True]*len(pix_list)}, {"title": "🧭 各区域 Qvis 随时间变化"}]))
            fig2.update_layout(
                updatemenus=[dict(buttons=buttons, active=0)],
                title="🧭 各区域 Qvis 随时间变化", height=400
            )
            div2 = pyo.plot(fig2, output_type="div", include_plotlyjs=False)
    except:
        pass
    
    return {
        "plot_div": plot_div,
        "div1": div1,
        "div2": div2,
        "latest_temp": latest_temp,
        "latest_humidity": latest_humidity,
        "latest_clouds": latest_clouds,
        "latest_qvis": latest_qvis,
    }
