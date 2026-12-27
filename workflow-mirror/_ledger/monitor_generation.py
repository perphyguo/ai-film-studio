#!/usr/bin/env python3
# 只读监控：Gemini 生图流程 + L1-L4 门禁"可查项"
# 用法：
#   python monitor_generation.py --init    建立/重置基线
#   python monitor_generation.py           出一次监控报告
#   python monitor_generation.py --db ID   深挖某个会话 DB 的关键词命中
# 不读、不打印任何 API 密钥值；只报告关键词是否出现。
import os, re, sys, json, subprocess, time
from pathlib import Path
from datetime import datetime

ROOT = Path(r"D:\漫剧\03_西厢记\21集_工作流")
LEDGER = ROOT / "_ledger"
BASELINE = LEDGER / "monitor_baseline.json"
LEDGER_MD = LEDGER / "生图路由账本.md"
AGY_DB_DIR = Path(r"C:\Users\acer\.gemini\antigravity\conversations")
WATCH_DIRS = [
    ROOT / "00_全剧" / "drafts",
    ROOT / "00_全剧" / "approved",
    ROOT / "render",
    Path(r"D:\漫剧\03_西厢记\西厢记_红果漫剧\_bootcamp"),
]
IMG_EXT = {".jpg", ".jpeg", ".png", ".webp"}
MAX_DB_BYTES = 80 * 1024 * 1024

QUOTA_STRONG = ["HTTP 429", "HTTP Error 429", "Too Many Requests", "配额", "冷却", "额度", "5 小时", "5小时"]
QUOTA_WEAK = ["429", "quota", "rate limit"]
BUILTIN_KEYS = ["内置生图", "内置 banana", "内置模型", "Nano Banana"]
API_STRONG = ["GEMINI_API_KEY", ".env.gemini", "nb3_api_gen", "generativelanguage.googleapis.com"]
API_WEAK = ["gemini-nano-banana-3", "generateContent", "nano-banana-pro"]
OUT_KEYS = ["5panel", "C2_定妆", "角色卡", "五格"]


def sh(args, timeout=60):
    try:
        r = subprocess.run(args, capture_output=True, text=True, timeout=timeout,
                           encoding="utf-8", errors="replace")
        return (r.stdout or "").strip()
    except Exception as e:
        return f"<cmd failed: {type(e).__name__}>"


def usage():
    return sh(["agy", "usage"])


def conv_list():
    return sh(["agy", "conversations", "list"])


def db_snapshot():
    out = {}
    if AGY_DB_DIR.exists():
        for p in AGY_DB_DIR.glob("*.db"):
            try:
                s = p.stat()
                out[p.name] = [s.st_size, round(s.st_mtime, 2)]
            except OSError:
                pass
    return out


def img_snapshot():
    out = {}
    for d in WATCH_DIRS:
        if not d.exists():
            continue
        for p in d.rglob("*"):
            if p.is_file() and p.suffix.lower() in IMG_EXT:
                try:
                    s = p.stat()
                    out[str(p)] = [s.st_size, round(s.st_mtime, 2)]
                except OSError:
                    pass
    return out


def scan_db_text(p):
    """只查关键词是否出现，不还原也不打印任何凭据值。"""
    try:
        if p.stat().st_size > MAX_DB_BYTES:
            return {"skipped_large": True, "hits": {}}
        data = p.read_bytes()
    except OSError as e:
        return {"error": str(e), "hits": {}}
    txt = data.decode("utf-8", errors="ignore")
    low = txt.lower()
    hits = {}
    for group, keys in (("quota", QUOTA_STRONG + QUOTA_WEAK), ("builtin", BUILTIN_KEYS),
                        ("api", API_STRONG + API_WEAK), ("output", OUT_KEYS)):
        found = [k for k in keys if k.lower() in low]
        if found:
            hits[group] = found
    strong = {g: [k for k in hits.get(g, []) if k in
                   (QUOTA_STRONG if g == "quota" else API_STRONG if g == "api" else [])]
              for g in ("quota", "api")}
    return {"hits": hits, "strong": strong, "bytes": len(data)}


def ledger_flags():
    if not LEDGER_MD.exists():
        return ["账本文件缺失"]
    flags, records = [], 0
    lines = LEDGER_MD.read_text(encoding="utf-8").splitlines()
    for i, ln in enumerate(lines):
        if "`" in ln or ln.lstrip().startswith(">"):
            continue
        if re.search(r"channel\s*[:：]\s*api\b", ln, re.I):
            records += 1
            if not re.search(r"reason\s*[:：]\s*\S+", ln, re.I):
                flags.append(f"L3 未过闸：第{i+1}行 channel=api 但无 reason")
    has_switch = any(("授权人" in ln and "暂无" not in ln) for ln in lines)
    return {"flags": flags, "api_records": records, "switch_authorized": has_switch}


def write_baseline():
    b = {"created": datetime.now().isoformat(timespec="seconds"),
         "usage": usage(), "conversations": conv_list(),
         "db": db_snapshot(), "images": img_snapshot()}
    BASELINE.write_text(json.dumps(b, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"基线已写入 {BASELINE}")
    print(f"  会话 DB {len(b['db'])} 个 / 图片 {len(b['images'])} 张")
    print("  agy usage:\n" + "\n".join("    " + x for x in b["usage"].splitlines()))
    return b


def report():
    if not BASELINE.exists():
        print("无基线，请先跑 --init")
        return
    b = json.loads(BASELINE.read_text(encoding="utf-8"))
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"=== 生图流程监控  {now}  基线 {b['created']} ===")

    u = usage()
    print("\n[额度]")
    for line in u.splitlines():
        print("  " + line)
    print("  基线：" + " | ".join(b["usage"].splitlines()))

    cl = conv_list()
    n_old = len(re.findall(r"^\s*[0-9a-f]{8}-", b["conversations"], re.M))
    n_new = len(re.findall(r"^\s*[0-9a-f]{8}-", cl, re.M))
    print(f"\n[会话] agy 保存会话 {n_old} → {n_new}")

    dbs, imgs = db_snapshot(), img_snapshot()
    changed = [k for k, v in dbs.items() if k not in b["db"] or b["db"][k] != v]
    print(f"[会话 DB] {len(b['db'])} → {len(dbs)}；变化/新增 {len(changed)}")
    for k in sorted(changed, key=lambda x: -dbs[x][1])[:8]:
        print(f"    {k}  {dbs[k][0]:,}B")

    suspect = {}
    for k in changed:
        r = scan_db_text(AGY_DB_DIR / k)
        if r.get("hits"):
            suspect[k] = r
    if suspect:
        print("  关键词命中（只列名，不列值）：")
        for k, r in suspect.items():
            for g, keys in r["hits"].items():
                tag = "!" if keys and any(x in r["strong"].get(g, []) for x in keys) else " "
                print(f"    {k[:12]} [{g}{tag}] {', '.join(keys)}")
        print("  （带 ! 者为强信号：具体配额话术 / 具体 API 凭据名或端点）")

    new_imgs = [(k, v) for k, v in imgs.items()
                if k not in b["images"] or b["images"][k] != v]
    print(f"\n[产出图] 基线 {len(b['images'])} 张；新增/变化 {len(new_imgs)}")
    for k, v in sorted(new_imgs, key=lambda x: -x[1][1])[:20]:
        ts = datetime.fromtimestamp(v[1]).strftime("%m-%d %H:%M")
        print(f"    {ts}  {v[0]/1024:.0f}KB  {k}")

    lg = ledger_flags()
    print("\n[门禁判定]")
    if isinstance(lg, list):
        for f in lg:
            print("  红 " + f)
    else:
        for f in lg["flags"]:
            print("  红 " + f)
        print(f"  账本 api 批次 {lg['api_records']} 条；切换已授权：{lg['switch_authorized']}")

    quota_seen = any(r["strong"].get("quota") for r in suspect.values())
    api_seen = any(r["strong"].get("api") for r in suspect.values())
    builtin_seen = any("builtin" in r["hits"] for r in suspect.values())
    lg2 = ledger_flags()
    authorized = lg2.get("switch_authorized", False) if isinstance(lg2, dict) else False
    if api_seen and not authorized:
        print("  红 疑似绕过 L1：会话出现具体 API 凭据/端点强信号，但账本无授权切换记录 → 需人工核")
    elif quota_seen:
        print("  黄 检测到额度/冷却强信号 → 按 L2 应贴回原始报错并由用户一次性授权")
    elif builtin_seen:
        print("  绿 仅见内置通道痕迹，未见强 API 切换信号")
    else:
        print("  — 无强信号（可能尚未开跑，或 DB 正文为编码块）")
    print("\n说明：DB 正文为 protobuf 式编码，关键词命中是启发式旁证；L3 账本校验才是硬阻断。")


if __name__ == "__main__":
    if "--init" in sys.argv:
        write_baseline()
    elif "--db" in sys.argv:
        i = sys.argv.index("--db")
        print(json.dumps(scan_db_text(AGY_DB_DIR / sys.argv[i + 1]), ensure_ascii=False, indent=1))
    else:
        report()
