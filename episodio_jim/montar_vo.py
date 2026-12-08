import json, subprocess
def words(al, off):
    ch, s, e = al['characters'], al['character_start_times_seconds'], al['character_end_times_seconds']
    out=[]; cur=''; cs=None
    for c, a, b in zip(ch, s, e):
        if c.isspace():
            if cur: out.append(dict(w=' '+cur, s=round(cs+off,3), e=round(pe+off,3))); cur=''
            continue
        if not cur: cs=a
        cur+=c; pe=b
    if cur: out.append(dict(w=' '+cur, s=round(cs+off,3), e=round(pe+off,3)))
    return out
g=json.load(open('gancho.json')); c=json.load(open('corpo.json'))
gw=words(g,0.0)
gend=gw[-1]['e']; off=gend+0.30
cw=words(c,off)
json.dump(gw+cw,open('palavras.json','w'),ensure_ascii=False)
subprocess.run(['ffmpeg','-v','error','-y','-i','gancho.mp3','-i','corpo.mp3','-filter_complex',
  f'[0:a]atrim=0:{gend+0.05},apad=whole_dur={off}[a];[1:a]adelay=0|0[b];[a][b]concat=n=2:v=0:a=1,aresample=48000[o]','-map','[o]','-ac','1','narracao.wav'],check=True)
d=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0','narracao.wav'],capture_output=True,text=True).stdout)
print('palavras',len(gw+cw),'gancho termina',gend,'total',round(d,2),'primeira',gw[0],'ultima',cw[-1])
