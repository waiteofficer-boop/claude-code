"""Renderiza canvases Synfig em PNG em paralelo, com cache pelo conteúdo. Encoder: grava PIL.Image num mp4 (24 qps) via ffmpeg."""
import os, hashlib, subprocess, shutil
from concurrent.futures import ThreadPoolExecutor


class Renderer:
    def __init__(self, cache_dir, tmp_dir, jobs=None):
        self.cache, self.tmp = cache_dir, tmp_dir
        os.makedirs(cache_dir, exist_ok=True); os.makedirs(tmp_dir, exist_ok=True)
        self.pool = ThreadPoolExecutor(max_workers=jobs or max(2, (os.cpu_count() or 4)))
        self.fut, self.st, self.pend = [], dict(pedidos=0, renderizados=0, reaproveitados=0), set()

    def _job(self, sif_txt, png):
        sp = png[:-4] + '.sif'
        with open(sp, 'w') as f: f.write(sif_txt)
        tmp = png[:-4] + '.tmp.png'
        for _ in range(3):
            subprocess.run(['synfig', sp, '-t', 'png', '-o', tmp, '--time', '0', '-w', '1080', '-h', '1920'],
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            if os.path.exists(tmp) and os.path.getsize(tmp) > 0:
                os.replace(tmp, png); break
        try: os.remove(sp)
        except FileNotFoundError: pass

    def render(self, sif_txt, nome='q'):
        self.st['pedidos'] += 1
        h = hashlib.sha1(sif_txt.encode()).hexdigest()[:20]
        png = os.path.join(self.cache, h + '.png')
        if (os.path.exists(png) and os.path.getsize(png) > 0) or png in self.pend:          # quadro igual já pedido: não renderiza duas vezes
            self.st['reaproveitados'] += 1
        else:
            self.st['renderizados'] += 1
            self.pend.add(png); self.fut.append(self.pool.submit(self._job, sif_txt, png))
        return png

    def finish(self):
        for f in self.fut: f.result()
        self.fut = []
        return dict(self.st)


class Encoder:
    def __init__(self, path, fps=24, size=(1080, 1920)):
        self.p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % size, '-r', str(fps), '-i', '-',
                                   '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', path], stdin=subprocess.PIPE)

    def write(self, im):
        self.p.stdin.write(im.convert('RGB').tobytes())

    def close(self):
        self.p.stdin.close(); self.p.wait()
