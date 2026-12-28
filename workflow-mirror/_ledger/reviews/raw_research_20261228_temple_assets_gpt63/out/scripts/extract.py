from pathlib import Path
here=Path(__file__).resolve().parent
src=(here.parents[2]/'raw_research_20261228_gpt63_temple_3d/temple_direct_render.py').read_text(encoding='utf-8-sig').splitlines()
with (here/'craft.py').open('x',encoding='utf8') as f:
    f.write('# Local procedural toolkit excerpted from temple_direct_render.py (03).\n')
    for a,b in [(7,16),(21,168),(170,257),(261,273),(322,326),(366,379),(775,784),(968,977)]:
        part='\n'.join(src[a-1:b])
        if a==261:part=part.split('for j in range(34)')[0]
        if a==366:part=part.split('for w,placements')[0]
        if a==968:part=part.split("light('斜阳'")[0]
        f.write(part.replace('AgX - High Contrast','AgX - Medium High Contrast').replace('1.25)','0.12)').replace('6 if pre else 40','4 if pre else 24').replace('4 if pre else 10','2 if pre else 6').replace('chip=noise(t,p,18,5','chip=noise(t,p,18,2').replace('sc,6,-1060','sc,3,-1060').replace('mask,m','mask,m')+'\n')

