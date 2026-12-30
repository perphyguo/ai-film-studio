# -*- coding: utf-8 -*-
import json, sys, time, urllib.request
sys.stdout.reconfigure(encoding='utf-8')
BASE = "http://127.0.0.1:8199"

def post(path, data):
    req = urllib.request.Request(BASE + path, data=json.dumps(data).encode('utf-8'),
                                 headers={'Content-Type': 'application/json'})
    return json.loads(urllib.request.urlopen(req, timeout=60).read().decode('utf-8'))

def get(path):
    return json.loads(urllib.request.urlopen(BASE + path, timeout=60).read().decode('utf-8'))

# 0) 确认节点已注册且入参结构正确
info = get("/object_info/OurModelBridge")
if "OurModelBridge" not in info:
    print("NODE_MISSING", str(info)[:400]); sys.exit(2)
print("NODE_INFO_KEYS", sorted(info.keys()))
print("REQUIRED", sorted(info["OurModelBridge"]["input"]["required"].keys()))
print("OPTIONAL", sorted(info["OurModelBridge"]["input"].get("optional", {}).keys()))
print("OUTPUT", info["OurModelBridge"]["output"], info["OurModelBridge"]["output_name"])

PROMPT = (
    "中国古装剧电影级场景概念图，9:16 竖构图。唐代古寺普救寺山门与门前石阶，清晨薄雾，"
    "晨光从右侧斜照，青瓦木门，两侧松柏，石板路上有淡淡湿气反光，远处钟楼轮廓隐约可见。"
    "无人物，无文字，无水印。写实电影摄影质感，35mm，浅景深，柔和自然光，胶片颗粒。"
)

prompt = {
    "1": {"class_type": "OurModelBridge", "inputs": {
        "prompt": PROMPT,
        "aspect_ratio": "9:16",
        "image_size": "1K",
        "model": "gemini-nano-banana-3",
        "filename_prefix": "bridge_trial",
    }},
    "2": {"class_type": "SaveImage", "inputs": {
        "filename_prefix": "bridge_trial_save", "images": ["1", 0],
    }},
}

t0 = time.time()
r = post("/prompt", {"prompt": prompt, "client_id": "ourmodel-bridge-trial"})
pid = r.get("prompt_id")
print("prompt_id", pid, "node_errors", r.get("node_errors"), "elapsed", round(time.time()-t0, 1))
for _ in range(200):
    time.sleep(3)
    h = get("/history/" + pid)
    if pid in h:
        st = h[pid].get("status", {})
        print("status", st.get("status_str"), "completed", st.get("completed"), "elapsed", round(time.time()-t0, 1))
        for m in st.get("messages", []):
            if m[0] in ("execution_error", "execution_interrupted"):
                print("ERR", str(m[1])[:800])
        for nid, out in h[pid].get("outputs", {}).items():
            print("OUT node", nid, json.dumps(out, ensure_ascii=False))
        break
else:
    print("TIMEOUT", str(get("/queue"))[:400])
