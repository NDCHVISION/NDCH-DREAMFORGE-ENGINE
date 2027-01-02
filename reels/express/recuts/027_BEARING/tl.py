b=.7085                       # half beat of the track, 84.7 bpm
O=b*.5
K=lambda k:k*b+(O if k>=12.9 else 0)      # one beat of silence after the question
END=K(34.4)
BACK=END-1.45                   # the broken chain begins to draw itself together                     # 22.67
SNAP=11.05+O
L=[(.04,0.0,2.52),(2.72,2.82,4.06),(4.20,5.48,6.12),(4.98,6.60,7.42),(6.10,7.99,10.62),(SNAP-1.80,13.06,16.92),(13.42+O,19.96,21.92),(15.55+O,22.56,24.72),(18.02+O,25.66,26.36),(19.30+O,28.9,30.75)]
