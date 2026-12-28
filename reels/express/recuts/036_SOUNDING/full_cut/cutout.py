import onnxruntime as ort,cv2,numpy as np,sys
S=ort.InferenceSession('mat/isnet-general-use.onnx');nm=S.get_inputs()[0].name
for k,f in dict(above='new2/ab_sounding_above_clip_take2',nar='new2/sounding_narrows_clip_take2',way='new2/sounding_way_out_clip_take2').items():
    c=cv2.VideoCapture(f+'.mp4');M=[]
    while 1:
        o,x=c.read()
        if not o:break
        if k=='above':y0=max(0,0);crop=x[230:630,90:390]
        else:crop=x
        b=cv2.convertScaleAbs(crop,alpha=1.7,beta=10);r=cv2.resize(cv2.cvtColor(b,4),(1024,1024)).astype(np.float32);r=r/max(r.max(),1)-.5
        m=S.run(None,{nm:r.transpose(2,0,1)[None]})[0][0,0];m=(m-m.min())/(np.ptp(m)+1e-6);m=cv2.resize(m,(crop.shape[1],crop.shape[0]),interpolation=3)
        g=np.zeros(x.shape[:2],np.float32)
        if k=='above':g[230:630,90:390]=m
        else:g=m
        M.append((g*255).astype(np.uint8))
        if len(M)==41:cv2.imwrite(f'/tmp/m_{k}.png',np.hstack([x,cv2.cvtColor(M[-1],8)]))
    np.save(f'mat/{k}.npy',np.array(M));print(k,len(M))
