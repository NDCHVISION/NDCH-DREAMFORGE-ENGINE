"""masters (art/NN_*.png, 1024x1536) -> plates/plateNN.png (1280x1920) + plates/pdepthNN.npy (Depth Anything V2 small)."""
import glob, os, numpy as np, cv2, onnxruntime as ort
os.makedirs('plates', exist_ok=True)
s = ort.InferenceSession('/home/claude/work/recall3/da2s.onnx'); name = s.get_inputs()[0].name
for i, f in enumerate(sorted(glob.glob('art/[0-9][0-9]_*.png')), 1):
    im = cv2.imread(f); im = cv2.resize(im, (1280, 1920), interpolation=cv2.INTER_LANCZOS4)
    cv2.imwrite(f'plates/plate{i:02d}.png', im)
    x = (cv2.resize(im[:, :, ::-1].astype(np.float32) / 255, (518, 784), interpolation=cv2.INTER_AREA) - [0.485, 0.456, 0.406]) / [0.229, 0.224, 0.225]
    d = s.run(None, {name: x.transpose(2, 0, 1)[None].astype(np.float32)})[0].squeeze()
    d = (d - d.min()) / (d.max() - d.min() + 1e-6)
    np.save(f'plates/pdepth{i:02d}.npy', cv2.resize(d, (1280, 1920), interpolation=cv2.INTER_CUBIC).astype(np.float32))
    print(i, f)
