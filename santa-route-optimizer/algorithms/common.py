import numpy as np

def length(d,t): return float(d[t,np.roll(t,-1)].sum())
