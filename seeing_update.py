import time
import json
import random
from datetime import datetime, timezone

path = "WebPage/data/seeing_data.json"

while True:
    # ✅ 模拟一个 seeing 值（后续可改为真实读取）
    current_seeing = round(random.uniform(0.5, 2.5), 2)

    # ✅ 当前 UTC 时间
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
    new_record = {"time": now, "seeing": current_seeing}

    # ✅ 读取旧数据（如果存在）
    try:
        with open(path, "r", encoding="utf-8") as f:
            records = json.load(f)
            if not isinstance(records, list):
                print("⚠️ 非列表格式，重置为空列表")
                records = []
    except:
        records = []

    # ✅ 添加记录 + 截断为最多 300 条
    records.append(new_record)
    records = records[-300:]

    # ✅ 保存
    with open(path, "w", encoding="utf-8") as f:
        json.dump(records, f, ensure_ascii=False)

    print(f"[✓] 记录视宁度: {current_seeing} at {now}")
    time.sleep(1)
