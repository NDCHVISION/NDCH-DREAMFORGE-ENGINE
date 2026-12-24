import json,os
L=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'vo/lips.json')))
VO=dict(a1=1.05,a2=2.75,a3=4.35,b1=6.95,b2=9.05,b3=10.95,b4=13.05,c1=18.15); TX=dict(a1="Twelve trucks.",a2="One of me.",a3="I\u2019ve done worse math.",b1="You want a speech?",b2="It\u2019s cold brew.",b3="Steeped eighteen hours.",b4="Nobody clapped.",c1="Next truck.")
CAPS=[(k,v,v+L[k]['dur']+.35,TX[k]) for k,v in VO.items()]; CARDT=20.05; CAPY=1560; END=22.5
