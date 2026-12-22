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
G='E se você dormisse hoje... e acordasse no Brasil de MIL OITOCENTOS E OITENTA E SETE?'
C=('Cê abre o olho... e tá no sertão da Bahia, no meio da caatinga. Na sua frente tem uma pedra de metal, com mais de dois metros. Ela caiu do CÉU. Um menino achou ela em mil setecentos e oitenta e quatro, cuidando do gado. No ano seguinte, tentaram levar ela num carro de boi... o carro quebrou na descida, e a pedra rolou pro fundo de um riacho. Ficou lá mais de CEM anos. Agora, o imperador Dom Pedro Segundo quer essa pedra no Rio de Janeiro. Só que ela pesa mais de CINCO toneladas. Então botam trilho na frente da carroça, pedaço por pedaço, e os bois vão puxando. São cento e treze quilômetros até o trem... e leva cento e vinte e seis DIAS. Menos de um quilômetro por dia! E no caminho, a pedra ainda caiu da carroça, várias vezes. Hoje, ela tá no Museu Nacional, no Rio... e sobreviveu até ao incêndio de dois mil e dezoito. Cê ajudaria a empurrar? Comenta EMPURRO. Porque se você acordasse no Brasil de mil oitocentos e oitenta e sete...')
d=os.path.dirname(os.path.abspath(__file__))
if 'g' in sys.argv: gen(G,os.path.join(d,'gancho'))
if 'c' in sys.argv: gen(C,os.path.join(d,'corpo'),prev=G)
