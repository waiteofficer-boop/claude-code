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
G='Nessa cidade, cada palavra que você fala custa uma moeda.'
C='Menos pra mim. Blá, blá, blá! O padeiro vende pão só apontando. A vizinha dá bom dia com um cartaz. E o prefeito fez um discurso de quatro palavras... e faliu. Já eu falo o dia inteiro. De graça. Blá, blá, blá! O Joca não acreditou. Me fez falar o alfabeto inteiro. Zero moedas. Ele gritou o meu nome na praça... e pagou cinco. Aí ele perguntou: pra onde vai tanta moeda? Pro cofrinho gigante da praça. Aquele de óculos... e bigode. É. O cofre da cidade... sou eu. Comenta MOEDA. Essa é de graça. Porque nessa cidade, cada palavra que você fala custa uma moeda...'
d=os.path.dirname(os.path.abspath(__file__))
if 'g' in sys.argv: gen(G,os.path.join(d,'gancho'))
if 'c' in sys.argv: gen(C,os.path.join(d,'corpo'),prev=G)
