import json, sys, os, base64, urllib.request
K = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '.el_key')).read().strip()
VID = 'mmq78lUOnWsQ2wsR3qPl'           # "Elad - Parceiro (reacao)" (pegada aprovada pelo dono)
L = {'r1': 'Ué... sumiu geral?!', 'r2': 'Vai, vovô!', 'r3': 'Anda, fila!', 'r4': 'Cadê a areia?!', 'r5': 'Noventa e QUATRO?!'}
for k, t in L.items():
    body = dict(text=t, model_id='eleven_multilingual_v2', voice_settings=dict(stability=0.45, similarity_boost=0.85, style=0.35, use_speaker_boost=True))
    rq = urllib.request.Request(f'https://api.elevenlabs.io/v1/text-to-speech/{VID}?output_format=mp3_44100_128', data=json.dumps(body).encode(), headers={'xi-api-key': K, 'Content-Type': 'application/json'})
    open(k + '.mp3', 'wb').write(urllib.request.urlopen(rq).read()); print(k, len(t))
