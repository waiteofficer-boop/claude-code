import sys, os; sys.path[:0]=['.','kit']
import importlib, numpy as np
from PIL import Image, ImageDraw
import plano_gen as PGN
nome=sys.argv[1]; fs=[int(x) for x in sys.argv[2].split(',')]; out=sys.argv[3]
m=importlib.import_module(nome); S=m.SHOT; S.bg()
ims=[]
for f in fs:
    lay, info = S.layers_at(f)
    im=Image.open(os.path.join(S.OUT,'q','%04d.jpg'%f)).convert('RGB'); d=ImageDraw.Draw(im)
    for nm,b in S.rostos(info).items(): d.rectangle(b,outline=(0,255,0),width=6)
    for nm,p in info['pigs'].items():
        if p.get('box'): d.rectangle(p['box'],outline=(0,120,255),width=6)
    if S.overlay:
        bg=Image.open(os.path.join(S.BGD,'%04d.jpg'%f)).convert('RGB'); a0=np.asarray(bg,np.int16).copy()
        bg=S.overlay(bg, info['q']/PGN.FPS, f/PGN.FPS, S, info) or bg
        for b in PGN.caixas_texto(a0,np.asarray(bg,np.int16)): d.rectangle(b,outline=(255,0,255),width=6)
    d.line((0,1498,1080,1498),fill=(255,0,0),width=4); d.text((10,10),str(f),fill=(255,0,0))
    ims.append(im.resize((360,640)))
W=Image.new('RGB',(360*len(ims),640)); [W.paste(x,(i*360,0)) for i,x in enumerate(ims)]; W.save(out)
