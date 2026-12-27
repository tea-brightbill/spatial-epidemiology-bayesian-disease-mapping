from pathlib import Path
from datetime import datetime,timezone
import json,hashlib
def stamp(paths,out):
    obj=dict(utc=datetime.now(timezone.utc).isoformat(),sha256={str(f).replace('\\','/'):hashlib.sha256(Path(f).read_bytes()).hexdigest() for f in paths})
    p=Path(out);p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('x') as file:json.dump(obj,file,indent=2)
    print(out,obj['utc'],len(paths),hashlib.sha256(p.read_bytes()).hexdigest())
if __name__=='__main__':
    stamp(['docs/Protocol.md','evidence/sources.json','code/01_extract.R','code/02_geography.py','results/design.csv','results/edges.csv','results/geography.csv','results/boundary.json','results/outlines.json','private/index/late.csv'],'private/index/plan.json')
