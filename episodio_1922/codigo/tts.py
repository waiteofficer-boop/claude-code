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
G='E se você dormisse hoje... e acordasse no Brasil de MIL NOVECENTOS E VINTE E DOIS?'
C=('Cê abre o olho... e tá no Rio de Janeiro, a capital do Brasil. É sete de setembro, e o país tá fazendo CEM anos de independência. Pra comemorar, montaram uma exposição GIGANTE, com palácios do lado do mar. E sabe o que tinha ali antes? Um MORRO inteiro. Derrubaram o Morro do Castelo pra abrir espaço. Aí, de repente, a multidão para... e fica em volta de um alto-falante. Dele sai a voz do presidente, Epitácio Pessoa... sem fio NENHUM! É a primeira transmissão de rádio pública do Brasil. Só que eram uns oitenta aparelhos pra ouvir, e o som chegava cheio de chiado. À noite, tocou até ópera, direto do Theatro Municipal. E rádio de verdade, todo dia, só ia existir no ano seguinte. Cê trocaria seu celular por um rádio chiando? Comenta TROCARIA. Porque se você acordasse no Brasil de mil novecentos e vinte e dois...')
d=os.path.dirname(os.path.abspath(__file__))
if 'g' in sys.argv: gen(G,os.path.join(d,'gancho'))
if 'c' in sys.argv: gen(C,os.path.join(d,'corpo'),prev=G)
