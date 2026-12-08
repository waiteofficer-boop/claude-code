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
G='Esse cachorro morreu em mil oitocentos e noventa e seis... e até hoje continua TRABALHANDO.'
C='Calma. Eu explico. Mil oitocentos e noventa e quatro. Estação de Slough, na Inglaterra. Um filhotinho de três semanas aparece doente na plataforma. O pessoal da estação cuidou dele. Leite, cobertor... e um nome: Jim. Quando ficou bom, ganhou um uniforme: um arreio com uma caixinha de madeira. O trabalho? Pedir moedas pras viúvas e os órfãos dos ferroviários. E a cada moeda que caía... ele LATIA. Mas o Jim não era um cachorro qualquer. Ele sabia sentar, pedir, se fingir de morto... e sentar numa cadeira, de cachimbo na boca e boné na cabeça. Ele apagava fósforo aceso... rosnando. E às vezes ele subia no trem errado. Foi parar em PADDINGTON. Uma vez foi pra Windsor. Quiseram botar ele no trem de volta. Ele recusou... e voltou ANDANDO. Num desfile em mil oitocentos e noventa e seis, a caixinha dele tinha duzentas e sessenta e cinco moedas. Só cinco eram de PRATA. Em dois anos, ele juntou quarenta libras. Uns cinco mil em dinheiro de HOJE. Até que, numa noite de NOVEMBRO... o Jim deitou na plataforma. E não levantou mais. Os passageiros fizeram uma vaquinha... pra ele nunca sair da estação. Ele tá lá até hoje. Ainda arrecadando. Cê deixaria uma moeda?'
d=os.path.dirname(os.path.abspath(__file__))
if 'g' in sys.argv: gen(G,os.path.join(d,'gancho'))
if 'c' in sys.argv: gen(C,os.path.join(d,'corpo'),prev=G)
