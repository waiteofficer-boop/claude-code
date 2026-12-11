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
G='E se você dormisse hoje... e acordasse no Brasil de DOIS MIL E CEM?'
C='Primeira coisa estranha: cadê todo mundo? O Brasil ia ter uns quarenta milhões de pessoas a MENOS. É como se sumisse uma São Paulo inteira. Aí você sai na rua... e só vê VOVÔ. Pra cada criança, ia ter TRÊS idosos. Parquinho vazio. Fila do banco lotada. Aí você vai pra praia... e o mar subiu MEIO metro. Em Santos, no pior cenário, até setenta centímetros. Aquela faixa de areia? Sumiu um pedaço. E o mais doido? Se você tem vinte anos hoje... em dois mil e cem você teria noventa e quatro. Ou seja: talvez você nem precise de máquina do tempo. É só esperar. Comenta DOIS MIL E CEM se você quer chegar lá.'
d=os.path.dirname(os.path.abspath(__file__))
if 'g' in sys.argv: gen(G,os.path.join(d,'gancho'))
if 'c' in sys.argv: gen(C,os.path.join(d,'corpo'),prev=G)
