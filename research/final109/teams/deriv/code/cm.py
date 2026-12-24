import sys,os,json,glob
os.environ.setdefault("E8_RAW","/tmp/e8/raw");os.environ.setdefault("ENGINE_ROOT","/home/user/wt/ll06yn")
sys.path.insert(0,"/home/user/mint/research/resolve153/teams/micro/code");sys.path.insert(1,"/home/user/mint/research/final109")
import mc;mc.OUT="/tmp/work/f109_deriv/out"
from mc import *
import status as S
OUT=mc.OUT;NEW=f"{RAW}/f109_deriv"
F109=f"{RAW}/f109"
def r4(o):return {k:(round(v,4) if isinstance(v,float) else r4(v) if isinstance(v,dict) else v) for k,v in o.items()}
