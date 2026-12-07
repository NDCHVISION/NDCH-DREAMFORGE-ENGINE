"""Depth Anything V2 Small (Apache-2.0, ONNX, onnx-community/depth-anything-v2-small) on each 1242x2208 plate at
518x924, scaled back up: plates/pdepth01..10.npy (0 far .. 1 near, normalised per plate).
usage: python3 depth.py   (expects da2s.onnx: huggingface.co/onnx-community/depth-anything-v2-small/resolve/main/onnx/model.onnx)"""
import onnxruntime as ort, numpy as np, cv2
s = ort.InferenceSession('da2s.onnx'); name = s.get_inputs()[0].name
for i in range(1, 11):
    im = cv2.imread(f'plates/plate{i:02d}.png')[:, :, ::-1].astype(np.float32) / 255
    x = (cv2.resize(im, (518, 924), interpolation=cv2.INTER_AREA) - [0.485, 0.456, 0.406]) / [0.229, 0.224, 0.225]
    d = s.run(None, {name: x.transpose(2, 0, 1)[None].astype(np.float32)})[0].squeeze()
    d = (d - d.min()) / (d.max() - d.min() + 1e-6)
    np.save(f'plates/pdepth{i:02d}.npy', cv2.resize(d, (1242, 2208), interpolation=cv2.INTER_CUBIC).astype(np.float32))
    print(f'pdepth{i:02d}.npy')
