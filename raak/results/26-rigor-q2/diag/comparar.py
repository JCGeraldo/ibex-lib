import collections, sys
a=[l.split() for l in open(sys.argv[1])]; b=[l.split() for l in open(sys.argv[2])]
st=collections.defaultdict(lambda: collections.defaultdict(list)); fo=fn=0
for x,y in zip(a,b):
    k=x[0]
    if x[2]=='FAIL' or y[2]=='FAIL': fo+=x[2]=='FAIL'; fn+=y[2]=='FAIL'; continue
    tot_o=float(x[3])+2*float(x[4]); tot_n=float(y[3])+2*float(y[4])
    if tot_o>0: st[k]['holgura total'].append(tot_n/tot_o)
    if float(x[2])>0: st[k]['ev'].append(float(y[2])/float(x[2]))
    if float(x[3])>0: st[k]['resto'].append(float(y[3])/float(x[3]))
print("  evaluaciones %d, fallidas: sin modificar %d, rigurosa %d" % (len(a),fo,fn))
for k in st: print("  escala %-8s"%k, "; ".join("%s min %.3g med %.3g max %.3g"%(m,sorted(v)[0],sorted(v)[len(v)//2],sorted(v)[-1]) for m,v in st[k].items()))
