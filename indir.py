"""istek.json: [{"id": <ilan>, "fotolar": [url, ...]}]. Kendi ilan fotograflarimizi foto/<id>/N.jpg olarak indirir."""
import json,io,os,urllib.request
from PIL import Image,ImageOps
for it in json.load(open('istek.json')):
    k=f"foto/{it['id']}"; os.makedirs(k,exist_ok=True)
    for n,u in enumerate(it['fotolar']):
        p=f"{k}/{n}.jpg"
        if os.path.exists(p): continue
        r=urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'})
        try: im=ImageOps.exif_transpose(Image.open(io.BytesIO(urllib.request.urlopen(r,timeout=60).read()))).convert('RGB')
        except Exception as e: print('ATLANDI',p,u,e); continue
        im.thumbnail((1900,2400)); im.save(p,quality=90)
