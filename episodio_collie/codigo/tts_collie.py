import json,sys,os,base64,urllib.request
K=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','.el_key')).read().strip()
VID='vxoYkFfznscchLxmpC5s'
def gen(text,out,prev=None):
    body=dict(text=text,model_id='eleven_multilingual_v2',voice_settings=dict(stability=0.5,similarity_boost=0.85,style=0.2,use_speaker_boost=True))
    if prev: body['previous_text']=prev
    rq=urllib.request.Request(f'https://api.elevenlabs.io/v1/text-to-speech/{VID}/with-timestamps?output_format=mp3_44100_128',data=json.dumps(body).encode(),headers={'xi-api-key':K,'Content-Type':'application/json'})
    d=json.load(urllib.request.urlopen(rq))
    open(out+'.mp3','wb').write(base64.b64decode(d['audio_base64']));json.dump(d['alignment'],open(out+'.json','w'))
    print(out,len(text))
G='Esse menino de dois anos sumiu por TRÊS noites de geada... e quem achou foi um cachorro que DESOBEDECEU.'
C='Escócia, mil novecentos e vinte e três. Uma fazenda de ovelhas. A mãe foi pro campo de turfa com o menino e a irmã. O pequeno cansou de brincar, deitou no capim... e dormiu. Quando voltaram... ele tinha SUMIDO. Vizinhos e polícia procuraram três dias. Nada. E de noite, o morro congelava. No quarto dia, um pastor vizinho, o seu Robert, foi buscar ovelhas fugidas. As ovelhas voltaram. O cachorro... NÃO. Ele assobiou. O collie veio... e foi embora DE NOVO. Pro mesmo lado. O pastor entendeu. E foi atrás. No meio do junco... o menino. Dormindo. Fraco, gelado... mas VIVO. Sabe por que ninguém achou? Ele escalou um muro de pedra de um metro e meio. Ninguém imaginou... e ninguém olhou do outro lado. Só o cachorro olhou. Cê acha que cachorro sabe quando alguém tá em perigo? Comenta SIM ou NÃO. Porque esse menino de dois anos...'
d=os.path.dirname(os.path.abspath(__file__))
if 'g' in sys.argv: gen(G,os.path.join(d,'gancho'))
if 'c' in sys.argv: gen(C,os.path.join(d,'corpo'),prev=G)
