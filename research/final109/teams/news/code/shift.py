import numpy as np,pandas as pd
def true(t):
    """Tehran local stamps to UTC. Summer time 22 March to 21 September, abolished after 2022."""
    t=pd.Series(pd.to_datetime(t)).reset_index(drop=True);y=t.dt.year;su=(y<=2022)&(t>=pd.to_datetime(y.astype(str)+"-03-22"))&(t<pd.to_datetime(y.astype(str)+"-09-22"));return (t-pd.to_timedelta(np.where(su,270,210),unit="m")).values
