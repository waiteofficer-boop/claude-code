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
G='E se você dormisse hoje... e acordasse no Brasil de MIL NOVECENTOS E CINQUENTA?'
C=('O país inteiro só fala de uma coisa: a Copa do Mundo é AQUI, e o Maracanã acabou de ficar pronto. '
   'Cê quer ver o jogo na TV? Não dá. A primeira TV do Brasil só vai ao ar em setembro... dois meses DEPOIS. É no rádio mesmo. '
   'Aí cê vai fazer compra. Supermercado? Ainda não chegou. É no armazém, e o dono anota tudo na caderneta: o famoso FIADO. '
   'Quer ligar pra sua mãe em outra cidade? Pede pra telefonista... e espera. Às vezes por HORAS. '
   'E aí chega o grande dia. Dezesseis de julho. Quase duzentas mil pessoas no Maracanã. O Brasil só precisa de um EMPATE. '
   'O Brasil sai na frente... e o Uruguai vira. DOIS A UM. '
   'O estádio inteiro fica em silêncio. Até hoje chamam isso de Maracanaço. '
   'Se cê soubesse o resultado... cê ia avisar a Seleção? Comenta AVISA. Porque se você acordasse no Brasil de mil novecentos e cinquenta...')
d=os.path.dirname(os.path.abspath(__file__))
if 'g' in sys.argv: gen(G,os.path.join(d,'gancho'))
if 'c' in sys.argv: gen(C,os.path.join(d,'corpo'),prev=G)
