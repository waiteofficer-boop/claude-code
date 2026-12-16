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
G='E se você dormisse hoje... e acordasse no Brasil de MIL NOVECENTOS E SESSENTA?'
C=('Cê abre o olho... e tá no meio do NADA. Poeira vermelha, cerrado... e do nada, uma cidade INTEIRA, novinha. É Brasília, e ela tá sendo inaugurada HOJE. '
   'Até ontem, a capital do Brasil era o Rio de Janeiro. Essa cidade foi levantada em uns quarenta e um meses. Menos de QUATRO anos! '
   'Lá de cima, ela tem formato de AVIÃO. O plano é do Lúcio Costa, e os prédios são do Oscar Niemeyer. O Congresso tá ali, branquinho, com as duas torres e as duas cúpulas. '
   'Mas tem um detalhe: muita coisa ainda tá vazia. Prédio sem morador, avenida sem carro... e muita, MUITA poeira. '
   'Quem ergueu tudo isso foram os candangos: dezenas de milhares de trabalhadores que vieram do Brasil inteiro. E o presidente JK prometeu cinquenta anos em cinco. '
   'Cê teria coragem de morar aqui em mil novecentos e sessenta? Comenta MORARIA. Porque se você acordasse no Brasil de mil novecentos e sessenta...')
d=os.path.dirname(os.path.abspath(__file__))
if 'g' in sys.argv: gen(G,os.path.join(d,'gancho'))
if 'c' in sys.argv: gen(C,os.path.join(d,'corpo'),prev=G)
