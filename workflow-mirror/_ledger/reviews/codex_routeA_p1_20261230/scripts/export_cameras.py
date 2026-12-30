from pathlib import Path
import json,collections,math
out=Path(__file__).resolve().parents[1]/'out'
def load(n):return json.loads((out/(n+'.json')).read_text(encoding='utf8'))
doc=load('tmp/plan');rows=doc['segments'];check=load('机位静态抽检')['checks']
notes=['S01用INT-04局部坐标，地面为零。对外标识点为正厅中心(−56,67.7,0.60)，不可据此整屋套合。S04及S05用master_P3世界坐标，东+X、北+Y，Z向上。','S02和S03各有独立布景。S02以S02_V3原里程重建人马根位，全桥按X反号换向后再套相机，原布景若不反号，须连人物、镜头和视线一起反回，姿态角随之取负。鞍高和牵马人侧距为建议。S03维持街面系，补足地面Z和对话朝向。','机位、目标、根位单位米，焦段为36mm宽传感器横屏等效。p0/p1为XY，z为共同根高。yaw0/yaw1及yaw_keys均为QuatActor度数，0朝南，90朝东，180朝北，270朝西。写入A()前需减180°，不得二次换算。','固定镜终点显式等于起点，写回旧S()时可还原为None。动作与时长继承原表，S02按mount.hold_s自定义里程。old保留原记录，delta为新减旧，角差取最短弧。','S01手替用hand_proxy，S04-C18-P2回眸按0/40/72/100%取270/7/7/255度，S05-C06苔痕标记(−0.92,34.16,1.987)待置景。两次缓推按指定Python数据动机，约0.18与0.70，旧摄影总表的0.25不沿用。','依据指定87段版本，不并入D3 S01重构的新增镜号或落花替镜。抽检只用静态网格，按首、25%、50%、75%、尾检查视线、足下支撑和估算眼点投影，不含人偶互挡、衣袖、手指和骨骼。离幅按叙事相位复核。']
doc.update(notes=notes,status='P1 草稿，待总控复核',fps=8,frames=4416,coordinates={'S01':'INT_04 local','S02':'bridge local / X reflected','S03':'street local','S04':'master_P3 world','S05':'master_P3 world'})
def fmt(p):return '('+','.join(str(round(x,4)) for x in p)+')'
def track(a,b):return fmt(a)+(' → '+fmt(b) if a!=b else ' ＝')
def person(a):
 label=a['char']+' '+track(a['p0'],a['p1'])+' z'+str(a['z'])+' '+str(a['yaw0'])+'°'
 if a['yaw1']!=a['yaw0']:label+='→'+str(a['yaw1'])+'°'
 return label
md=['# EP01  ·  路线 A 机位重对表','草稿　approved_by: null　｜　87 / 87　｜　552.0 s　｜　仅供回写审核，未渲动画','源 ep01_previs_data.py 的 SHA-256 为 '+doc['source_sha256'],*notes,'下表 ＝ 表示终点同起点。末两列列出起机偏移与实拍风险，靶点、终点、人物的完整差量见同名 JSON。']
elapsed=0;last=None;stats=collections.Counter()
for r in rows:
 sid=r['id'];sc=r['scene'];dur=r['dur'];r['start_s']=elapsed;elapsed+=dur;r['end_s']=elapsed
 if sc!=last:
  md+=['## '+sc+'　'+('山门至殿廊' if sc=='S04' else r['space'])+'　·　'+str(doc['coverage'][sc])+' 段','|段号与秒数|景别和焦段|机位起 → 止|目标起 → 止|人物起止和朝向|相对旧机位的变化|遮挡与穿模复核|\n|---|---|---|---|---|---|---|']
  last=sc
 if sc=='S01':r['light']='STATE_EP01日戏 / 正厅自有东窗晨光，EP15关闭'
 if sid in check:
  t=check[sid];flags=t['alerts']
  r['inspection']=dict(sample_count=5,alerts=flags)
  if flags:
   assert sid=='S04-C18-P3'
   r['risk']+='。红娘50%时已出左缘，75%起柱遮；莺莺尾点出左缘。核袖尾'
  if sid in ['S04-C02-P1','S04-C03-P1','S04-C04-P1','S04-C05-P1','S05-C01-P1','S05-C02-P1']:r['risk']+='。反打陪体留画外，只对眼线'
  for snap in t['samples']:
   for a in snap['actors']:
    stats['eyes']+=1
    assert a['foot'],sid
    if a['eye_ray_hit']:
     stats['blocked']+=1
     assert a['eye_uv'][0]<0 and sid=='S04-C18-P3'
    if not (0<=a['eye_uv'][0]<=1 and 0<=a['eye_uv'][1]<=1):stats['offscreen']+=1
 else:r['inspection']=dict(sample_count=0,reason='寺外独立布景，仅作数值重对')
 who='<br>'.join(person(a) for a in r['actors']) or ('手替，见JSON' if 'hand_proxy' in r else '空镜')
 if r['id']=='S04-C18-P2':who+='<br>转头见上方四相位'
 if 'mount' in r:who+='<br>驻马 '+str(r['mount']['hold_s'])+' s'
 md.append('|{}<br>{} s|{}<br>{} mm|{}|{}|{}|Δ{}<br>{}|{}|'.format(sid+'<br>'+r['space'],dur,r['scale'],r['lens'],track(r['cam'],r['cam_end']),track(r['tgt'],r['tgt_end']),who,fmt(r['delta']['cam']),r['reason'],r['risk']))
assert elapsed==552 and len(check)==66
doc['sample_stats']=stats
name='EP01_87段机位重对表'
(out/(name+'.md')).write_text('\n\n'.join(md).replace('|\n\n|','|\n|')+'\n',encoding='utf8')
(out/(name+'.json')).write_text(json.dumps(doc,ensure_ascii=False,indent=2),encoding='utf8')
print(stats)
