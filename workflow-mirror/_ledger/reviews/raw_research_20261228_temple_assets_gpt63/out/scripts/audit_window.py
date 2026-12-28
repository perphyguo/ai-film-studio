from pathlib import Path
p=Path(__file__).parent
code=(p/'audit.py').read_text(encoding='utf8').replace("('master','interiors','master_P3','interiors_P3','ritual')","('window',)").replace('asset_audit.json','window_audit.json').replace('五个工程','书窗补景工程')
exec(compile(code,'audit.py','exec'))
