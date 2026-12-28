from plan import *
import struct,zlib
def read(p):return json.loads((root/p).read_text(encoding='utf8'))
audit=read('logs/asset_audit.json')|read('logs/window_audit.json')
obsolete='renders/EXT_11_西厢崔寓_书院闲阶.png'
def verify(p):
    data=p.read_bytes()
    assert data[:8]==b'\x89PNG\r\n\x1a\n'
    width,height=struct.unpack('>2I',data[16:24])
    assert (width,height)==(1600,900)
    off=8;blocks=[]
    while off<len(data):
        n,tag=struct.unpack_from('>I4s',data,off);q=off+8+n
        assert zlib.crc32(data[off+4:q])==struct.unpack_from('>I',data,q)[0]
        if tag==b'IDAT':blocks.append(data[off+8:q])
        off=q+4
    assert tag==b'IEND' and len(zlib.decompress(b''.join(blocks)))==height*(1+width*3)
    return len(data)
def index():
    result=manifest()
    items=[]
    for p in sorted((root/'renders').rglob('*.png')):
        rel=p.relative_to(root).as_posix()
        ext=p.name.startswith('EXT')
        key=('P3_' if p.parent.name=='P3' else '')+p.stem
        r=read('logs/'+key+'.json')
        assert rel==r['render'] and r['spp']>=24 and r['denoiser']=='OPENIMAGEDENOISE' and r['adaptive']
        b='master_P3' if p.parent.name=='P3' else 'master' if ext else 'window' if p.stem.endswith(('润纸窥窗','七弦夜窗','案焦')) else 'ritual' if p.stem.endswith('法会') else 'interiors_P3' if p.stem.endswith(('精修','夜课','理琴')) else 'interiors'
        cam=p.stem.removesuffix('_精修').removesuffix('_法会').removesuffix('_补光').removesuffix('_案焦')
        data=audit[b]
        assert data['views'][cam][0]==r['id']
        r.update(approved_by=None,camera=cam,blend=data['filename'],bytes=verify(p),grade='reject' if rel==obsolete else 'alternate',key=b)
        r['script']='scripts/'+('reframe' if rel.endswith('_补光.png') else 'focus' if rel.endswith('_案焦.png') else dict(window='window_render',ritual='ritual_render',interiors_P3='detail_render',master_P3='ext_render',master='render',interiors='render')[b])+'.py'
        items.append(r)
    for u in result['units']:
        i=u['id'];records=[r for r in items if r['id']==i];assert records
        targets=[u['render']]
        if i in ('EXT-00','EXT-11'):targets.insert(0,u['render'].replace('renders/','renders/P3/'))
        if i=='EXT-13':targets.insert(0,'renders/P3/'+u['collection']+'_花阴_补光.png')
        if i=='EXT-02':targets.insert(0,'renders/P3/'+u['collection']+'_晨钟.png')
        if i.startswith('INT'):targets=[u['render'][:-4]+suffix+'.png' for suffix in ['_法会','_精修','']]
        opt=[r for t in targets for r in records if r['render']==t][0]
        opt['grade']='primary'
        b=audit[opt['key']]
        u.update(b['total'] if i=='EXT-00' else b['collections'][u['collection']])
        u.update(blend=opt['blend'],render=opt['render'],camera=opt['camera'],status='done',renders=[r['render'] for r in records if r['grade']!='reject'],dimensions_basis='设计控制尺寸，米。组团为范围，单体按柱网或净空，非逐顶点包围盒')
        if i=='EXT-00':
            u['collection_members']=list(b['collections']);u['dims_m'][2]=34.583
            u['notes']+='。总图统计含全场所有集合，单元不可重复求和。'
        if i=='EXT-11':u['notes']+='。采用 P3，闲阶请用 renders/P3/ 下同名重拍。'
        if i=='EXT-14':u['dims_m'][2]=34.583
        if i=='INT-10':u['notes']+='。厨房局部原点在 X=32。'
        if i=='INT-05':u['notes']+='。六件信物为占位。'
        if i.startswith('INT'):u['group_blend']=audit['interiors_P3']['filename']
    result.update(version='1.4',generated=stamp(),assets=audit,shots=items,contacts=['renders/CONTACT_EXT_FINAL.jpg','renders/CONTACT_INT_FINAL.jpg'],rejects=[obsolete],stats=dict(units=len(units),frames=len(items),valid_frames=len(items)-1,seconds=round(sum(r['seconds'] for r in items),2),by_family={k:dict(count=sum(r['key']==k for r in items),seconds=round(sum(r['seconds'] for r in items if r['key']==k),2)) for k in audit}))
    return result

if __name__=='__main__':
    m=index()
    print(m['stats'])
    for i in m['units']:
        print(i['id'],i['render'],i['objects'],i['faces'])
    save('logs/final_shots.json',m)

