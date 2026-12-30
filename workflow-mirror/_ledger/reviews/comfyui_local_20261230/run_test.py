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
prompt = {
  "3": {"class_type": "KSampler", "inputs": {"seed": 20261230, "steps": 12, "cfg": 7.0,
        "sampler_name": "euler", "scheduler": "normal", "denoise": 1.0,
        "model": ["4", 0], "positive": ["6", 0], "negative": ["7", 0], "latent_image": ["5", 0]}},
  "4": {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": "v1-5-pruned-emaonly.safetensors"}},
  "5": {"class_type": "EmptyLatentImage", "inputs": {"width": 512, "height": 512, "batch_size": 1}},
  "6": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["4", 1],
        "text": "cinematic film still, ancient Chinese scholar in a pale blue robe standing in a temple corridor, soft daylight, 35mm, shallow depth of field, film grain"}},
  "7": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["4", 1],
        "text": "cartoon, anime, watercolor, blurry, low quality, deformed, extra limbs"}},
  "8": {"class_type": "VAEDecode", "inputs": {"samples": ["3", 0], "vae": ["4", 2]}},
  "9": {"class_type": "SaveImage", "inputs": {"filename_prefix": "local_comfy_test", "images": ["8", 0]}},
}
t0 = time.time()
r = post("/prompt", {"prompt": prompt, "client_id": "local-comfyui-test"})
pid = r.get("prompt_id")
print("prompt_id", pid, "queued_at", round(time.time()-t0, 1))
for _ in range(180):
    time.sleep(2)
    h = get("/history/" + pid)
    if pid in h:
        st = h[pid].get("status", {})
        print("status", st.get("status_str"), "completed", st.get("completed"), "elapsed", round(time.time()-t0, 1))
        for m in st.get("messages", []):
            if m[0] in ("execution_error", "execution_interrupted"):
                print("ERR", str(m[1])[:600])
        for nid, out in h[pid].get("outputs", {}).items():
            for im in out.get("images", []):
                print("IMAGE", im)
        break
else:
    print("TIMEOUT")
    print(str(get("/queue"))[:400])
