#!/bin/bash
cd /root/cain-work/pay1-20261216
for s in 1 2 3 4; do for w in HIER STRUCT FLAT; do for d in str grid; do nice -n 12 python3 -B online3.py $d $w $s 300 50 3000 runs/pilot3.jsonl || echo "fail $d $w $s"; done; done; done; echo PILOT3_DONE
