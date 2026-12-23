# Musik zu Stapfstadt. Alle Melodien eigens fuer das Spiel geschrieben.
from studio import *
O=orch()
class A: pass
I=A();I.__dict__.update(O)
CH={'':(0,4,7),'m':(0,3,7),'7':(0,4,7,10),'m7':(0,3,7,10),'M7':(0,4,7,11),'s4':(0,5,7),'9':(0,4,7,14),'6':(0,4,7,9),'d':(0,3,6)}
def ch(c):
    b=None
    if '/' in c:c,b=c.split('/')
    a=re.match(r'([A-G][#b]?)(.*)$',c);r=m(a[1]+'0')%12;bb=m(b+'0')%12 if b else r;return bb,[(r+i) for i in CH[a[2]]]
def near(pcs,c,n=3):
    o=[];x=c
    while len(o)<n:
        if x%12 in [p%12 for p in pcs]:o.append(x)
        x+=1
    return o
def low(pc,lo):
    x=lo
    while x%12!=pc:x+=1
    return x
for k,g in dict(glock=1.9,xylo=1.6,shk=2.2,tam=1.8,clv=1.6,tri=2,flute=1.25,clar=1.3,oboe=1.4,bsn=1.25,horn=1.25,hornf=1.15,wb=1.3,cong=1.3,pizz=1.1,harp=.9,gtr=.85).items():O[k].g*=g
def bars(t,n=4):
    b=0
    for c in t.replace('|',' ').split():
        k,_,d=c.partition(':');d=float(d) if d else n;yield b,k,d;b+=d
# Das Stapf-Thema (8 Takte, D-Dur, 4/4)
TH='A4:1 D5:1 E5:.5 F#5:1.5 | B5:1.5 A5:.5 G5:1 D5:1 | F#5:1 A5:1 F#5:.5 E5:.5 D5:1 | E5:2.5 C#5:.5 E5:1 | F#5:1 B5:1 A5:.5 F#5:1.5 | G5:1.5 F#5:.5 E5:1 D5:1 | E5:1 F#5:.5 G5:.5 E5:1 C#5:1 | D5:3 r:1'
THC='D G D/F# A Bm G A7 D'
TB='F#5:.5 G5:.5 A5:2 D6:1 | C#6:.5 B5:.5 A5:2 F#5:1 | G5:.5 A5:.5 B5:1.5 A5:.5 G5:1 | F#5:1 E5:3 | F#5:.5 G5:.5 A5:2 D6:1 | E6:1 D6:.5 B5:.5 A5:1 F#5:1 | G5:1 F#5:.5 E5:.5 G5:1 C#5:1 | D5:3 r:1'
TBC='Bm F#m G A Bm G A7 D'
def pad(s,t0,prog,v=.4,tr=0,ins=('vlc','vla','vln'),wet=.4,c0=(45,55,62),g=1):
    for b,c,d in bars(prog):
        bs,p=ch(c)
        for k,(n,lo) in enumerate(zip(ins,c0)):
            for q in (near(p,lo,1) if k==0 else near(p,lo,2)):s.at(O[n],(t0+b)*s.b,(low(bs,36) if k==0 else q)+tr,d*s.b*1.02,v,pan=(.4,.15,-.4)[k],wet=wet,at=.22,gain=.55*g)
def arp(s,t0,prog,ins,pat,step=.5,v=.45,tr=0,lo=50,pan=0,wet=.3,ring=1.6,g=1):
    for b,c,d in bars(prog):
        bs,p=ch(c);L=[low(bs,lo-12)]+near(p,lo,7)
        for i in range(int(d/step)):
            q=pat[i%len(pat)]
            if q is None:continue
            s.at(ins,(t0+b+i*step)*s.b,L[q]+tr,ring*s.b,v*(1.12 if i%int(max(1,1/step*2))==0 else .92),pan=pan,wet=wet,gain=g)
def perc(s,t0,n,pat,ins,v=.5,pan=0,step=.5,wet=.2,p=0,g=1):
    L=len(pat)
    for i in range(int(n/step)):
        c=pat[i%L]
        if c!='.':s.at(ins,(t0+i*step)*s.b,p,0,v*{'x':1,'o':.6,'X':1.25,'-':.35}[c],pan=pan,wet=wet,gain=g)
def bass(s,t0,prog,ins,v=.55,tr=0,fifth=True,step=2,lo=36,g=1,d=.9):
    for b,c,dd in bars(prog):
        bs,p=ch(c);r=low(bs,lo);f=[x for x in range(r-7,r+9) if (x-p[-1 if len(p)==3 else 2])%12==0]
        for i in range(int(dd/step)):s.at(ins,(t0+b+i*step)*s.b,(r if i%2==0 or not fifth else (f[0] if f[0]>=lo-4 else f[-1]))+tr,d*s.b,v,wet=.18,gain=g)
def titel():
    s=Song(88,8*0+ (4+32+4)*4*60/88);b=0
    arp(s,0,'D G/D D A/D',I.harp,[0,2,4,5,6,5,4,2],v=.5,lo=50,pan=-.25,wet=.45);pad(s,8,'D A/D',.28)
    s.mel(I.glock,8,'r:2 F#5:1 A5:1 | D6:2 A5:2',.4,wet=.6,pan=.3)
    # Thema: Horn, dann Holz, dann alle
    b=16;arp(s,b,THC,I.harp,[0,2,4,5,6,5,4,2],v=.42,pan=-.3,wet=.4);s.mel(I.horn,b,TH,.62,tr=-12,wet=.5,pan=-.15);pad(s,b,THC,.3);bass(s,b,THC,I.bpizz,.5,g=.9)
    b=48;s.mel(I.flute,b,TB,.6,wet=.45,pan=.12);s.mel(I.clar,b,TB,.4,tr=-12,wet=.4,pan=.25);arp(s,b,TBC,I.pizz,[1,3,2,3],1,v=.4,lo=57,pan=-.35);arp(s,b,TBC,I.harp,[0,1,2,3,4,3,2,1],v=.38,pan=-.2,wet=.4);pad(s,b,TBC,.3);bass(s,b,TBC,I.cpizz,.5);perc(s,b,32,'x.o.',I.shk,.35,.4)
    b=80;s.at(I.cym,(b-4)*s.b,0,0,.5,wet=.4);s.at(I.crash,b*s.b,0,0,.4,wet=.4)
    s.mel(I.vln,b,TH,.72,leg=1.05,wet=.45,pan=-.2);s.mel(I.vln,b,TH,.5,tr=-12,leg=1.05,wet=.4,pan=-.35);s.mel(I.flute,b,TH,.5,tr=12,wet=.5,pan=.3);s.mel(I.glock,b,TH,.28,tr=0,wet=.5,pan=.35);pad(s,b,THC,.42,ins=('vlc','horn','vla'),c0=(45,50,57));bass(s,b,THC,I.tuba,.5);bass(s,b,THC,I.bpizz,.6);arp(s,b,THC,I.harp,[0,2,4,5,6,5,4,2],v=.45,pan=-.3);perc(s,b,32,'X...o...',I.tim1,.42,p=0);perc(s,b,32,'x.o.x.oo',I.shk,.4,.4);perc(s,b,32,'....x...',I.tam,.4,.3)
    b=112;s.mel(I.oboe,b,TB,.55,wet=.45,pan=.1);s.mel(I.vlc,b,'D4:4 | C#4:4 | B3:4 | C#4:2 E4:2 | D4:4 | G4:2 E4:2 | E4:2 C#4:2 | D4:4',.5,wet=.4,pan=.35);arp(s,b,TBC,I.harp,[0,2,4,5,6,5,4,2],v=.42,pan=-.3,wet=.45);pad(s,b,TBC,.3);bass(s,b,TBC,I.bpizz,.5)
    b=144;arp(s,b,'G D/F# Em7 A',I.harp,[0,2,4,5,6,5,4,2],v=.4,pan=-.3,wet=.5);pad(s,b,'G D/F# Em7 A',.25);s.mel(I.horn,b,'D4:2 B3:2 | A3:4 | B3:2 D4:2 | C#4:3 r:1',.45,wet=.5)
    n=160*s.b;save(s.mix(.15,loop=n),'titel')
def strand():
    # Allein am Strand: Harfe und Klarinette, das Thema tastet sich vor
    s=Song(66,40*60/66*2.2);P1='D GM7 D A Bm GM7 A D';arp(s,0,P1,I.harp,[0,2,3,4,5,None,3,None],v=.42,lo=50,pan=-.25,wet=.55,ring=2.4);pad(s,8,'D A Bm GM7 A D',.2,wet=.6)
    s.mel(I.clar,8,'A4:1.5 D5:2.5 | r:1 E5:1 C#5:2 | F#5:2 D5:1 B4:1 | A4:3 r:1 | r:1 A4:1 B4:1 C#5:1 | D5:4',.55,wet=.5,pan=.1)
    b=32;P2='Bm GM7 D A/C# Bm GM7 Em7 A';arp(s,b,P2,I.gtr,[0,2,3,4,5,4,3,2],v=.5,lo=50,pan=-.2,wet=.4,ring=2);pad(s,b,P2,.24,wet=.55);s.mel(I.flute,b,'F#5:3 E5:.5 D5:.5 | B4:4 | A4:1 D5:1 F#5:2 | E5:4 | D5:2 F#5:1 B5:1 | A5:3 F#5:1 | G5:2 E5:1 D5:1 | C#5:3 r:1',.5,wet=.55,pan=.15);s.mel(I.glock,b+2,'r:2 r:4 F#5:2 D5:2 r:4 r:4 A5:4',.22,wet=.7,pan=.4)
    b=64;arp(s,b,THC,I.harp,[0,2,3,4,5,4,3,2],v=.42,pan=-.3,wet=.5);s.mel(I.vlc,b,TH,.55,tr=-12,leg=1.05,wet=.45,pan=.2);pad(s,b,THC,.24,wet=.5,ins=('vlc','vla','vla'));bass(s,b,THC,I.bpizz,.4,step=4)
    save(s.mix(.12,wet=1.1),'strand')
def tag():
    # Losstapfen
    s=Song(104,(4+16+16+16+16+8)*4*60/104);PA='G C G D Em C D G';MA='D5:.5 E5:.5 G5:1 r:.5 G5:.5 A5:.5 B5:.5 | C6:1 B5:.5 G5:1.5 E5:1 | D5:.5 E5:.5 G5:1 B5:1 G5:1 | A5:3 r:1 | B5:.5 A5:.5 G5:1 r:.5 E5:.5 G5:1 | C6:1 B5:.5 A5:1.5 G5:1 | A5:1 B5:.5 A5:.5 F#5:1 D5:1 | G5:3 r:1'
    PB='C D Bm Em C D G G7';MB='E5:1 G5:.5 C6:1.5 B5:1 | A5:1 F#5:.5 D5:1.5 A5:1 | B5:1 D6:.5 B5:1.5 F#5:1 | G5:3 r:1 | E5:1 G5:.5 C6:1.5 D6:1 | E6:1 D6:.5 A5:1.5 F#5:1 | G5:2 B5:1 D6:1 | B5:2 F5:2'
    G=[0,3,2,4,1,3,2,3];g=dict(v=.55,lo=52,pan=-.3,wet=.18,ring=1.2)
    arp(s,0,'G C G D',I.gtr,G,**g);perc(s,8,8,'x.o.x.oo',I.shk,.45,.4)
    b=16;arp(s,b,PA+' '+PA,I.gtr,G,**g);bass(s,b,PA+' '+PA,I.bpizz,.55);perc(s,b,64,'x.o.x.oo',I.shk,.4,.4);perc(s,b,64,'..x...x.',I.wb,.3,-.4);s.mel(I.clar,b,MA,.6,wet=.3,pan=.12);s.mel(I.flute,b+32,MA,.58,wet=.35,pan=.12);s.mel(I.glock,b+32,MA,.2,tr=0,wet=.45,pan=.4);arp(s,b+32,PA,I.pizz,[None,2,None,3],.5,v=.4,lo=60,pan=.35)
    b=80;arp(s,b,PB+' '+PB,I.gtr,G,**g);bass(s,b,PB+' '+PB,I.cpizz,.55);pad(s,b,PB+' '+PB,.32);perc(s,b,64,'x.o.x.oo',I.shk,.42,.4);perc(s,b,64,'X..x..x.',I.cong,.45,-.3);s.mel(I.vln,b,MB,.55,leg=1.03,wet=.4,pan=-.15);s.mel(I.vln,b+32,MB,.6,leg=1.03,wet=.4,pan=-.15);s.mel(I.flute,b+32,MB,.45,wet=.4,pan=.3);s.mel(I.horn,b+32,'G3:4 | F#3:4 | F#3:4 | G3:4 | G3:4 | A3:4 | B3:4 | B3:2 G3:2',.4,wet=.45,pan=.2)
    # Stapf-Thema in G, Fagott und Pizzicato
    b=144;TG=THC;arp(s,b,TG,I.uke,[1,3,2,4,3,2,4,3],v=.45,tr=5,lo=55,pan=-.3,wet=.2,ring=1);bass(s,b,TG,I.bsst,.5,tr=5,lo=36);s.mel(I.clst,b,TH,.5,tr=5,leg=.6,wet=.3,pan=.15);s.mel(I.pizz,b,TH,.45,tr=-7,leg=.6,wet=.3,pan=-.2);perc(s,b,32,'x...x.o.',I.shk,.4,.4);perc(s,b,32,'..x...xx',I.wb,.35,-.4)
    b=176;arp(s,b,TG,I.gtr,G,v=.55,tr=5,lo=50,pan=-.3,wet=.18,ring=1.2);bass(s,b,TG,I.bpizz,.55,tr=5,lo=33);pad(s,b,TG,.36,tr=5,c0=(45,52,57));s.mel(I.flute,b,TH,.6,tr=5,wet=.35,pan=.12);s.mel(I.vln,b,TH,.5,tr=-7,wet=.35,pan=-.2);s.mel(I.glock,b,TH,.22,tr=5,wet=.45,pan=.4);perc(s,b,32,'x.o.x.oo',I.shk,.42,.4);perc(s,b,32,'X..x..x.',I.cong,.45,-.3);perc(s,b,32,'....x...',I.tam,.35,.3)
    b=208;arp(s,b,'C D G G',I.gtr,G,**g);s.mel(I.clar,b,'E5:1 G5:1 C6:2 | A5:2 F#5:2 | G5:6',.5,wet=.4,pan=.12);pad(s,b,'C D G G',.25)
    save(s.mix(.135),'tag')
def weite():
    # Weite Welt: ruhig, viel Luft
    s=Song(72,(4+8+8+8+8+4)*4*60/72);P1='FM7 C/E Dm7 Am7 FM7 G Am C'
    H=[0,2,3,5,4,3,5,3];arp(s,0,'FM7 C/E FM7 G',I.harp,H,v=.42,lo=48,pan=-.25,wet=.5,ring=2.2);pad(s,8,'FM7 G',.25,wet=.55)
    b=16;arp(s,b,P1,I.harp,H,v=.42,lo=48,pan=-.25,wet=.5,ring=2.2);pad(s,b,P1,.3,wet=.5);s.mel(I.oboe,b,'C5:1.5 E5:.5 A5:2 | G5:3 E5:1 | F5:1.5 E5:.5 D5:1 A4:1 | C5:4 | C5:1.5 E5:.5 A5:2 | B5:2 A5:1 G5:1 | A5:1 E5:3 | G5:4',.55,wet=.5,pan=.12)
    b=48;P2='Dm7 Em F G Dm7 Em FM7 G';arp(s,b,P2,I.gtr,[0,2,3,4,5,4,3,2],v=.5,lo=50,pan=-.3,wet=.3,ring=1.8);pad(s,b,P2,.36,wet=.5);bass(s,b,P2,I.bpizz,.45,step=4);s.mel(I.vln,b,'F5:2 A5:1 C6:1 | B5:2 G5:2 | A5:1.5 G5:.5 F5:1 C5:1 | D5:4 | F5:2 A5:1 C6:1 | E6:2 B5:2 | C6:1.5 B5:.5 A5:1 E5:1 | D5:4',.55,leg=1.04,wet=.5,pan=-.15);s.mel(I.glock,b,'r:3 A5:1 | r:3 G5:1 | r:4 | r:2 B5:2 | r:3 A5:1 | r:3 G5:1 | r:4 | r:2 D5:2',.22,wet=.7,pan=.4)
    b=80;P3='C F C/E G Am F G C';arp(s,b,P3,I.harp,H,v=.42,lo=48,pan=-.25,wet=.5,ring=2);pad(s,b,P3,.34,wet=.5,ins=('vlc','horn','vla'),c0=(45,48,57));s.mel(I.flute,b,TH,.52,tr=-2,leg=1.02,wet=.5,pan=.15);bass(s,b,P3,I.bpizz,.4,step=4)
    b=112;arp(s,b,P1,I.harp,H,v=.42,lo=48,pan=-.25,wet=.5,ring=2.2);pad(s,b,P1,.32,wet=.5);s.mel(I.clar,b,'A4:1.5 C5:.5 E5:2 | E5:3 C5:1 | D5:1.5 C5:.5 A4:2 | G4:4 | A4:1.5 C5:.5 E5:2 | G5:2 F5:1 D5:1 | E5:1 C5:3 | E5:4',.5,wet=.5,pan=.12);s.mel(I.vlc,b,'F3:4 | E3:4 | D3:4 | E3:4 | F3:4 | G3:4 | A3:4 | C4:4',.4,wet=.45,pan=.3)
    b=144;arp(s,b,'FM7 C/E Dm7 C',I.harp,H,v=.38,lo=48,pan=-.25,wet=.6,ring=2.4);pad(s,b,'FM7 C/E Dm7 C',.24,wet=.6)
    save(s.mix(.12,wet=1.1),'weite')
def marsch():
    # Die Stadt laeuft: stapf, stapf, stapf
    s=Song(100,(2+8+8+8+8)*4*60/100);sw=.12;b=0
    def ump(b,P,tb=I.tuba,v=.6):
        for t,c,d in bars(P):
            bs,p=ch(c);r=low(bs,34);f=low((p[2])%12,30)
            for i in range(int(d)):
                T=(b+t+i)*s.b
                if i%2==0:s.at(tb,T,r if i%4==0 else f,.5*s.b,v,wet=.22);s.at(I.bpizz,T,r if i%4==0 else f,.5*s.b,.5,wet=.2)
                else:
                    for q in near(p,57,3):s.at(I.pizz,T,q,.3,.42,pan=-.3,wet=.25)
                    s.at(I.clst,T,near(p,60,2)[1],.2,.3,pan=.35,wet=.25)
    def foot(b,n):perc(s,b,n,'X...x...',I.bd,.42);perc(s,b,n,'..o...o.',I.wb,.4,-.35);perc(s,b,n,'....x...',I.anv,.16,.4,wet=.4);perc(s,b,n,'..x...x.',I.tam,.28,.3)
    ump(0,'D A7');foot(0,8)
    b=8;ump(b,THC);foot(b,32);s.mel(I.bsn,b,TH,.62,tr=-12,leg=.85,sw=sw,wet=.28,pan=.1)
    b=40;ump(b,TBC);foot(b,32);s.mel(I.clar,b,TB,.6,leg=.85,sw=sw,wet=.3,pan=.12);s.mel(I.xylo,b,TB,.22,tr=0,sw=sw,wet=.3,pan=.4);pad(s,b,TBC,.22)
    b=72;P='G D/F# Em A G D/F# E7 A7';ump(b,P);foot(b,32);s.mel(I.flute,b,'B5:1 D6:.5 B5:.5 G5:1 D5:1 | A5:1.5 F#5:.5 D5:2 | G5:.5 A5:.5 B5:1 G5:1 E5:1 | C#5:.5 E5:.5 A5:3 | B5:1 D6:.5 B5:.5 G5:1 D5:1 | A5:1.5 B5:.5 D6:2 | G#5:1 B5:1 E5:1 G#5:1 | A5:1 r:1 A5:.5 A5:.5 A5:1',.55,leg=.85,sw=sw,wet=.32,pan=.15);s.mel(I.horn,b,'D4:4 | D4:4 | B3:4 | C#4:4 | D4:4 | D4:4 | B3:4 | C#4:4',.38,wet=.4,pan=-.2)
    b=104;ump(b,THC,v=.68);foot(b,32);s.mel(I.vln,b,TH,.6,leg=.95,sw=sw,wet=.32,pan=-.18);s.mel(I.flute,b,TH,.5,tr=12,leg=.9,sw=sw,wet=.35,pan=.25);s.mel(I.bsn,b,TH,.45,tr=-12,leg=.85,sw=sw,wet=.25,pan=.1);s.mel(I.glock,b,TH,.22,sw=sw,wet=.4,pan=.4);pad(s,b,THC,.3);perc(s,b,32,'x.oox.oo',I.shk,.4,.4)
    save(s.mix(.14,loop=136*s.b),'marsch')
def nacht():
    s=Song(58,(2+8+8+8+3)*4*60/58);P1='Bm GM7 D A/C# Bm GM7 Em7 F#s4';H=[0,3,None,5,None,4,None,None]
    arp(s,0,'Bm GM7',I.harp,H,v=.36,lo=47,pan=-.2,wet=.7,ring=3);b=8
    arp(s,b,P1,I.harp,H,v=.36,lo=47,pan=-.2,wet=.65,ring=3);pad(s,b,P1,.22,wet=.65);s.mel(I.vlc,b,'F#4:3 E4:1 | D4:4 | r:1 F#4:1 A4:1.5 F#4:.5 | E4:4 | F#4:3 B4:1 | A4:2 F#4:2 | G4:2 E4:1 D4:1 | C#4:4',.5,leg=1.04,wet=.55,pan=.2);s.mel(I.glock,b+2,'r:1 B5:1 r:6 | F#5:1 A5:1 r:6 | B5:1 r:7 | E5:1 r:3',.2,wet=.9,pan=.45)
    b=40;P2='G D/F# Em Bm G D/F# Em7 A';arp(s,b,P2,I.gtr,[0,2,3,4,None,3,2,None],v=.42,lo=50,pan=-.25,wet=.45,ring=2.4);pad(s,b,P2,.26,wet=.6);s.mel(I.clar,b,'B4:2 D5:2 | A4:3 r:1 | G4:1 B4:1 E5:2 | D5:4 | B4:2 D5:1 G5:1 | F#5:3 D5:1 | E5:2 D5:1 B4:1 | C#5:4',.46,wet=.6,pan=.1)
    b=72;arp(s,b,THC,I.harp,[0,3,4,5,None,4,3,None],v=.36,lo=50,pan=-.2,wet=.65,ring=3);pad(s,b,THC,.22,wet=.65);s.mel(I.flute,b,TH,.42,leg=1.02,wet=.65,pan=.12);s.mel(I.glock,b+32,'D6:2 A5:2 | F#5:4',.22,wet=.9,pan=.4)
    b=104;arp(s,b,'GM7 A D',I.harp,H,v=.34,lo=47,pan=-.2,wet=.75,ring=3);pad(s,b,'GM7 A D',.2,wet=.7)
    save(s.mix(.095,wet=1.2),'nacht')
def kampf():
    s=Song(140,(4+8+8+8+8)*4*60/140)
    R1='D3 D3 A3 D3 F3 D3 A3 C4'.split()
    def ost(b,P,v=.6,full=1):
        for t,c,d in bars(P):
            bs,p=ch(c);r=low(bs,43);f=low(p[2]%12,r);th=low(p[1]%12,r)
            for i in range(int(d*2)):
                q=[r,r,f,r,th+12 if th<r+3 else th,r,f,r+12][i%8];s.at(I.cspic,(b+t+i*.5)*s.b,q,.2,v*(1.2 if i%4==0 else .85),pan=.25,wet=.2);
                if full:s.at(I.vspic,(b+t+i*.5)*s.b,q+12,.2,v*.8*(1.15 if i%4==0 else .85),pan=-.25,wet=.22)
            for i in range(int(d/2)):s.at(I.bpizz,(b+t+i*2)*s.b,low(bs,28),.4,.7,wet=.15);s.at(I.trb,(b+t+i*2+(0 if i%2==0 else .5))*s.b,low(bs,36),.3,.5,pan=.15,wet=.3)
    def dr(b,n,k=1):
        perc(s,b,n,'X..x..x.',I.tum,.65,-.25);perc(s,b,n,'..x..x.x',I.qui,.5,.3);perc(s,b,n,'X.......',I.bdf,.6)
        if k>1:perc(s,b,n,'....X...',I.sn,.5,.1);perc(s,b,n,'xoxoxoxo',I.shk,.45,.4);perc(s,b,n,'X.....x.',I.tim3,.55)
    PA='Dm Bb C Dm Dm Bb Gm A';ost(0,'Dm Dm Dm A',.6,0);dr(0,16)
    HA='A3:1 D4:1 E4:.5 F4:1.5> | D4:2 Bb3:2 | C4:1 E4:1 G4:1.5 E4:.5 | F4:3 r:1 | A3:1 D4:1 E4:.5 F4:1.5> | D4:1.5 F4:.5 Bb4:2 | G4:1 F4:.5 D4:1.5 Bb3:1 | A3:3 r:1'
    b=16;ost(b,PA);dr(b,32,2);s.mel(I.hornf,b,HA,.7,wet=.4,pan=-.1);s.mel(I.hornf,b,HA,.45,tr=-12,wet=.35,pan=-.2)
    b=48;PB='F C Gm Dm Bb F Gm A';ost(b,PB,.55);dr(b,32,2);s.mel(I.vln,b,'A5:1.5 F5:.5 C5:2 | G5:1.5 E5:.5 C5:2 | Bb5:1 A5:.5 G5:1.5 D5:1 | F5:1 E5:1 D5:2 | D5:1 F5:.5 Bb5:1.5 A5:1 | C6:1.5 A5:.5 F5:2 | G5:1 A5:1 Bb5:1 G5:1 | A5:2 C#6:2',.7,leg=1,wet=.35,pan=-.15);s.mel(I.flst,b,'r:2 A5:.5 C6:.5 F5:1 | r:2 G5:.5 C6:.5 E5:1 | r:4 | r:2 A5:.5 F5:.5 D5:1 | r:4 | r:2 A5:.5 C6:.5 F5:1',.45,wet=.35,pan=.35);pad(s,b,PB,.35)
    b=80;P3='Dm Dm Gm A Dm Bb Em7 A';ost(b,P3,.5,0);perc(s,b,32,'X..x..x.',I.tum,.6,-.25);perc(s,b,32,'X...x...',I.tim3,.5);s.mel(I.vtrem,b,'A4:4 | D5:4 | D5:2 Bb4:2 | C#5:4 | D5:4 | F5:4 | G5:4 | E5:2 A5:2',.5,wet=.4,pan=-.2);s.mel(I.bsst,b,'D3:.5 r:.5 D3:.5 r:.5 F3:.5 E3:.5 D3:1 | '*2+'G3:.5 r:.5 G3:.5 r:.5 Bb3:.5 A3:.5 G3:1 | A3:.5 r:.5 A3:.5 r:.5 C#4:.5 B3:.5 A3:1 |'+'D3:.5 r:.5 D3:.5 r:.5 F3:.5 E3:.5 D3:1 | Bb3:.5 r:.5 Bb3:.5 r:.5 D4:.5 C4:.5 Bb3:1',.6,wet=.25,pan=.2);s.at(I.cym,(b+28)*s.b,0,0,.7,wet=.3)
    b=112;ost(b,PA);dr(b,32,2);s.at(I.crash,b*s.b,0,0,.55,wet=.3);s.mel(I.hornf,b,HA,.72,wet=.4,pan=-.1);s.mel(I.vln,b,HA,.7,tr=12,wet=.35,pan=-.25);s.mel(I.vln,b,HA,.5,tr=24,wet=.35,pan=-.1);perc(s,b,32,'....x...',I.anv,.3,.35,wet=.3)
    save(s.mix(.16,wet=.8,loop=144*s.b),'kampf')
def vorspann():
    # Musik zum Vorspann, auf die Szenen geschrieben. Das Ticken ist der Taktgeber. Als er gestohlen wird, hoert es auf.
    s=Song(88,97);B=s.b
    arp(s,0,'D',I.harp,[0,2,4,5,6,5,4,2],v=.5,lo=50,pan=-.25,wet=.5);arp(s,4,THC,I.harp,[0,2,4,5,6,5,4,2],v=.45,pan=-.25,wet=.45);s.mel(I.horn,4,TH,.6,tr=-12,wet=.5,pan=-.1);s.mel(I.flute,20,'F#5:1 B5:1 A5:.5 F#5:1.5 | G5:1.5 F#5:.5 E5:1 D5:1 | E5:1 F#5:.5 G5:.5 E5:1 C#5:1',.5,wet=.5,pan=.2);pad(s,0,'D '+THC,.34);bass(s,4,THC,I.bpizz,.5);s.mel(I.glock,20,'F#5:1 B5:1 A5:.5 F#5:1.5',.3,wet=.6,pan=.4)
    for i in range(37):s.at(I.clv,i*B,0 if i%2 else 3,0,.42,pan=.3,wet=.35,hum=.001)
    # Piraten
    s.b=.5;b=54.4;t=b*s.b
    for k,c in enumerate('Dm Dm Bb A Dm Bb Gm A'.split()):
        bs,p=ch(c);r=low(bs,43);f=low(p[2]%12,r)
        for i in range(8):
            s.at(I.cspic,t+k*2+i*.25,[r,r,f,r,r+12,r,f,r][i],.2,.5+.03*k,pan=.25,wet=.25)
            if k>1:s.at(I.vspic,t+k*2+i*.25,[r,r,f,r,r+12,r,f,r][i]+12,.2,.4+.03*k,pan=-.25,wet=.25)
        for q in(0,.75,1.5):s.at(I.tum,t+k*2+q,0,0,.6,pan=-.2,wet=.3)
        s.at(I.bdf,t+k*2,0,0,.6,wet=.3);s.at(I.trb,t+k*2,low(bs,36),.4,.6,wet=.35);s.at(I.bpizz,t+k*2,low(bs,28),.5,.7)
    s.mel(I.hornf,b+8,'D4:2 F4:1 E4:1 | C#4:2 A3:2 | D4:1 F4:1 A4:2 | Bb4:2 F4:2 | G4:1 Bb4:1 G4:2 | A4:4',.7,wet=.45,pan=-.1);s.mel(I.vtrem,b+16,'A4:4 | Bb4:4 | D5:4 | E5:4',.55,wet=.4,pan=-.25)
    for i in range(32):s.at(I.clv,27.2+i*.5,0 if i%2 else 3,0,.4,pan=.3,wet=.35,hum=.001)
    s.at(I.crf,43.4,0,0,.8,wet=.5);s.at(I.tim3,43.4,0,0,.9,wet=.5);s.at(I.bdf,43.4,0,0,.9,wet=.5)
    # Stille. Der Takt stolpert und hoert auf.
    for q,v in((44.6,.42),(45.5,.36),(46.8,.28),(48.6,.18)):s.at(I.clv,q,0,0,v,pan=.3,wet=.7)
    s.at(I.ctrem,47.5,'D2',3.4,.3,wet=.6);s.at(I.gong,50,-5,0,.35,wet=.6)
    # Der Waechter
    s.at(I.ctrem,50.6,'D2',10.4,.6,wet=.4);s.at(I.ctrem,50.6,'Eb3',5,.45,wet=.4);s.at(I.vtrem,53,'A4',4,.45,wet=.4,pan=-.2);s.at(I.vtrem,55.5,'Bb4',5.6,.55,wet=.4,pan=-.2);s.at(I.vtrem,57.5,'E5',3.6,.6,wet=.4,pan=-.3)
    for q in(53,56,58.3,60.9):
        s.at(I.tim3,q,0,0,.9,wet=.45);s.at(I.bdf,q,0,0,.95,wet=.45)
        for n in('D2','A2','D3','Ab3'):s.at(I.hornf if m(n)>=36 else I.trb,q,n,1.1,.7,wet=.45)
        for n in('D2','D3'):s.at(I.trb,q,n,.6,.8,wet=.4)
    s.at(I.cym,58,0,0,.7,wet=.4);s.at(I.crf,60.9,0,0,.9,wet=.6)
    # Das Herz
    s.b=60/66;b=63/s.b;s.mel(I.vlc,b,'A3:1 D4:1 E4:.5 F#4:1.5 | B4:1.5 A4:.5 G4:1 D4:1 | F#4:1 A4:1 F#4:.5 E4:.5 D4:1 | E4:3',.62,leg=1.06,wet=.5,pan=.1);arp(s,b,'D G Bm A',I.harp,[0,2,3,4,5,4,3,2],v=.4,pan=-.25,wet=.55,ring=2);pad(s,b+4,'G Bm A',.26,wet=.55)
    # Treiben
    b=77.6/s.b;arp(s,b,'Bm GM7 Em7',I.harp,[0,2,3,4,5,4,3,2],v=.38,pan=-.25,wet=.7,ring=3);pad(s,b,'Bm GM7 Em7',.24,wet=.7);s.mel(I.flute,b,'F#5:2 D5:2 | B4:2 A4:2 | G4:2 B4:1.5',.45,wet=.7,pan=.15)
    # Aufwachen
    b=88.4/s.b;s.mel(I.glock,b,'A5:1 D6:1 E6:.5 F#6:1.5 | A6:4',.42,wet=.8,pan=.25);s.mel(I.clar,b+4,'A4:1 F#5:3',.45,wet=.6,pan=.1);arp(s,b,'D D',I.harp,[0,2,4,5,6,5,4,2],v=.45,pan=-.25,wet=.6,ring=3);pad(s,b,'D D:5',.34,wet=.6);s.at(I.bell,92.3,0,0,.4,wet=.5)
    save(s.mix(.13),'vorspann')
if __name__=='__main__':
    F=dict(titel=titel,strand=strand,tag=tag,weite=weite,marsch=marsch,nacht=nacht,kampf=kampf,vorspann=vorspann)
    for n in (sys.argv[1:] or F):F[n]()
