from pathlib import Path
import json,base64
root=Path(__file__).resolve().parents[1]
A=root/'Quellcode/app/src/main/assets'
out=root/'Browser'
def load(p):return json.loads(p.read_text())
pack=dict(index=load(A/'content/index.json'),articles=[load(p) for p in sorted((A/'content').glob('[0-9][0-9].json'))],extras={x['id']:x for x in map(load,(A/'content').glob('extra-*.json'))},media={})
pack['weather']=load(A/'content/wetter.json')
pack['namedays']=load(A/'content/namenstage.json')
pack['history']=load(A/'content/historie.json')
pack['feasts']={x['id']:x for x in map(load,(A/'content').glob('feast-*.json'))}
for sub in ['bilder','vorschau','privat/bilder','privat/vorschau']:
 for p in sorted((A/sub).glob('*.jpg')):pack['media'][p.relative_to(A).as_posix()]='data:image/jpeg;base64,'+base64.b64encode(p.read_bytes()).decode()
s=(A/'index.html').read_text().replace('<link rel="stylesheet" href="stil.css">','<style>'+(A/'stil.css').read_text()+'</style>').replace('<script src="lesen.js" defer></script>','<script>window.LESEBUCH='+json.dumps(pack,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')+';</script><script>'+(A/'lesen.js').read_text()+'</script>')
p=out/'Muensterlaender-Lesebuch-App.html';p.write_text(s)
