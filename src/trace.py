"""Write a small, file:// friendly synchronized walk for the review page.
A time jump uses the measured instant when the camera is near its named waypoint.
"""
import json,csv
from pathlib import Path
root=Path(__file__).resolve().parents[1]
qa=root/'qa'
path=json.loads((root/'game/tour.json').read_text())
with (qa/'capture.csv').open() as f: table=list(csv.DictReader(f))
assert len(table)>100
assert all(float(a['elapsed_s'])<float(b['elapsed_s']) for a,b in zip(table,table[1:]))
assert {int(row['waypoint']) for row in table}==set(range(len(path)))
track=[]
for row in table:
    t=float(row['elapsed_s'])
    x,y,z=[float(row[k]) for k in ['x','y','eye_z']]
    idx=int(row['waypoint'])
    level=int(row['level'])
    upper=level==2 or level==1 and z>=3.28
    px=(966 if upper else 178)+66*x
    py=268+66*((7.65 if upper else 14.50)-y)
    assert 0<=px<=1660 and 0<=py<=1580
    track.append([round(t,3),round(px,1),round(py,1),int(upper),level,idx,z])
chapters=[]
for n,title in [(0,'厅中'),(2,'电视'),(7,'片架'),(10,'柜台'),(14,'楼梯'),(18,'饭桌'),(20,'窗前'),(25,'下楼'),(29,'回厅')]:
    x,y=path[n][:2]
    hit=next(r for r in table if int(r['cycle'])==0 and int(r['waypoint'])==n and (x-float(r['x']))**2+(y-float(r['y']))**2<.085**2)
    sec=round(float(hit['elapsed_s']),3)
    chapters.append([0 if n==0 else sec,title])
for i in [0,2]:
    assert any(row[4]==i for row in track)
data={'samples':track,'chapters':chapters}
(qa/'位置记录.js').write_text('window.walkLog='+json.dumps(data,ensure_ascii=False,separators=(',',':'))+';\n')
print('Capture samples',len(track),'Duration',track[-1][0],'Chapters',chapters)
