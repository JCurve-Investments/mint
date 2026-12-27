"""Runs a recorder with its clock moved back by H hours (for tests only). usage: test_record.py MODULE H --dir DIR [...]"""
import sys,time,importlib;sys.path.insert(0,'.');mod,H=sys.argv[1],float(sys.argv[2]);sys.argv=[mod]+sys.argv[3:]
R=importlib.import_module(mod);R.now=lambda:time.time()-H*3600
if H and hasattr(R.net,'skew'):
    class N(R.Net): skew=property(lambda s:0,lambda s,v:None)
    R.net.__class__=N;R.net.__dict__.pop('skew',None)
R.main()
