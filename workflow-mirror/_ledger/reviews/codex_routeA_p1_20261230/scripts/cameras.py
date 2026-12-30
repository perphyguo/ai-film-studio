"""No changes to previs. Produce absolute endpoints and per-shot provenance."""
from pathlib import Path
import runpy,json,copy,math,hashlib,collections
here=Path(__file__).resolve().parent
out=here.parent/'out';root=here.parents[3]
source=root/'_ledger/_tools/c3_wm/ep01_previs_data.py'
sha=hashlib.sha256(source.read_bytes()).hexdigest()
assert sha=='dec05b943fa1979468e587f407c22a5cf1cd68ff4c33efc6cb637b9684885870'
data=runpy.run_path(str(source));rows=[]
def vec(a,b):return [round(i-j,5) for i,j in zip(a,b)]
def compact(p):return '('+','.join(str(round(x,4)) for x in p)+')'
def put(p,t,l,pe=None,te=None):
 r.update(cam=p,tgt=t,lens=l,cam_end=pe or p,tgt_end=te or t)
def actor(i,p,y,z,q=None,v=None):
 a=r['actors'][i];a.update(p0=p,p1=q or p,yaw0=y%360,yaw1=(v if v is not None else y)%360,z=z)
def place(c,why,risk):r.update(space=c,reason=why,risk=risk)
def focus(why,risk):place('EXT-03 殿前廊',why,risk)
def main():
 if n<=9 or n==11:
  if n in (7,8):
   put((.083,1.916,1.218),(0,2.77,1.024),55)
   r['hand_proxy']={'wrist':[.124,2.92,1.081],'tip':[.082,2.8,1.034],'exit':n==8}
   place('INT-04','按青瓷盏口实位对焦，维持无脸手替','指尖勿入釉面，C08撤手防切腕。'+('重构D3另作院角落花，须单列版本' if k==2 else ''))
  else:
   actor(0,(0,3.36),0,.26659)
   if n in (1,9,11):put((.23,-.24,1.166),(0,3.17,1.129),35)
   elif n==5:put((.18,.61,1.13),(0,3.102,1.098),40)
   else:put((.24,.85,1.23),(0,3.195,1.304),40)
   place('INT-04','台高0.20，座顶0.744，按1.62身高反算坐根；'+('纳入盏和双手' if n==5 else '以主位南北轴锁视线'),'案前沿可能切肘，复核坐姿膝部和盏口' if n in (1,5,9,11) else '留头饰余量，避北门中缝穿头')
 else:
  put((-.19,1.44,1.32),(-.09,-2.81,1.028),31)
  if n==10:actor(0,(-.29,-4.34),180,.019,(-.29,-2.42))
  elif n in (12,13):actor(0,(-.29,-2.32),180,.019,v=242 if n==13 else 180)
  elif n in (14,15):
   actor(0,(.175,-2.79),180,.019,(.175,-2.26) if n==15 else None)
   actor(1,(-.563,-3.39),149,.019,v=103 if n==15 else 149)
  elif n==16:
   put((-.052,-.02,1.41),(.164,-2.52,1.34),45);actor(0,(.164,-2.52),180,.019)
  else:
   actor(0,(.19,-2.27),0,.018,(.19,-4.71))
   actor(1,(-.61,-1.67),0,.018,(-.53,-4.38))
  place('INT-04','南门实开，反打自案南侧，门到座深8.16；'+{10:'红娘入门',12:'停在毯内',13:'向内转礼',14:'两人错肩',15:'侧让半步',16:'焦点移至花枝持有人',17:'改朝南离场，莺莺先行'}[n],{10:'勿碰门环，毯边高差约2cm',12:'避席案脚',13:'北门被主座挡，退场须东绕',14:'发髻不叠，红娘留后',15:'转身裙摆避门叶',16:'花枝抬高防切顶',17:'末端到南槛切外景，勿接无地面的长步'}[n])
def bridge():
 # Mirror local X together with proxy set for eastbound action.
 flip=lambda p:(-p[0],p[1],p[2])
 put(flip(old['cam']),flip(old['tgt']),old['lens'],flip(old['cam_end']),flip(old['tgt_end']))
 route=next(t[-1] for t in data['S02_V3'] if t[0]==old['id'])
 if route:
  a,b=[-u for u in route]
  actor(0,(a,0),90,1.68,(b,0));actor(1,(a+.89,-.76),90,.69,(b+.89,-.76))
  r['mount']={'deck_z':.69,'saddle_estimate':2.185,'hold_s':3 if n==7 else old['dur'] if n==5 else 0}
  r['actors'][0]['note']='马鞍代理，根高按鞍面2.185减0.505估算，须配马复测'
 place('蒲津渡局部','桥独立于寺。按B3西→东将桥代理、视点与S02_V3里程一起反X，保留+Y漂移', {1:'入画先见马背，防人马重心跳动',2:'琴童与缰绳分层，马背遮腿',3:'分段承接前段X端点，核马头余量',4:['铁牛与反光竞争','船舷近切','门楼避桅杆'][k-1],5:'人马驻足，远景不丢轮廓',6:['低机避穿水面','桥柱掠画右','门楼与船体分层'][k-1],7:'前3秒双根锁位，后3秒同步起步'}[n]+'。旧桥若保持原向须整场逆变换')
def street():
 put(old['cam'],old['tgt'],old['lens'])
 for a in r['actors']:a['z']=0
 if n==1:
  actor(0,(-2.4,-2.2),90,0,(-1.6,-2.2),110)
  actor(1,(-2.6,-3.4),90,0,(-1.1,-3.4),180)
 elif n==7:
  actor(0,(-1.6,-2.2),110,0,(3.5,-2.2),90)
  actor(1,(-1.1,-3.4),90,0,(.3,-3.4),180)
 elif n in (3,5):actor(0,(-1.6,-2.2),110 if n==3 else 22,0)
 elif n in (2,4):actor(0,(1.2,-1.2),290,0)
 place('状元店街面局部','店面仍为Y=0，寺坐标不外推，街心机位偏移0，按问答和行进方向对根',{1:'马身遮接缰手，注意店板',2:'店柱避头顶',3:'校正张生侧脸对小二',4:'拆句接眼线，防肩切',5:'转向琴童勿跳轴',6:'缰绳避脸',7:'张生右出，牵马转入店留切点'}[n])
def approach():
 if n<=5:
  for i,a in enumerate(r['actors']):
   if a['char']=='法聪':actor(i,(.68,-3.84),330,.3)
   else:actor(i,(-.75,-7.78 if n==1 else -6.61),152,.013,(-.75,-6.61))
  if n==1:put((1.22,-19.2,1.77),(0,-2,3.13),26)
  elif n==3:put((2.18,-4.39,1.87),(-.75,-6.61,1.52),55)
  else:put((3.11,-6.98,1.72),(.68,-3.84,1.78),55)
  place('EXT-01','山门改原点，南侧入寺，法聪站0.30台面，张生停在阶外；'+('斜反打' if n==3 else '保留对话东侧机位'),'柱础和踏跺高差，二人不可同用地平；'+('钥匙特征待补' if n==5 else '进门动作切下一场位'))
 elif n<=7:
  if n==6:
   actor(0,(-.83,8.93),180,.013,(-.83,16.93));actor(1,(-2.37,7.38),180,.013,(-2.37,15.38))
   put((.25,2.54,1.78),(-1.38,10.05,1.12),31)
  elif k==1:
   actor(0,(-.83,16.93),194,.013,(-2.16,24.32))
   actor(1,(-2.37,15.38),183,.013,(-2.77,22.37))
   put((1.17,9.54,1.73),(-1.93,20.22,1.36),32)
  else:put((.14,5.97,1.72),(0,36.14,8.55),25)
  place('EXT-02','法聪前导，出北阶切至甬道，走炉西侧；'+('山门内仰视留檐' if not r['actors'] else '按B4固定，靠走位变景别'),'留炉耳外侧安全带，轴上铜炉易遮脚' if r['actors'] else '空镜排除人物，防塔院抢画')
 elif n in (10,11,14,19):
  actor(0,(-2.77,22.37),184,.013)
  put((-1.78,25.46 if n!=14 else 25.96,1.71),(-2.77,22.37,1.55),45 if n==14 else 60)
  place('EXT-02','反打置炉西，承游殿末位，朝西一间抬眼','机右避炉耳，望廊线擦石栏；C19留静默')
 else:
  z=1.984
  if n<=15:
   actor(0,(-4.27,34.695) if n==8 else (-3.62,34.65),99 if n==8 else 61,z,(-3.62,34.65),61)
   actor(1,(-5.57,35.27) if n==8 else (-4.89,35.27),90,z,(-4.89,35.27),57)
   if n==8:put((1.53,34.36,3.29),(-4.41,34.86,3.06),46)
   else:put((-1.36,34.36,3.456),(-3.62,34.65,3.407 if n in (12,15) else 3.231),60 if n in (12,15) else 40)
  elif n in (16,17):
   actor(0,(-3.24,34.37) if n==16 else (-3.05,34.37),306,z,(-3.05,34.37),298)
   actor(1,(-4.13,35.19),39,z)
   put((-.43,34.92,3.39),(-3.53 if n==16 else -3.1,34.68,3.21),32 if n==16 else 40)
  elif k==1:
   actor(0,(-4.13,35.19),39,z,(-4.26,34.72),270);actor(1,(-3.05,34.37),298,z,(-5.39,34.365),270)
   put((-.47,34.51,3.423),(-4.07,34.77,3.15),36)
  elif k==2:
   actor(0,(-4.26,34.72),270,z,v=255)
   r['actors'][0]['yaw_keys']=[[0,270],[.4,7],[.72,7],[1,255]]
   put((-2.197,34.44,3.478),(-4.26,34.72,3.344),43,(-2.375,34.464,3.466))
  else:
   actor(0,(-4.26,34.72),270,z,(-8.26,34.75));actor(1,(-5.39,34.365),270,z,(-9.19,34.43))
   put((-2.08,32.09,3.63),(-4.5,34.78,3.031),41)
  focus('殿廊地面升0.484，改走柱北与槅扇之间；'+('西行收回眸' if n==18 else '张生侧顺柱取景'), '前后错身，红娘先绕南侧，留袖宽' if n==18 and k==1 else '回顾用最短弧，头眼分配待P3' if n==18 and k==2 else '向画左离幅，廊角后接走另排' if n==18 else '避开Y33.8柱列，双人错肩，近景允许陪体出框')
def veranda():
 z=1.984
 if n in (1,2,3,4,5,9,11,13,15):
  for i,a in enumerate(r['actors']):
   if a['char']=='法聪':actor(i,(.91,34.53),255,z)
   else:actor(i,(-1.5,34.98) if n==11 else (-.78,34.98),82 if n!=11 else 274,z)
  if n in (2,4,9):put((-.63,32.83,3.58),(.91,34.53,3.365),40)
  elif n==11:put((.36,32.86,3.52),(-1.5,34.98,3.41),42)
  elif n==13:put((.69,33.35,3.62),(-.78,34.98,3.54),57)
  else:put((1.13,33.04,3.58),(-.78,34.98,3.36),38)
  focus('双人轴南侧交叉取景，月台上沿平视；'+('西移近柱' if n==11 else '统一反打落点'),'中门柱心±2.48，避柱脚与对手肩线；檐下反差复核')
 elif n==6:
  actor(0,(-.63,34.71),328,z);actor(1,(.84,34.74),290,z)
  put((1.85,32.38,3.76),(-.49,34.36,2.91),32,(1.382,32.817,3.471),(-.79,34.186,2.212))
  r['mark']=[-.92,34.16,1.987]
  focus('按源数据约0.70m推进，末靶降向指尖落点','苔痕为建议标记，未造脚印；核蹲姿指尖，推近允许裁法聪')
 elif n in (16,17):
  put((.23,34.55,3.22),(-8.43,34.78,3.04),31)
  if n==17:actor(0,(-5.74,35.06),278,z);actor(1,(-4.48,34.42),230,z)
  focus('沿槅扇西望廊角，空镜与收尾同机','塔影未验，不启用塔主体；'+('保持无人' if n==16 else '法聪收钥匙勿遮张生'))
 else:
  actor(0,(-1.08,34.88),271,z,v=78 if n==14 else 271)
  actor(1,(1.49 if n>=12 else .74,34.42),253,z,(1.49,34.42) if n==10 else None)
  if n==10:r['actors'].reverse()
  put((3.61,34.97,3.49),(-.24,34.54,3.058),30)
  focus('双人共用中门标高，侧向错开；'+('回身找法聪' if n==14 else '自东向西留廊深'),'近侧法聪勿挡远侧张生，花瓣与垂杨只作后续提示' if n in (8,12) else '核侧身肩部重叠和西侧留白')
for old in data['SEGMENTS']:
 r=copy.deepcopy(old);sc=old['scene'];n=int(old['id'][5:7]);k=int(old['id'][-1])
 if sc=='S05' and n==10:r['actors'].reverse()
 {'S01':main,'S02':bridge,'S03':street,'S04':approach,'S05':veranda}[sc]()
 r['old']={j:old[j] for j in ['cam','tgt','lens','cam_end','tgt_end','actors','move','note','light']}
 r['delta']={j:vec(r[j],old[j] or old[j.split('_')[0]]) for j in ['cam','tgt','cam_end','tgt_end']}
 r['delta']['lens']=r['lens']-old['lens']
 r['delta']['actors']=[]
 for a,b in zip(r['actors'],old['actors']):
  assert a['char']==b['char']
  r['delta']['actors'].append(dict(char=a['char'],p0=vec(a['p0'],b['p0']),p1=vec(a['p1'],b['p1']),yaw0=(a['yaw0']-b['yaw0']+180)%360-180,yaw1=(a['yaw1']-b['yaw1']+180)%360-180,z=None if b['z']==None else round(a['z']-b['z'],5)))
  if a.get('yaw_keys'):a['note']='按本表QuatActor角，最短弧'
 r['note']=r['reason'];r['approved_by']=None
 if sc in ('S04','S05'):r['light']='STATE_EP01 暖日，廊檐阴影'
 rows.append(r)
assert len(rows)==len(set(r['id'] for r in rows))==87 and sum(r['dur'] for r in rows)==552
doc=dict(approved_by=None,source_sha256=sha,coverage=dict(collections.Counter(r['scene'] for r in rows)),duration_s=552,segments=rows)
(out/'tmp/plan.json').write_text(json.dumps(doc,ensure_ascii=False,indent=1),encoding='utf8')
print(doc['coverage'])
