import json
END=35.4
L=[(.04,.03,1.36,'youve'),(1.5,1.76,2.78,'same'),(2.62,3.05,4.03,'different'),(3.75,5.42,6.95,'repeat'),(5.38,7.18,8.52,'and'),
(7.35,9.10,10.52,'isnt'),(9.05,10.79,11.62,'volume'),(10.25,13.02,14.26,'echo'),(11.56,14.45,15.97,'because'),(13.55,16.42,17.68,'younot'),
(15.2,18.2,19.98,'rings'),(17.4,20.74,23.56,'every'),(20.65,26.42,27.37,'change'),(21.7,27.69,29.06,'fence'),(23.5,29.65,32.12,'tree'),
(26.35,32.58,34.15,'grows'),(30.3,36.1,37.02,'rooted'),(31.55,37.46,39.02,'keep'),(33.8,39.4,40.75,'let')]
W=json.load(open('words.json'))
def t2n(r):
    for a,b,c,_ in L:
        if b-.15<=r<c+.03:return a+max(0,r-b)
_t=t2n
def t2n(r):   # a line's first word takes the line's measured start (Whisper is loose there)
    for a,b,c,_ in L:
        if b-.5<=r<=b+.12:return a+.02
    return _t(r)
