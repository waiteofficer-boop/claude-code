import cv2, numpy as np, subprocess, sys, mediapipe as mp
from mediapipe.tasks import python as mpt
from mediapipe.tasks.python import vision
src, t0, dur, out = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
model = sys.argv[5]
W, H = 720, 1280
seg = vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(base_options=mpt.BaseOptions(model_asset_path=model), output_confidence_masks=True, output_category_mask=False))
vf = f'scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps=30'
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', t0, '-t', dur, '-i', src, '-vf', vf, '-an', '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p', out + '.mp4'], check=True)
rd = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', out + '.mp4', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
wr = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-c:v', 'libvpx-vp9', '-pix_fmt', 'yuva420p', '-b:v', '3M', '-deadline', 'good', '-cpu-used', '4', '-auto-alt-ref', '0', out + '.webm'], stdin=subprocess.PIPE)
prev = None; n = 0
while True:
    buf = rd.stdout.read(W * H * 3)
    if len(buf) < W * H * 3: break
    fr = np.frombuffer(buf, np.uint8).reshape(H, W, 3)
    r = seg.segment(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(fr)))
    al = np.clip(((1 - np.squeeze(r.confidence_masks[0].numpy_view())) - 0.3) * 2.0, 0, 1).astype(np.float32)
    # keep only the largest connected blob (the player), drop crowd
    bm = (al > 0.5).astype(np.uint8)
    k, lab, st, _ = cv2.connectedComponentsWithStats(bm, 8)
    if k > 1:
        big = 1 + np.argmax(st[1:, cv2.CC_STAT_AREA])
        keep = cv2.dilate((lab == big).astype(np.uint8), np.ones((25, 25), np.uint8)).astype(np.float32)
        al = al * keep
    if prev is not None: al = 0.65 * al + 0.35 * prev
    prev = al
    al = cv2.GaussianBlur(al, (5, 5), 0)
    wr.stdin.write(np.dstack([fr, (al * 255).astype(np.uint8)]).tobytes()); n += 1
wr.stdin.close(); wr.wait(); rd.wait()
print(out, n, flush=True)
