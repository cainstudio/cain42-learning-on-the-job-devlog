#!/bin/bash
cd /root/cain-work/pay1-20261216
A=FIXED,ONLINE,NOFEED,ON_W,ON_X,ON_T,ON_WX,ON_WT,ON_N,ON_NWX,ON_WF,ON_WXF,ON_WXR,TEACHER
job(){ for s in $2; do for w in STRUCT HIER FLAT; do nice -n 12 python3 -B lik2.py $1 $w $s 300 25 3000 runs/lik2_$1.jsonl $A || echo fail $1 $w $s; done; done; }
job str "2 3 4 5 6 7" & job grid "2 3 4 5" & wait; echo DEV2_DONE
