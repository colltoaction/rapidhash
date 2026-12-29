# python3 draw.py OUT DATA [FONT.ttf]   (data: pl_<compiler><offset>.txt and rust/u<offset>.txt, written by run.sh)
# Charts of the times; also prints the table by key length.
import statistics as st, sys
from pathlib import Path
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
OUT,D=sys.argv[1:3]
if len(sys.argv)>3: fm.fontManager.addfont(sys.argv[3])
INK,MUTED,GRID='#10131a','#555b66','#dfe4ea'
plt.rcParams.update({'font.family':'Literata' if len(sys.argv)>3 else 'DejaVu Sans','font.size':12.5,'text.color':INK,'axes.labelcolor':MUTED,'xtick.color':MUTED,'ytick.color':MUTED,'axes.edgecolor':'#b8bfc9','axes.grid':True,'axes.grid.axis':'y','grid.color':GRID,'axes.spines.top':False,'axes.spines.right':False,'axes.axisbelow':True})
def load(c):
    r={}
    for k in (0,16,32,48):
        for l in open(f'{D}/pl_{c}{k}.txt'):
            f=l.split(); r.setdefault(int(f[0]),[]).append([float(x) for x in f[1:]])
    return {n:[st.mean(x[i] for x in v) for i in range(4)] for n,v in r.items()}
R={'gcc 13.3':load('gcc'),'clang 18.1':load('clang')}
pc=lambda d,n,i=0:100*(d[n][i+1]/d[n][i]-1)
pct=lambda v:'0%' if round(v)==0 else f'{"−" if v<0 else "+"}{abs(round(v))}%'
OLD,NEW,RUST=INK,'#c1121f','#2a78d6'
SHORT=[1,16,32,48,64,80,96,112,128]; kb=lambda x:f'{x//1024} KB' if x>=1024 else str(x)
def pair(name,title,sub,panels):
    """panels: (heading, key lengths, [(times, color, label)], options)"""
    f,ax=plt.subplots(1,2,figsize=(11,4.9),sharey=panels[0][3].get('top')==panels[1][3].get('top')); f.subplots_adjust(left=.065,right=.975,top=.71,bottom=.13,wspace=.08 if panels[0][3].get('top')==panels[1][3].get('top') else .14)
    f.text(.03,.935,title,fontsize=18,va='top'); f.text(.03,.855,sub+' Lower is faster.',fontsize=12,color=MUTED,va='top')
    for q,(head,X,series,o) in zip(ax,panels):
        q.set_title(head,loc='left',fontsize=13); at=range(len(X)) if o.get('steps') else X
        for Y,col,lab in series: q.plot(at,Y,color=col,lw=2,label=lab,**({'marker':'o','ms':5,'mec':'white','mew':.8} if o.get('steps') else {}))
        if o.get('log'):
            q.set_xscale('log',base=2); q.set_yscale('log'); q.set_yticks(o['y'],[str(v) for v in o['y']]); q.minorticks_off(); q.set_ylim(*o['ylim'])
        else: q.set_ylim(0,o['top']); q.set_yticks(range(0,o['top']+1,1 if o['top']<10 else o['top']//5))
        if o.get('steps'): q.set_xticks(at,[kb(x) for x in X])
        else: q.set_xticks(o['x'],[kb(x) for x in o['x']])
        q.tick_params(length=0,which='both'); q.set_xlabel(o.get('xlabel','Key length in bytes'))
    ax[0].set_ylabel('ns per hash')
    f.legend(*ax[0].get_legend_handles_labels(),frameon=False,ncols=3,loc='upper right',bbox_to_anchor=(.98,.845)); f.savefig(f'{OUT}/{name}.png',dpi=200); plt.close(f)
def cloud(name,title,sub,lo,hi,i,o):
    P=[]
    for c,d in R.items():
        X=[n for n in sorted(d) if lo<=n<=hi]; P.append((c,X,[([d[n][i] for n in X],OLD,'C before the change'),([d[n][i+1] for n in X],NEW,'C after the change')],o))
    pair(name,title,sub,P)
cloud('1-short-keys','Short keys: time per call','Independent keys of 1 to 128 bytes, Intel Xeon cloud machine.',1,128,0,dict(x=SHORT,top=7))
cloud('2-all-lengths','All lengths: time per call','Independent keys, 1 byte to 16 KB, Intel Xeon cloud machine. Both scales are logarithmic.',1,16384,0,dict(x=[1,4,16,64,256,1024,4096,16384],log=True,y=[2,5,10,20,50,100,200,400],ylim=(1.5,600),xlabel='Key length'))
# laptop.txt: key length, then ns before and after for Windows gcc 15.2, 15.2, 15.1, WSL gcc 13.3 and clang 18.1
W={int(l.split()[0]):[float(x) for x in l.split()[1:]] for l in open(Path(__file__).parent/'data/laptop.txt') if l[0].isdigit()}
LAP={n:[100*(v[2*b+1]/v[2*b]-1) for b in range(5)] for n,v in W.items()}
X=[n for n in W if n<=256]
pair('3-laptop','Laptop: time per call','Independent keys of 2 to 256 bytes, Intel Core i5-12450HX.',[(h,X,[([st.mean(W[n][b+k] for b in bs) for n in X],col,lab) for k,col,lab in ((0,OLD,'C before the change'),(1,NEW,'C after the change'))],dict(top=10,steps=True,xlabel='Key length in bytes (steps are not to scale)')) for h,bs in (('gcc 13 and 15, average of four builds',(0,2,4,6)),('clang 18.1',(8,)))])
cloud('4-dependent-keys','When each hash waits for the previous one','Time per call, keys of 1 to 128 bytes, Intel Xeon cloud machine.',1,128,2,dict(x=SHORT,top=20))
# data/rust/u*.txt columns: C before, C after with clang 23 (then clang 18 before, after), Rust; the same five for dependent keys
r={}
for k in (0,16,32,48):
    for l in open(f'{D}/rust/u{k}.txt'):
        x=l.split(); r.setdefault(int(x[0]),[]).append([float(v) for v in x[1:]])
r={n:[st.mean(x[i] for x in v) for i in range(10)] for n,v in r.items()}
P=[]
for lo,hi,o in ((1,128,dict(x=SHORT,top=7)),(128,16384,dict(x=[128,512,2048,8192],log=True,y=[5,10,20,50,100,200,400],ylim=(4,600),xlabel='Key length (both scales are logarithmic)'))):
    X=[n for n in sorted(r) if lo<=n<=hi]; P.append(('1 to 128 bytes' if lo==1 else '128 bytes to 16 KB',X,[([r[n][i] for n in X],col,lab) for i,col,lab in ((0,OLD,'C before the change'),(1,NEW,'C after the change'),(4,RUST,'Rust'))],o))
pair('5-rust','C and Rust: time per call','Same hashes, same LLVM 23, independent keys, Intel Xeon cloud machine.',P)
g,c=R.values()
print('| Key length | cloud gcc 13.3 | cloud clang 18.1 | laptop gcc, 4 builds | laptop clang 18.1 |\n|---|---|---|---|---|')
for n in (2,4,8,16,25,32,64,112,160,256,1024,4096):
    l=sorted(LAP[n][:4]); print(f'| {n} | {pct(pc(g,n))} | {pct(pc(c,n))} | '+(pct(l[0]) if pct(l[0])==pct(l[3]) else f'{pct(l[0])} to {pct(l[3])}')+f' | {pct(LAP[n][4])} |')
