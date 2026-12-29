exec(open('sky2.py').read().split('for src,out in((')[0])
i=rd('belfast_sunset_puresky'); i=cv2.resize(i,(8192,4096),interpolation=cv2.INTER_AREA) if i.shape[0]!=4096 else i; info(i,'belfast'); m=np.median(Lm(i)[:2048]); i=np.minimum(i,m*400)/m*.25
cv2.imwrite('sky/reveal.hdr',i[...,::-1].astype(np.float32)); info(i,'out')
j=np.roll(i,0,1); l=cv2.resize(j,(2048,1024),interpolation=cv2.INTER_AREA)[380:540]; cv2.imwrite('out/skyr.jpg',(np.clip(1-np.exp(-l*1.2),0,1)**(1/2.2)*255)[...,::-1])
# the slice of sky the camera can see (azimuth +-75 deg about the sun, elevation -6..80), full 8k sharpness; a small copy lights the scene
W=8192; roll=int(round((-36.1)/360*W)); k=np.roll(i,roll,1)   # sun now at the centre column
S=k[int((90-80)/180*4096):int((90+6)/180*4096),int(W/2-75/360*W):int(W/2+75/360*W)]; l=Lm(k); y,x=np.unravel_index(cv2.GaussianBlur(l,(0,0),9).argmax(),l.shape); print('sun col',x,'of',W/2)
cv2.imwrite('sky/reveal_view.hdr',S[...,::-1].astype(np.float32)); cv2.imwrite('sky/reveal_s.hdr',cv2.resize(i,(2048,1024),interpolation=cv2.INTER_AREA)[...,::-1]); print(S.shape)
