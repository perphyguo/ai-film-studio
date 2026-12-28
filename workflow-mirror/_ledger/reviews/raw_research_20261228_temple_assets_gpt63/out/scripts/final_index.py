from pathlib import Path
p=Path(__file__).parent
code=(p/'inventory.py').read_text(encoding='utf8').split("if __name__==")[0]
code=code.replace("audit=read('logs/asset_audit.json')","audit=read('logs/asset_audit.json')|read('logs/window_audit.json')").replace("else 'ritual' if","else 'window' if p.stem.endswith(('润纸窥窗','七弦夜窗')) else 'ritual' if")
exec(compile(code,'inventory.py','exec'))
