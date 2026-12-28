# python3 draw.py OUT DATA [FONT.ttf]   (data: pl_<compiler><offset>.txt and rust/u<offset>.txt, written by run.sh)
# Percentage charts; also prints the table by key length.
import statistics as st, sys
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
OUT,D=sys.argv[1:3]
if len(sys.argv)>3: fm.fontManager.addfont(sys.argv[3])
INK,MUTED,GRID='#10131a','#555b66','#dfe4ea'; C={'gcc 13.3':'#1baf7a','clang 18.1':'#4a3aa7'}
plt.rcParams.update({'font.family':'Literata' if len(sys.argv)>3 else 'DejaVu Sans','font.size':12.5,'text.color':INK,'axes.labelcolor':MUTED,'xtick.color':MUTED,'ytick.color':MUTED,'axes.edgecolor':'#b8bfc9','axes.grid':True,'axes.grid.axis':'y','grid.color':GRID,'axes.spines.top':False,'axes.spines.right':False,'axes.axisbelow':True})
def load(c):
    r={}
    for k in (0,16,32,48):
        for l in open(f'{D}/pl_{c}{k}.txt'):
            f=l.split(); r.setdefault(int(f[0]),[]).append([float(x) for x in f[1:]])
    return {n:[st.mean(x[i] for x in v) for i in range(4)] for n,v in r.items()}
R={'gcc 13.3':load('gcc'),'clang 18.1':load('clang')}
pc=lambda d,n,i=0:100*(d[n][i+1]/d[n][i]-1)
# laptop: medians of 3 runs, averaged over the four placements; Windows gcc 15.2, 15.2, 15.1, then WSL gcc 13.3 and clang 18.1
LAP=[l.split() for l in '''2 -18 -19 -18 -21 -12
4 -6 -7 -4 -8 -13
8 -11 -11 -11 -15 -17
16 -11 -12 -10 -13 -18
17 -9 -10 -9 -17 -10
25 -8 -9 -9 -18 -10
32 -8 -9 -9 -19 -11
50 -4 -5 -6 -3 -4
64 -6 -5 -6 -3 -4
80 -1 -2 -1 -1 -3
112 -1 -2 -1 -1 -2
113 1 1 1 -3 2
160 -2 -2 -2 -4 3
256 -2 -2 -2 -4 3
1024 -2 1 -2 0 0
4096 -2 0 -2 0 0'''.splitlines()]
LAP={int(r[0]):[float(x) for x in r[1:]] for r in LAP}
pct=lambda v:'0%' if round(v)==0 else f'{"−" if v<0 else "+"}{abs(round(v))}%'
def fig(t,s):
    f,a=plt.subplots(figsize=(11,4.9)); f.subplots_adjust(left=.075,right=.89,top=.74,bottom=.13)
    f.text(.03,.935,t,fontsize=18,va='top'); f.text(.03,.855,s,fontsize=12,color=MUTED,va='top'); a.axhline(0,color=INK,lw=2.4,label='C before the change')
    a.tick_params(length=0); a.set_ylim(-30,10); a.set_yticks([-30,-20,-10,0,10],['−30%','−20%','−10%','Before','+10%']); return f,a
def curves(name,t,s,lo,hi,ticks,i=0,off=(0,0)):
    f,a=fig(t,s)
    for (c,d),o in zip(R.items(),off):
        X=[n for n in sorted(d) if lo<=n<=hi]; Y=[pc(d,n,i) for n in X]; a.plot(X,Y,color=C[c],lw=2,label=f'After, {c}')
        a.annotate(c,(X[-1],Y[-1]),(8,o),textcoords='offset points',va='center')
    if hi>128: a.set_xscale('log',base=2); a.minorticks_off()
    a.set_xticks(ticks,[f'{x//1024} KB' if x>=1024 else str(x) for x in ticks]); a.set_xlabel('Key length in bytes' if hi<=128 else 'Key length')
    f.legend(*a.get_legend_handles_labels(),frameon=False,ncols=3,loc='upper right',bbox_to_anchor=(.9,.82))
    f.savefig(f'{OUT}/{name}.png',dpi=200); plt.close(f)
curves('1-short-keys','Short keys: change in time per call','Independent keys of 1 to 128 bytes, Intel Xeon cloud machine. Below the black line is faster.',1,128,[1,16,32,48,64,80,96,112,128])
curves('2-all-lengths','All lengths: change in time per call','Independent keys, 1 byte to 16 KB, Intel Xeon cloud machine. Below the black line is faster.',1,16384,[1,4,16,64,256,1024,4096,16384])
f,a=fig('Laptop: change in time per call','Independent keys, five compiler builds, Intel Core i5-12450HX. Below the black line is faster.')
X=list(LAP)
for j in range(4): a.plot(range(len(X)),[LAP[n][j] for n in X],color=C['gcc 13.3'],lw=2,marker='o',ms=5,mec='white',mew=.8,label='After, gcc 13 and 15, four builds' if j==0 else None)
a.plot(range(len(X)),[LAP[n][4] for n in X],color=C['clang 18.1'],lw=2,marker='o',ms=6,mec='white',mew=.8,label='After, clang 18.1')
a.set_xticks(range(len(X)),[f'{x//1024} KB' if x>=1024 else str(x) for x in X]); a.set_xlabel('Key length in bytes (steps are not to scale)')
f.legend(*a.get_legend_handles_labels(),frameon=False,ncols=3,loc='upper right',bbox_to_anchor=(.9,.82)); f.savefig(f'{OUT}/3-laptop.png',dpi=200); plt.close(f)
curves('4-dependent-keys','When each hash waits for the previous one','Change in time per call, 1 to 128 bytes, Intel Xeon cloud machine. Below the black line is faster.',1,128,[1,16,32,48,64,80,96,112,128],2,(0,10))
# data/rust/u*.txt columns: C before, C after with clang 23 (then clang 18 before, after), Rust; the same five for dependent keys
r={}
for k in (0,16,32,48):
    for l in open(f'{D}/rust/u{k}.txt'):
        x=l.split(); r.setdefault(int(x[0]),[]).append([float(v) for v in x[1:]])
r={n:[st.mean(x[i] for x in v) for i in range(10)] for n,v in r.items()}
f,a=plt.subplots(1,2,figsize=(11,4.9),sharey=True); f.subplots_adjust(left=.075,right=.975,top=.74,bottom=.13,wspace=.06)
f.text(.03,.935,'C and Rust: time compared with the current C',fontsize=18,va='top'); f.text(.03,.855,'Same hashes, same LLVM 23, independent keys, Intel Xeon cloud machine. Below the black line is faster.',fontsize=12,color=MUTED,va='top')
for q,(lo,hi,tk) in zip(a,((1,128,[1,16,32,48,64,80,96,112,128]),(128,16384,[128,512,2048,8192]))):
    X=[n for n in sorted(r) if lo<=n<=hi]
    q.axhline(0,color=INK,lw=2.4,label='C before the change')
    for i,col,lab in ((1,'#c1121f','C after the change'),(4,'#2a78d6','Rust')): q.plot(X,[100*(r[n][i]/r[n][0]-1) for n in X],color=col,lw=2,label=lab)
    q.tick_params(length=0); q.set_ylim(-30,20); q.set_yticks([-30,-20,-10,0,10,20],['−30%','−20%','−10%','Before','+10%','+20%'])
    if lo>1: q.set_xscale('log',base=2); q.minorticks_off()
    q.set_xticks(tk,[f'{x//1024} KB' if x>=1024 else str(x) for x in tk]); q.set_xlabel('Key length in bytes' if lo==1 else 'Key length')
f.legend(*a[0].get_legend_handles_labels(),frameon=False,ncols=3,loc='upper right',bbox_to_anchor=(.98,.83)); f.savefig(f'{OUT}/5-rust.png',dpi=200); plt.close(f)
g,c=R.values()
print('| Key length | cloud gcc 13.3 | cloud clang 18.1 | laptop gcc, 4 builds | laptop clang 18.1 |\n|---|---|---|---|---|')
for n in (2,4,8,16,25,32,64,112,160,256,1024,4096):
    l=sorted(LAP[n][:4]); print(f'| {n} | {pct(pc(g,n))} | {pct(pc(c,n))} | '+(pct(l[0]) if pct(l[0])==pct(l[3]) else f'{pct(l[0])} to {pct(l[3])}')+f' | {pct(LAP[n][4])} |')
