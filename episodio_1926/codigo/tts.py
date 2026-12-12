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
G='E se você dormisse hoje... e acordasse no Brasil de MIL NOVECENTOS E VINTE E SEIS?'
C='Primeira coisa: cadê seu celular? Nem TV existia. Só rádio... e olhe lá. Aí você vai comprar uma Coca. NÃO TEM. A Coca-Cola só chegou no Brasil uns quinze anos depois. Copa do Mundo? Também não. A primeira só ia acontecer em mil novecentos e trinta. E se você é mulher... nem VOTAR você podia. Isso só mudou em trinta e dois. O Brasil inteiro tinha uns trinta e poucos milhões de pessoas. Menos que o estado de São Paulo hoje. E o pior: não existia antibiótico. Uma infecção que hoje você cura na farmácia... podia te MATAR. A expectativa de vida não chegava nem a quarenta e cinco anos. Ou seja: se você tem vinte anos hoje... lá você já estaria quase na METADE da vida. Comenta MIL NOVECENTOS E VINTE E SEIS se você voltaria.'
d=os.path.dirname(os.path.abspath(__file__))
if 'g' in sys.argv: gen(G,os.path.join(d,'gancho'))
if 'c' in sys.argv: gen(C,os.path.join(d,'corpo'),prev=G)
