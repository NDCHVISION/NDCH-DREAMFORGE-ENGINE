import json
END=38.6
# (new start of the line, raw start, raw end, tempo) in the clean narration; onset = raw start
L=[(.05,0.0,2.0,'Faith'),(2.35,2.5,3.6,'Nobody'),(4.15,7.48,8.80,'The old'),(5.75,9.25,10.95,'The ground'),(7.75,11.38,13.85,'Every instinct'),
(10.95,15.45,17.55,'But'),(13.3,18.05,19.75,'Every early'),(15.05,19.76,22.36,'Every promise'),(18.6,25.10,26.85,'Free fall'),(20.65,27.03,31.0,"It's"),
(25.0,31.31,32.60,'Heart'),(26.6,32.97,34.0,'Nothing'),(28.0,34.44,36.0,'Wondering'),(30.75,38.46,39.12,'It was'),(32.0,39.40,41.40,'Stop'),(34.35,41.74,42.6,'You packed'),(35.65,43.10,44.0,'Now')]
W=json.load(open('words.json'))
def t2n(r):
    for a,b,c,_ in L:
        if b-.12<=r<c+.02:return a+max(0,r-b)
