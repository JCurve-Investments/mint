"""Passive alarm beside the paper tests: its own process, its own quotes, its own two files. It reads one JSON line per slot from standard input:
    {"slot": 1766620800, "kind": "level", "answers": {"A": [price, stamp], "B": [price, stamp], "C": null}}
and only appends alarms to a text file. Usage: python3 -I watch.py ALARMS.txt MEMORY.json   It prints nothing, returns no price and never stops on a bad line."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from priceguard2 import Guard
def main(alarms, memory, lines, age=600):
    def write(x):
        with open(alarms, "a") as f: f.write(x + "\n")
    G = {k: Guard(kind=k, stamped=True, age=age, passive=True, write=write) for k in ("level", "move")}
    if os.path.exists(memory):
        try:
            with open(memory) as f: old = json.load(f)
            for k, t in old.items(): G[k].loads(t)
        except Exception as e: write(f"memory not readable ({type(e).__name__}): starting empty")
    for x in lines:
        try: d = json.loads(x); G[d["kind"]].update(d["slot"], d["answers"])
        except Exception as e: write(f"line not readable: {type(e).__name__}"); continue
        with open(memory + ".new", "w") as f: json.dump({k: g.dumps() for k, g in G.items()}, f)
        os.replace(memory + ".new", memory)
if __name__ == "__main__": main(sys.argv[1], sys.argv[2], sys.stdin)
