
def nearest(d,emit=lambda *a:None,**_):
    t,left=[0],set(range(1,len(d)))
    while left:
        t.append(min(left,key=lambda j:(d[t[-1],j],j))); left.remove(t[-1])
        emit(len(t)-1,t)
    return t,len(t)-1
