"""Poll LumaCraft get_video on the SCNet main session until terminal."""
import json
import os
import re
import sys
import time

import scnet_agent as A


def get_video_once(req):
    msg = ("只调用一次光影智创连接器的 mcp__connector-lumacraft__get_video 工具，参数 {\"requestRef\":\"" + req + "\"}。"
           "仅把工具返回的原始 JSON 输出，不要任何解释。")
    d = A.send(msg, mcp=["connector-lumacraft"], timeout=60)
    if not (d and d.get("ok")):
        return None, "send_failed"
    d2 = A.wait_idle()
    msgs = d2["result"]["messages"]
    m = msgs[-1]
    texts = []
    for b in m.get("blocks", []):
        if b.get("type") == "toolCall" and "get_video" in (b.get("name") or ""):
            res = b.get("result") or {}
            for c in res.get("content", []):
                texts.append(str(c.get("text", "")))
        elif b.get("type") == "text":
            texts.append(b.get("text", ""))
    joined = "\n".join(texts)
    mj = re.search(r"\{.*\}", joined, re.S)
    if not mj:
        return None, joined[:300]
    try:
        return json.loads(mj.group(0)), joined
    except Exception:
        return None, joined[:300]


def main():
    req = sys.argv[1]
    outdir = sys.argv[2]
    polls = int(sys.argv[3]) if len(sys.argv) > 3 else 30
    gap = int(sys.argv[4]) if len(sys.argv) > 4 else 35
    for i in range(polls):
        time.sleep(gap if i else 8)
        j, raw = get_video_once(req)
        stamp = time.strftime("%H:%M:%S")
        if j is None:
            print(stamp, "POLL", i, "NO_JSON", str(raw)[:160], flush=True)
            continue
        status = j.get("status")
        progress = j.get("progress")
        print(stamp, "POLL", i, "status=", status, "progress=", progress,
              "next=", j.get("nextPollInSeconds"), flush=True)
        if status in ("completed", "failed", "cancelled"):
            with open(os.path.join(outdir, "luma_status_final.json"), "w", encoding="utf-8") as fh:
                json.dump(j, fh, ensure_ascii=False, indent=2)
            print("TERMINAL", status, flush=True)
            if status == "completed" and j.get("videoUrl"):
                u = j["videoUrl"]
                ok = u.startswith("https://lumacraft.scnet.cn:40006/api/videos/watermarked/")
                with open(os.path.join(outdir, "luma_video_url.txt"), "w", encoding="utf-8") as fh:
                    fh.write(u)
                print("URL_OK", ok, "LEN", len(u), flush=True)
            else:
                print("FINAL_JSON", json.dumps(j, ensure_ascii=False)[:1200], flush=True)
            return
    print("STILL_RUNNING", flush=True)


if __name__ == "__main__":
    main()
