import json
import os
from datetime import datetime, timedelta
import pandas as pd

# 原始 1 秒记录路径
SOURCE_PATH = "WebPage/data/seeing_data.json"

# 重采样后的保存路径
OUTPUT_PATH = "WebPage/data/seeing_resampled.json"

# 每次最多保留 N 条（对应 N × 30 分钟）
MAX_RECORDS = 100

def resample_seeing():
    if not os.path.exists(SOURCE_PATH):
        print("⚠️ 未找到 seeing_data.json")
        return

    with open(SOURCE_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)
    
    if not data:
        print("⚠️ seeing_data 为空")
        return

    df = pd.DataFrame(data)
    df['time'] = pd.to_datetime(df['time'])
    df.set_index('time', inplace=True)

    # 使用 30 分钟重采样并计算平均值
    resampled = df['seeing'].resample("30min").mean().dropna().reset_index()

    # 保留最近 MAX_RECORDS 条记录
    resampled = resampled.tail(MAX_RECORDS)

    # 转换时间为字符串
    resampled['time'] = resampled['time'].dt.strftime("%Y-%m-%d %H:%M:%S")

    # 保存
    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        json.dump(resampled.to_dict(orient="records"), f, ensure_ascii=False, indent=2)

    print(f"[✓] Seeing 已重采样并保存到 {OUTPUT_PATH}, 共 {len(resampled)} 条")

if __name__ == "__main__":
    resample_seeing()
