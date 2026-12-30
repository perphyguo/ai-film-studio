# -*- coding: utf-8 -*-
import json, sys, time, shutil, urllib.request
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8')
BASE = "http://127.0.0.1:8199"
ROOT = Path("D:/漫剧/03_西厢记/21集_工作流/_ledger/reviews/comfyui_bridge_trial_20261230")
REF_SRC = Path("D:/漫剧/03_西厢记/21集_工作流/00_全剧/drafts/C3_场景与道具/renders_T6_EP01_山门至廊下/WM-S05-01_廊下双人中景.png")

def post(path, data):
    req = urllib.request.Request(BASE + path, data=json.dumps(data).encode('utf-8'),
                                 headers={'Content-Type': 'application/json'})
    return json.loads(urllib.request.urlopen(req, timeout=60).read().decode('utf-8'))

def get(path):
    return json.loads(urllib.request.urlopen(BASE + path, timeout=60).read().decode('utf-8'))

ref_name = "ref_WM_S05_01.png"
shutil.copyfile(REF_SRC, ROOT / "in" / ref_name)

PROMPT = (
    "严格沿用参考白模图的机位、构图、透视、红柱位置、柱础、廊道纵深、光线方向与两人站位："
    "画左灰衣青年僧人法聪、画右蓝衣书生张生，二人在唐代古寺前廊交谈，法聪略偏左、张生面向画右廊角。"
    "把灰盒白模转成写实电影摄影画面：朱红漆木柱与石柱础、青灰砖石廊道、廊外苍松与院墙、"
    "清晨阳光从右侧斜射在廊柱与地面形成长条光斑，柔和自然光，35mm 电影镜头，浅景深，胶片颗粒。"
    "人物穿唐代素色僧袍与淡蓝书生直裰，面容自然，无文字，无水印。"
)

prompt = {
    "1": {"class_type": "LoadImage", "inputs": {"image": ref_name}},
    "2": {"class_type": "OurModelBridge", "inputs": {
        "prompt": PROMPT,
        "aspect_ratio": "16:9",
        "image_size": "1K",
        "model": "gemini-nano-banana-3",
        "filename_prefix": "bridge_ref_trial",
        "ref_image": ["1", 0],
    }},
    "3": {"class_type": "SaveImage", "inputs": {
        "filename_prefix": "bridge_ref_trial_save", "images": ["2", 0],
    }},
}

t0 = time.time()
r = post("/prompt", {"prompt": prompt, "client_id": "ourmodel-bridge-ref-trial"})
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
