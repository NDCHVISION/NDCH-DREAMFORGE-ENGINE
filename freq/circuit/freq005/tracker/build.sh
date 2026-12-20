#!/usr/bin/env bash
cd "$(dirname "$0")" && python3 -c "
h=open('head.js').read(); p=open('post.js').read()
open('machu.html','w').write(h+'\n'+open('machu_world.js').read()+'\n'+p+'\n'+open('machu_time.js').read())"
