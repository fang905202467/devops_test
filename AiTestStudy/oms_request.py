import json
import time
import uuid
from datetime import datetime
from pathlib import Path
from urllib.parse import urlencode

import requests

URL = "https://omssit.jusdaglobal.com/oms/transfer/pre"
JSON_FILE = Path(__file__).parent / "oms_transport_do.json"

with JSON_FILE.open(encoding="utf-8") as f:
    content = json.load(f)

# 刷新动态字段，避免重复下单
timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
content["docId"] = str(uuid.uuid4())
content["docDT"] = int(time.time() * 1000)

order_info = content["data"]["orderList"]["orderInfo"][0]
order_info["customerOrderCode"] = order_info["customerOrderCode"].replace(
    "{{$timestamp}}", timestamp
)

content_json = json.dumps(content, ensure_ascii=False, indent=4)
payload = urlencode(
    {
        "msgType": "OMS_TRANSPORT_DO",
        "content": content_json,
    }
)

headers = {
    "Content-Type": "application/x-www-form-urlencoded",
}

response = requests.post(URL, headers=headers, data=payload, timeout=120)

print(f"HTTP {response.status_code}")
print(response.text)
