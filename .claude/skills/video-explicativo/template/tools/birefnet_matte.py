import cv2, numpy as np, subprocess, sys, time, onnxruntime as ort
src_mp4, out_webm, model = sys.argv[1:4]
maxn = int(sys.argv[4]) if len(sys.argv) > 4 else 10**9
so = ort.SessionOptions(); so.intra_op_num_threads = 4
sess = ort.InferenceSession(model, so, providers=['CPUExecutionProvider'])
iname = sess.get_inputs()[0].name
W, H = 720, 1280
MEAN = np.array([0.485, 0.456, 0.406], np.float32); STD = np.array([0.229, 0.224, 0.225], np.float32)
rd = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', src_mp4, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
wr = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-c:v', 'libvpx-vp9', '-pix_fmt', 'yuva420p', '-b:v', '4M', '-deadline', 'good', '-cpu-used', '4', '-auto-alt-ref', '0', out_webm], stdin=subprocess.PIPE)
prev = None; n = 0; t0 = time.time()
while n < maxn:
    buf = rd.stdout.read(W * H * 3)
    if len(buf) < W * H * 3: break
    fr = np.frombuffer(buf, np.uint8).reshape(H, W, 3)
    x = (cv2.resize(fr, (1024, 1024), interpolation=cv2.INTER_LINEAR).astype(np.float32) / 255 - MEAN) / STD
    o = sess.run(None, {iname: x.transpose(2, 0, 1)[None]})[-1][0, 0]
    if o.min() < 0 or o.max() > 1: o = 1 / (1 + np.exp(-o))
    al = cv2.resize(o.astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR)
    bm = (al > 0.5).astype(np.uint8)
    k, lab, st, _ = cv2.connectedComponentsWithStats(bm, 8)
    if k > 2:
        big = 1 + np.argmax(st[1:, cv2.CC_STAT_AREA])
        al = al * cv2.dilate((lab == big).astype(np.uint8), np.ones((31, 31), np.uint8)).astype(np.float32)
    # leve suavização temporal só nas bordas (evita tremor sem borrar movimento)
    if prev is not None:
        edge = (al > 0.05) & (al < 0.95)
        al = np.where(edge, 0.7 * al + 0.3 * prev, al)
    prev = al
    wr.stdin.write(np.dstack([fr, (np.clip(al, 0, 1) * 255).astype(np.uint8)]).tobytes()); n += 1
wr.stdin.close(); wr.wait(); rd.kill()
print(out_webm, n, 'frames', round((time.time() - t0) / max(n, 1), 2), 's/frame', flush=True)
