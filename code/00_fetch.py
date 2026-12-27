"""Recover the exact source archives, accepting pinned SHA-256 matches only."""
from pathlib import Path
import json,hashlib,tarfile,urllib.request
root=Path('private/source')
for part in ['source','index','logs','fits','pages']:Path('private/'+part).mkdir(exist_ok=True,parents=True)
for part in ['results','figures','atlas','report']:Path(part).mkdir(exist_ok=True)
for rec in json.loads(Path('evidence/sources.json').read_text())[1:]:
    pkg=rec['package'];filename=rec['file']
    out=root/filename
    if not out.exists():
        for url in (rec['url'],f'https://cran.r-project.org/src/contrib/Archive/{pkg}/{filename}',f'https://cloud.r-project.org/src/contrib/Archive/{pkg}/{filename}'):
            try:
                with urllib.request.urlopen(url,timeout=60) as f:
                    assert f.url.startswith('https://')
                    data=f.read(rec['bytes']+1)
                if hashlib.sha256(data).hexdigest()==rec['sha256']:
                    out.write_bytes(data);break
            except OSError as exc:print(type(exc).__name__,url)
    data=out.read_bytes()
    assert hashlib.sha256(data).hexdigest()==rec['sha256']
    assert hashlib.md5(data).hexdigest()==rec['cran_md5']
    targets=['data/nc.sids.rda','inst/shapes/sids.gpkg','inst/weights/ncCR85.gal','inst/weights/ncCC89.gal','man/nc.sids.Rd'] if pkg=='spData' else ['vignettes/sids.Rmd']
    with tarfile.open(out,'r:gz') as ar:
        for entry in targets+['DESCRIPTION']:
            name=pkg+'/'+entry
            node=ar.getmember(name)
            assert node.isfile() and node.size<1000000
            p=root/name;p.parent.mkdir(exist_ok=True,parents=True)
            p.write_bytes(ar.extractfile(node).read())
    print('Verified',filename,rec['sha256'])
