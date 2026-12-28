from assemble_ep01 import *
import numpy as np
for a in shots:
    if a['scene']!='S02' or not a['actors']:continue
    x0,x1=next(row[-1] for row in DATA.S02_V3 if row[0]==a['id'])
    misses=[[],[]]
    for i in range(a['frames']):
        p=i/(a['frames']-1)
        x=x0+(x1-x0)*(max(0,2*p-1) if 'C07' in a['id'] else p)
        direction=np.subtract(a['tgt'],a['cam'])
        direction/=np.linalg.norm(direction)
        right=np.cross(direction,[0,0,1])
        right/=np.linalg.norm(right)
        for j,pt in enumerate([(x,0,2.32),(x-.88,-.78,2.19)]):
            v=np.subtract(pt,a['cam'])-[0,.15*i/8,0]
            if abs(v@right*a['lens']/(v@direction))>18:misses[j].append(a['start']+i)
    print(a['id'],[(min(z),max(z)) if z else None for z in misses])
