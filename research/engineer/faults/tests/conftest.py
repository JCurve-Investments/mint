import atexit, os, shutil, sys, tempfile, pytest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
if not os.environ.get("MINT_SCRATCH"): os.environ["MINT_SCRATCH"] = tempfile.mkdtemp(prefix="mint_faults_"); atexit.register(shutil.rmtree, os.environ["MINT_SCRATCH"], True)
import world
from world import *

@pytest.fixture(scope="session")
def base():
    b = Base(); yield b; b.close()

class Case:
    """a day of the clean run is copied, the fault is planted, the timetable goes on; the outside check looks every day at 13:21"""
    def __init__(self, base): self.base = base; self.worlds = []
    def __call__(self, start, end, plant=None, ups=True, skip=None, outside=False, refs=True, mixs=True):
        w = self.base.fork(start); self.worlds.append(w); w.alarm = []
        if not ups: self.base.upstream(w)
        if plant: plant(w)
        d, e = (at(x.year, x.month, x.day, 18) for x in (day(start), day(end)))
        while d < e:
            w.go(d, d + DAY, ups=ups, skip=skip, refs=refs, mixs=mixs); d += DAY
            if outside: w.alarm += w.outside(d.replace(hour=13, minute=21))
        return w
    def off(self, w, k, book, worst=True):
        """largest difference from the clean run, in points"""
        X, Y = ({r["day"]: float(r["equity"]) for r in z.rows(k) if r["book"] == book} for z in (w, self.base.w)); c = sorted(set(X) & set(Y)); v = [points(X[d], Y[d]) for d in c]; return max(v, key=abs) if worst else v[-1]
    def last(self, w, k): return max((r["day"] for r in w.rows(k)), default="")

@pytest.fixture
def case(base):
    c = Case(base); yield c; [w.close() for w in c.worlds]
