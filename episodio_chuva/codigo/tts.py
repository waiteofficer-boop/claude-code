import json,sys,os,base64,urllib.request
K='chave-injetada-pelo-proxy'          # a chave real fica nas configurações do ambiente (segredo de rede); nunca no código
VID='vxoYkFfznscchLxmpC5s'
def gen(text,out,prev=None):
    body=dict(text=text,model_id='eleven_multilingual_v2',voice_settings=dict(stability=0.5,similarity_boost=0.85,style=0.2,use_speaker_boost=True))
    if prev: body['previous_text']=prev
    rq=urllib.request.Request(f'https://api.elevenlabs.io/v1/text-to-speech/{VID}/with-timestamps?output_format=mp3_44100_128',data=json.dumps(body).encode(),headers={'xi-api-key':K,'Content-Type':'application/json'})
    d=json.load(urllib.request.urlopen(rq))
    open(out+'.mp3','wb').write(base64.b64decode(d['audio_base64']));json.dump(d['alignment'],open(out+'.json','w'))
    print(out,len(text))
G='Nessa cidade, toda vez que você reclama, começa a chover na sua cabeça.'
C='Menos na minha. Que calor! Que calor! Que calor! O motorista reclamou do trânsito: garoa. A dona da loja reclamou do preço: tempestade. E o prefeito reclamou da chuva... e virou enchente. Já eu reclamo o dia inteiro. E nada. Que calor! Que calor! Que calor! O Joca não acreditou. Me fez reclamar da segunda-feira. Nada. Da internet lenta... nada. Aí ele reclamou de mim... e caiu um raio. Aí ele olhou pro meu chapéu. Esse que eu nunca tiro. É. Não é chapéu... é guarda-chuva. Comenta CHUVA, que eu não reclamo. Porque nessa cidade, toda vez que você reclama, começa a chover na sua cabeça...'
d=os.path.dirname(os.path.abspath(__file__))
if 'g' in sys.argv: gen(G,os.path.join(d,'gancho'))
if 'c' in sys.argv: gen(C,os.path.join(d,'corpo'),prev=G)
