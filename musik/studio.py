# Kleines Tonstudio: spielt eigene Noten mit echten Instrumentenaufnahmen (VSCO 2 CE, gemeinfrei/CC0)
import numpy as np,glob,re,os,subprocess,sys,pickle
from scipy.io import wavfile
from scipy.signal import fftconvolve,butter,sosfilt,resample_poly
SR=44100;V=os.environ.get('VSCO','/home/claude/musik/vsco');rng=np.random.default_rng(7)
NAMES={}
NN={'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11}
def m(n):
    if not isinstance(n,str): return n
    a=re.match(r'([A-G])([#b]?)(-?\d)$',n);return NN[a[1]]+{'#':1,'b':-1,'':0}[a[2]]+12*(int(a[3])+1)
def rd(f):
    r,a=wavfile.read(f);a=a.astype(np.float32)/(32768 if a.dtype==np.int16 else 2147483648 if a.dtype==np.int32 else 1)
    if a.ndim==1:a=np.stack([a,a],1)
    a=a[:,:2]
    if r!=SR:
        from math import gcd
        g=gcd(r,SR);a=resample_poly(a,SR//g,r//g,axis=0).astype(np.float32)
    return a
def pitch(a,guess):
    # Grundton in der Naehe des Namens suchen, Oktave aus drei Kandidaten
    x=a.mean(1);s=int(.12*SR);x=x[s:s+int(.7*SR)]
    if len(x)<4096:x=a.mean(1)[:8192]
    n=1<<17;S=np.abs(np.fft.rfft(x*np.hanning(len(x)),n));f=np.fft.rfftfreq(n,1/SR);best=(-1,guess)
    for o in(0,12):
        for c in np.arange(-.7,.71,.05):
            h=440*2**((guess+o+c-69)/12);p=0
            for k in range(1,7):
                i=int(round(h*k*n/SR))
                if i<len(S)-3:p+=np.log1p(S[i-1:i+2].max()*40)/k**.35
            for k in(.5,1.5,2.5):
                i=int(round(h*k*n/SR))
                if 3<i<len(S)-3:p-=.55*np.log1p(S[i-1:i+2].max()*40)
            if p>best[0]:best=(p,guess+o+c)
    return best[1]
class Inst:
    def __init__(s,pat,rx=r'_([A-G]#?-?\d)_',off=12,at=0,rel=.12,gain=1,maxs=9,pre=.004,keep=None,fine=True):
        s.z={};s.rel=rel;s.g=gain;s.at=at
        for f in sorted(glob.glob(glob.escape(V)+'/'+pat)):
            if keep and not re.search(keep,f):continue
            q=re.search(rx,os.path.basename(f))
            if not q:continue
            a=rd(f)[:int(maxs*SR)];e=np.abs(a).max(1);pk=e.max()
            if pk<1e-4:continue
            i=max(0,int(np.argmax(e>pk*.06))-int(pre*SR));a=a[i:].copy();k=m(q[1])+off;t=k
            if fine:
                d=pitch(a,k)-k
                if abs(d)<.65:t=k+d
            rm=np.sqrt((a[:int(.6*SR)]**2).mean());a*=.12/max(rm,1e-5);a[:32]*=np.linspace(0,1,32)[:,None]
            s.z.setdefault(k,[]).append((t,a))
        s.k=sorted(s.z);s.rr=0
        if not s.k:raise SystemExit('leer: '+pat)
    def note(s,p,d,v=.7,at=None,rel=None):
        k=min(s.k,key=lambda q:abs(q-p)+(.1 if q<p else 0));L=s.z[k];s.rr+=1;t,a=L[s.rr%len(L)];r=2**((p-t)/12)
        rl=rel or s.rel;n=min(int((d+rl)*SR),int(len(a)/r)-2);x=np.arange(n)*r;i=x.astype(int);f=(x-i)[:,None].astype(np.float32);o=a[i]*(1-f)+a[i+1]*f
        env=np.ones(n,np.float32);A=int((at if at is not None else s.at)*SR)
        if A>8:env[:min(A,n)]=np.linspace(0,1,A)[:n]**1.3
        q=int(d*SR)
        if q<n:env[q:]=np.linspace(1,0,n-q)**1.6
        else:env[-min(n,900):]*=np.linspace(1,0,min(n,900))
        return o*env[:,None]*(s.g*v**1.35)
class Hit:
    def __init__(s,pat,gain=1,maxs=5):
        s.a=[]
        for f in sorted(glob.glob(glob.escape(V)+'/'+pat)):
            a=rd(f)[:int(maxs*SR)];e=np.abs(a).max(1);i=max(0,int(np.argmax(e>e.max()*.08))-60);a=a[i:];a=a/max(e.max(),1e-4);s.a.append(a*np.linspace(1,0,len(a))[:,None]**.4)
        if not s.a:raise SystemExit('leer: '+pat)
        s.g=gain;s.rr=0
    def note(s,p=0,d=0,v=.7,**k):
        s.rr+=1;a=s.a[s.rr%len(s.a)]
        if p:
            r=2**(p/12);n=int(len(a)/r)-2;x=np.arange(n)*r;i=x.astype(int);f=(x-i)[:,None];a=a[i]*(1-f)+a[i+1]*f
        return a*(s.g*.55*v**1.4)
class Zupf:
    # Nylonsaiten, selbst berechnet (Karplus-Strong mit Korpus)
    def __init__(s,gain=1,dec=.9965,br=.5):s.c={};s.g=gain;s.dec=dec;s.br=br
    def raw(s,p):
        if p in s.c:return s.c[p]
        f=440*2**((p-69)/12);N=SR/f;n=int(N-.5);fr=N-.5-n;L=int(2.6*SR);b=rng.uniform(-1,1,n);b=np.convolve(np.r_[b,b,b],np.ones(5)/5,'same')[n:2*n];pp=int(n*.17);b=b-np.roll(b,pp);buf=np.zeros(L+n+2);buf[:n]=b;d=s.dec**(110/f*.5+.5)
        from scipy.signal import lfilter
        # y[t]=x[t]+d*(.5*y[t-n]+.5*y[t-n-1]) mit Feinstimmung
        a=np.zeros(n+3);a[0]=1;q=.5;c=[(1-fr)*q,(1-fr)*q+fr*q,fr*q]
        # Verzoegerung n+.5+fr
        a[n]-=d*c[0];a[n+1]-=d*c[1];a[n+2]-=d*c[2];x=np.zeros(L);x[:n]=b;y=lfilter([1],a,x)
        so=butter(2,[95,240],'bandpass',fs=SR,output='sos');so2=butter(2,[350,900],'bandpass',fs=SR,output='sos');y=y+.8*sosfilt(so,y)+.35*sosfilt(so2,y);y=sosfilt(butter(1,5200,'low',fs=SR,output='sos'),y);y*=.12/np.sqrt((y[:SR//2]**2).mean());y=np.stack([y,np.r_[np.zeros(9),y[:-9]]],1).astype(np.float32);s.c[p]=y;return y
    def note(s,p,d,v=.7,**k):
        a=s.raw(p);n=min(len(a),int((d+.25)*SR));e=np.ones(n);q=int(d*SR)
        if q<n:e[q:]=np.linspace(1,0,n-q)**2
        return a[:n]*e[:,None]*(s.g*v**1.3)
_h=None
def hall(sec=2.4,seed=3):
    r=np.random.default_rng(seed);n=int(sec*SR);t=np.arange(n)/SR;o=[]
    for c in(0,1):
        x=r.normal(size=n)*np.exp(-t*6.2/sec*1.1);lo=sosfilt(butter(1,2600,'low',fs=SR,output='sos'),x);x=np.where(t<.05,x,lo*1.3);x=sosfilt(butter(1,180,'high',fs=SR,output='sos'),x);x[:int(.014*SR)]*=.0
        for d,g in((.017,.5),(.027,.42),(.036,.36),(.049,.3)):x[int((d+c*.0031)*SR)]+=g*9
        o.append(x)
    h=np.stack(o,1);return h/np.sqrt((h**2).sum(0))
class Song:
    def __init__(s,bpm,sec):s.b=60/bpm;s.n=int((sec+6)*SR);s.dry=np.zeros((s.n,2),np.float32);s.wet=np.zeros((s.n,2),np.float32);s.sec=sec
    def at(s,ins,t,p,d,v=.7,pan=0,wet=.3,hum=.008,gain=1,**k):
        # t und d in Sekunden
        a=ins.note(m(p),d,min(1,max(.05,v*(1+rng.normal()*.05))),**k)*gain;i=int(max(0,t+rng.normal()*hum)*SR);e=min(s.n,i+len(a));a=a[:e-i]
        if i>=s.n or len(a)<1:return
        s.end=max(getattr(s,'end',0),(t+d));s.en=getattr(s,'en',{});nm=next((k for k,x in NAMES.items() if x is ins),'?');s.en[nm]=s.en.get(nm,0)+float((a**2).sum())
        L,R_=np.cos((pan+1)*np.pi/4)*1.41,np.sin((pan+1)*np.pi/4)*1.41;c=a.mean(1,keepdims=True)*.35+a*.65;c=c*np.array([L,R_],np.float32);s.dry[i:e]+=c;s.wet[i:e]+=c*wet
    def mel(s,ins,b0,txt,v=.7,leg=1.0,tr=0,sw=0,**k):
        # "D5:1 E5:.5 r:1" Laengen in Schlaegen, > am Ende betont
        t=b0
        for w in txt.replace('|',' ').split():
            n,d=w.split(':');ac=d.endswith('>');d=float(d.rstrip('>'))
            if n!='r':
                q=t+(sw if abs(t%1-.5)<.01 else 0)
                for x in n.split('+'):s.at(ins,q*s.b,m(x)+tr,d*s.b*leg,v*(1.18 if ac else 1),**k)
            t+=d
        return t
    def mix(s,loud=.17,wet=1,loop=None,hp=28):
        E=sum(s.en.values());print('   Anteile dB:',{k:round(10*np.log10(v/E)) for k,v in sorted(s.en.items(),key=lambda a:-a[1])});h=hall();w=np.stack([fftconvolve(s.wet[:,c],h[:,c])[:s.n] for c in(0,1)],1);o=s.dry+w*wet
        o=sosfilt(butter(2,hp,'high',fs=SR,output='sos'),o,axis=0)
        # sanfter Kompressor
        e=np.sqrt(np.convolve((o**2).mean(1),np.ones(4410)/4410,'same')+1e-9);th=np.percentile(e,80);g=np.where(e>th,(e/th)**-.35,1);o=o*g[:,None]
        act=e>e.max()*.05;o*=loud/np.sqrt((o[act]**2).mean());o=np.tanh(o*1.05)/1.02
        if loop:
            n=int(loop*SR);t=o[n:].copy();o=o[:n].copy();q=min(len(t),n);o[:q]+=t[:q];return o
        n=min(s.n,int((s.end+3.5)*SR));o=o[:n];o[-int(1.5*SR):]*=np.linspace(1,0,int(1.5*SR))[:,None];return o
def save(o,name,q=4):
    pk=np.abs(o).max()
    if pk>.97:o=o*.97/pk
    p=f'aus/{name}.wav';os.makedirs('aus',exist_ok=True);wavfile.write(p,SR,(o*32767).astype(np.int16));subprocess.run(['ffmpeg','-y','-loglevel','error','-i',p,'-c:a','libmp3lame','-q:a',str(q),f'aus/{name}.mp3'],check=True)
    print(name,round(len(o)/SR,1),'s','rms',round(float(np.sqrt((o**2).mean())),3),'peak',round(float(pk),2),os.path.getsize(f'aus/{name}.mp3')//1024,'KB',flush=True)
# Orchester
def orch():
    f='/tmp/orch.pkl'
    if os.path.exists(f):O=pickle.load(open(f,'rb'));NAMES.update(O);return O
    O=dict(
     harp=Inst('Strings/Harp/*.wav',rx=r'_([A-G]\d)_',rel=1.2,gain=1.0),
     pizz=Inst('Strings/Violin Section/Pizz/*_v1_*.wav',rel=.3,gain=.8,maxs=2),
     cpizz=Inst('Strings/Cello Section/pizzT/*_v1_*.wav',rel=.4,gain=.95,maxs=3),
     bpizz=Inst('Strings/Solo Contrabass/Pizz/*_v1_*.wav',rel=.3,gain=1.0,maxs=3),
     vln=Inst('Strings/Violin Section/susVib/*_v1*.wav',at=.07,rel=.35,gain=.75),
     vla=Inst('Strings/Viola Section/susvib/*_v1_*.wav',at=.09,rel=.4,gain=.75),
     vlc=Inst('Strings/Cello Section/susvib/*_v1_*.wav',at=.06,rel=.4,gain=.85),
     vtrem=Inst('Strings/Violin Section/Trem/*_v1*.wav',at=.1,rel=.3,gain=.7),
     ctrem=Inst('Strings/Cello Section/trem/*_v1_*.wav',at=.1,rel=.3,gain=.85),
     vspic=Inst('Strings/Violin Section/Spic/*_v2_*.wav',rel=.12,gain=.7,maxs=1.5),
     cspic=Inst('Strings/Cello Section/spic/*_v2_*.wav',rel=.14,gain=.9,maxs=1.5),
     flute=Inst('Woodwinds/Flute/susvib/*.wav',at=.03,rel=.14,gain=.85),
     flst=Inst('Woodwinds/Flute/stac/*_v2_*.wav',rel=.12,gain=.75,maxs=1.5),
     clar=Inst('Woodwinds/Clarinet/susLong/*_v2_*.wav',at=.03,rel=.13,gain=.8),
     clst=Inst('Woodwinds/Clarinet/stac/*_v2_*.wav',rel=.1,gain=.8,maxs=1.5),
     oboe=Inst('Woodwinds/Oboe/Vib/*_v1_*.wav',at=.03,rel=.14,gain=.6),
     bsn=Inst('Woodwinds/Bassoon/vib/*_v1_*.wav',at=.03,rel=.14,gain=.8),
     bsst=Inst('Woodwinds/Bassoon/stac/*_v1_*.wav',rel=.1,gain=.85,maxs=1.5),
     horn=Inst('Brass/F Horn/sus/*_v2_*.wav',at=.05,rel=.3,gain=.85),
     hornf=Inst('Brass/F Horn/sus/*_v3_*.wav',at=.02,rel=.25,gain=.9),
     tuba=Inst('Brass/Tuba/stac/*_v1_*.wav',rel=.12,gain=1,maxs=2),
     trb=Inst('Brass/Tenor Trombone/stac/*_v3_*.wav',rel=.12,gain=.9,maxs=1.5),
     glock=Inst('Percussion/Glock/*.wav',rx=r'_([A-G]\d)\.',rel=1.0,gain=.55,maxs=4),
     mar=Inst('Percussion/Marimba/*.wav',rx=r'_([A-G]\d)_',rel=.5,gain=.8,maxs=2),
     xylo=Inst('Percussion/Xylo/*.wav',rx=r'_([A-G]\d)_',rel=.3,gain=.5,maxs=1.5),
     gtr=Zupf(.85),uke=Zupf(.7,.9935))
    H=dict(shk=Hit("VSCO 1 Percussion/varWood/Camo's Shaker/*.wav",.25,1),clv=Hit('Percussion/Claves1_Hit_v1_*.wav',.3,1),wb=Hit('Percussion/LogDrumHi_MedM_v1_*.wav',.5,1.5),tim1=Hit('Percussion/Timpani/Timpani1_Hit_v1_*.wav',.9),tim=Hit('Percussion/Timpani/Timpani1_Hit_v3_*.wav',1),tim3=Hit('Percussion/Timpani/Timpani3_Hit_v3_*.wav',1),bd=Hit('Percussion/BDrumNewhit_v3_*.wav',.9),bdf=Hit('Percussion/BDrumNewhit_v6_*.wav',1.1),cong=Hit('Percussion/Conga-HitN_v1_*.wav',.4,1),tum=Hit('Percussion/Tumba-HitN_v2_*.wav',.6,1.5),qui=Hit('Percussion/Quinto-HitN_v2_*.wav',.5,1),tri=Hit('Percussion/Triangle3-Hit_v1_*.wav',.25,3),tam=Hit('Percussion/Tamb1-Hit_v1_*.wav',.3,1),slb=Hit('Percussion/Sleighbells_Hit_v1_*.wav',.25,1.5),cym=Hit('Percussion/susCymb1-cresc-Median_v1.wav',.6,8),crash=Hit('Percussion/cymbal-crash1_mf_*.wav',.7,5),crf=Hit('Percussion/cymbal-crash1_ff_*.wav',.9,6),bell=Hit('Percussion/BellTree_Stroke1_v1*.wav',.25,5),anv=Hit('Percussion/Anvil_Hit1_v1*.wav',.3,2),sn=Hit('Percussion/Snare2-HitNS_v3_*.wav',.5,1),gong=Hit('Percussion/gongHit_mf.wav',.8,8))
    O.update(H);pickle.dump(O,open(f,'wb'));NAMES.update(O);return O
if __name__=='__main__':
    O=orch()
    for k,i in O.items():
        if isinstance(i,Inst):print(k,len(i.k),i.k[0],i.k[-1],'Stimmung',[round(min(z,key=lambda q:0)[0]-kk,2) for kk,z in i.z.items()][:14])
