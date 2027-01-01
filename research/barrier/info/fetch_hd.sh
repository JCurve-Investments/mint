#!/bin/bash
# HistData minutes, gold and silver, through the Hugging Face copy
for d in elthariel/histdata_fx_1m Analyxis/histdata_fx_1m; do echo $d; curl -s "https://huggingface.co/api/datasets/$d/tree/main?recursive=true&limit=1000" | python3 -c "
import json,sys
for x in json.load(sys.stdin):
    if any(k in x['path'].lower() for k in('xau','xag')): print(x['path'],x.get('size'))"; done
