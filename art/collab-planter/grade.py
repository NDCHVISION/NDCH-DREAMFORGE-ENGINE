"""EXR -> graded frames in a near-lossless part. python grade.py <shot> <a> <b> <exr dir> <out.mp4>"""
import sys,os,subprocess,numpy as np
import post0 as P,shots as S
n,a,b,d,o=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4],sys.argv[5]; p=None
for f in range(a,b):
    x,z=P.exr(f'{d}/{n}_{f:04d}.exr'); g=P.grade(x,z,S.R[n].ex,S.R[n].fog)
    if p is None: h,w=g.shape[:2]; p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb48le','-s',f'{w}x{h}','-r','24','-i','-','-c:v','libx264','-preset','slow','-crf','9','-pix_fmt','yuv444p10le','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-vf','scale=out_color_matrix=bt709:out_range=tv',o],stdin=subprocess.PIPE)
    p.stdin.write((g*65535+.5).astype(np.uint16).tobytes())
p.stdin.close(); p.wait(); print('part',o,p.returncode)
