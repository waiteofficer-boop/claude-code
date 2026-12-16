import json, urllib.request
K = 'chave-injetada-pelo-proxy'
VID = 'mmq78lUOnWsQ2wsR3qPl'           # "Elad - Parceiro (reacao)" (pegada aprovada pelo dono)
L = {'r1': 'Hoje?! Cheguei na festa!', 'r2': 'Quatro anos?! Minha reforma demorou mais!', 'r3': 'Cof, cof! Que poeira!', 'r4': 'Cinquenta em cinco?! Tá doido!'}
for k, t in L.items():
    body = dict(text=t, model_id='eleven_multilingual_v2', voice_settings=dict(stability=0.45, similarity_boost=0.85, style=0.35, use_speaker_boost=True))
    rq = urllib.request.Request(f'https://api.elevenlabs.io/v1/text-to-speech/{VID}?output_format=mp3_44100_128', data=json.dumps(body).encode(), headers={'xi-api-key': K, 'Content-Type': 'application/json'})
    open(k + '.mp3', 'wb').write(urllib.request.urlopen(rq).read()); print(k, len(t))
