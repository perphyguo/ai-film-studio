from pathlib import Path
import json,datetime
root=Path(__file__).resolve().parents[1]
def stamp():
    return datetime.datetime.now().isoformat(timespec='seconds')
def progress(t):
    with (root/'PROGRESS.md').open('a',encoding='utf8') as f:
        elapsed=(datetime.datetime.now()-datetime.datetime(2026,12,28,20,0)).total_seconds()/60
        f.write(f'\n- {stamp()} · 起读后 {elapsed:.1f} 分钟 · {t}\n')
def save(name,v):
    with (root/name).open('x',encoding='utf8') as f:json.dump(v,f,ensure_ascii=False,indent=2)
# id, name, dimensions or span, source, blocking, brief
data="""EXT-00|总平面|144 119 34|30 31 32 45|EP01 S04|四进与东西两路，另含南广场及远山
EXT-01|山门与阵前|18 7 9|31 45 131 580|EP01 S04,EP02 S01,EP06 S02,EP07 S01|南通官道，围门留场，双门转轴
EXT-02|中轴甬道与两廊|39 87 5|32 74 689|EP01 S04–05,EP02 S01,EP04 S01–04|两侧柱列可绕行
EXT-03|上方佛殿|24.8 12.4 18.9|30 31 32 58 98|EP01 S04–05,EP04 S01–04|绿琉璃四坡顶，八级踏跺
EXT-04|法堂|21 13 12|32|EP05 S02–03,EP06 S01/S03|中门高窗
EXT-05|方丈与客堂|34 9 9|31 49 63|EP02 S01–05,EP20 S04|客堂在东，廊前西望
EXT-06|钟楼|10 10 15|31 32 99 236 243|EP09 S02|上下檐，悬钟
EXT-07|罗汉堂|17 10 10|31 32|EP01 S04|偏东，朝南
EXT-08|香积厨|10 8 8|31 32 53|EP01 S04|东路近西，灶院
EXT-09|下方僧院|38 26 7|32 35 40 46 428|EP01 S04,EP02 S02|两列僧房与苔阶
EXT-10|斋堂|15 8 8|68|EP02 S05|厨房之东，独栋自定
EXT-11|西厢崔寓|42 45 9|39 45 53 61 63 495 700|EP01 S01,EP07 S02–04,EP08 S01–04,EP13 S01,EP14 S01–03,EP15 S01–04,EP18 S03–04,EP20 S03,EP21 S01–04|东院门、主廊、耳房下房、正厅内室、闺房、书院与闲阶
EXT-12|东墙角门与夹道|42 2.4 2.75|74 77 78 81 243 313 323 324 330 341 616|EP03 S01–03,EP09 S02–04,EP12 S01–04|东端双扉，蹬石在南
EXT-13|梨花深院|42 19 11|35 39 40 74 78 79 80 89 132 133 243 330 339 341 364 428|EP03 S01–03,EP09 S02–04,EP12 S01–04|太湖石、三炷香桌、曲栏池鸭、柳竹与花架
EXT-14|塔院与舍利塔|24 27 34|30 31 32 41 68|EP01 S04,EP02 S05|七层收分，院墙开门
EXT-15|寺墙与南轩|144 119 8|39 53 131 580|EP06 S02,EP07 S01|南轩取南列廊屋，墙线自定
INT-01|佛殿内|24 10 7.7|45 58 61 97 98 99 107 108 113 114 115|EP01 S05,EP04 S01–04|东高窗晨光，幡影与两列蒲团，西灵柩东法器
INT-02|法堂内|20.6 12.6 6|32|EP05 S03,EP06 S01/S03|阶上朝南，班末推进
INT-03|方丈内|11.6 8.6 4.6|31 49 63 68|EP02 S02–04|待客说茶，借房
INT-04|西厢正厅|13.6 9.6 5|45 63 473 495 700|EP01 S01,EP07 S02,EP08 S01–03,EP13 S01,EP15 S02–04,EP20 S03,EP21 S01–04|东西席与主位，厅心过盏、跪问
INT-05|内室后堂|9.6 5.6 3.9|63 648|EP08 S01,EP18 S03–04|回书与六件信物
INT-06|莺莺闺房|9.6 6.6 4.1|63 131 132 136 300 338 477 700|EP05 S01–02,EP10 S01,EP11 S01–02,EP13 S01,EP14 S01,EP15 S01,EP18 S02|榻前读简、梳妆与香事
INT-07|张生书院|9.6 6.6 4.1|46 53 68 69 91 236 246 251 330 383 428 477 495 648|EP03 S04,EP07 S02–04,EP08 S04,EP09 S01,EP10 S02–04,EP11 S03–04,EP12 S04,EP13 S01–03,EP14 S02–03|北窗理琴，南窗窥视
INT-08|下房|6.6 4.6 3.5|自定|EP07 S02,EP15 S01|耳房兼针线收纳，非独立场
INT-09|僧房|7.6 5.6 3.6|35 40 46 428|EP01 S04,EP02 S02|东路单元样间
INT-10|斋堂与香积厨|14.6 7.6 4.2|31 32 68|EP01 S04|两座分镜，厨净9.6×7.6
INT-11|罗汉堂内|16.6 9.6 5|31 32|EP01 S04|列像供灯，中路遍数
INT-12|客堂|9.6 7.6 4.2|自定|EP20 S04|方丈组东接待间，备茶待客"""
units={}
for line in data.splitlines():
    i,n,d,r,p,b=line.split('|')
    interior=i.startswith('INT')
    key=i.replace('-','_')+'_'+n
    units[i]=dict(id=i,name=n,type='interior' if interior else 'master' if i=='EXT-00' else 'exterior',collection=key,blend='assets/pujuesi_'+('interiors' if interior else 'master')+'.blend',render='renders/'+key+('_俯视' if i=='EXT-00' else '')+'.png',dims_m=list(map(float,d.split())),objects=0,faces=0,materials=0,novel_refs=[('L'+a if a.isdigit() else a) for a in r.split()],plot_refs=p.split(','),status='planned',notes=b,approved_by=None)
def manifest():
    return dict(title='普救寺 · 暮春',version=1,approved_by=None,units=list(units.values()))
if __name__=='__main__':
    save('manifest.json',manifest())
    progress('P0 完成，DESIGN_普救寺总设计_v1.md、scripts/plan.py、manifest.json 骨架已写。下一步 P1 总图、室外与首张测时。')

