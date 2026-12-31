"""But we vibe: cut list -> SDR segments -> captions (ASS) -> gated synth beat -> out.mp4.  build.py segs|music|final|all"""
import subprocess as sp, sys, numpy as np, wave
from concurrent.futures import ThreadPoolExecutor as TP
R="raw/"
# id, video clip, video in, length, audio clip (None = same as video), audio in, gain mode ('v' voice, number = ambience), words [(text, source time)]
S=[
("a","d0_IMG_5031",14.72,1.75,None,14.72,"v",[("OH",14.86),("MY",15.42),("GOODNESS",15.90)]),
("b","d0_IMG_5013",9.55,3.0,None,9.55,"v",[("A",9.55),("LITTLE",9.70),("BIT",10.48),("TOUGHER",10.66),("WITHOUT",11.04),("THE",11.64),("LOUNGES",11.92)]),
("c","d0_IMG_5013",12.95,1.25,None,12.95,"v",[("BUT",12.95),("YOU",13.30),("KNOW",13.46),("WE",13.58),("VIBE",13.70)]),
("d","d0_IMG_5008",13.1,1.0,None,0,0,[]),
("e","d0_IMG_5031",.25,.5,None,.25,"v",[("GUYS",.30)]),
("f","d0_IMG_5031",1.5,1.35,None,1.5,"v",[("I",1.54),("GOT",1.78),("TOO",1.94),("EXCITED",2.16),("ABOUT",2.64)]),
("g","d0_IMG_5036",2.0,.75,"d0_IMG_5031",3.72,"v",[("CUSTOMS",3.84)]),
("h","d0_IMG_5031",5.15,1.7,None,5.15,"v",[("AND",5.22),("I",5.50),("FORGOT",5.62),("TO",5.84),("GRAB",6.00),("MY",6.22),("BAG",6.36)]),
("i","d0_IMG_5032",.75,1.65,None,.75,"v",[("I",.78),("AM",.90),("GENUINELY",1.02),("NOT",1.52),("JOKING",1.82)]),
("j","d0_IMG_5036",.75,1.5,None,.75,"v",[("TRY",.90),("NUMBER",1.58),("TWO",1.88)]),
("k","d0_IMG_5036",2.55,1.35,None,2.55,"v",[("MUCH",2.60),("BETTER",3.22)]),
("l","d0_IMG_5042",1.6,1.65,"d1_IMG_5082",3.45,"v",[("I",3.46),("TOOK",3.82),("THE",4.00),("TRAIN",4.18),("THE",4.46),("WRONG",4.90),("WAY",5.10)]),
("m","d1_IMG_5072",.3,1.35,"d1_IMG_5082",5.35,"v",[("THE",5.38),("BUS",5.56),("THE",5.80),("WRONG",6.04),("WAY",6.26)]),
("n","d1_IMG_5082",7.15,1.1,None,7.15,"v",[("AND",7.18),("ENDED",7.40),("UP",7.62),("HERE",7.86)]),
("o","d1_IMG_5082",9.4,1.85,None,9.4,"v",[("BUT",9.42),("WE",9.60),("VIBING",10.06),("WE",10.60),("THRIVING",10.76)]),
("p","d1_IMG_5089",.55,1.75,None,.55,"v",[("IT'S",.59),("QUITE",.95),("RAINY",1.12),("OUT",1.56),("HERE",1.82)]),
("q","d1_IMG_5089",2.35,1.3,None,2.35,"v",[("BUT",2.41),("WE",2.80),("VIBING",3.10)]),
("r","d1_IMG_5093",.0,.8,None,0,.25,[]),
("x","d2_IMG_5120",11.6,1.2,None,11.6,.3,[]),
("y","d2_IMG_5118",3.4,1.2,"d1_IMG_5078",7.95,"v",[("AND",7.98),("WE",8.12),("VIBING",8.33)]),
("z","d2_IMG_5148",3.84,.73,None,3.84,"v",[("THAT'S",3.90),("A",4.22),("WRAP",4.34)]),
("v","d2_IMG_5148",24.14,1.2,None,24.14,"v",[("HAD",24.30),("A",24.40),("BLAST",24.50)]),
]
FR=30; T={}; t=0
for s in S: T[s[0]]=t/FR; t+=round(s[3]*FR)
TOT=t/FR; L={s[0]:round(s[3]*FR)/FR for s in S}; BY={s[0]:s for s in S}
at=lambda n,src:T[n]+src-(BY[n][5] if BY[n][4] or BY[n][5] else BY[n][2])
# beat plays only inside these windows: (start on his word, end = next mishap)
G=[(at("c",13.70),T["e"]),(at("k",3.22),T["l"]),(at("o",10.06),T["p"]),(at("q",3.10),TOT)]
HDR="format=yuv420p,eq=saturation=1.22:contrast=1.04,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709"
ALEN={"v":.69} # his next, uncaptioned sentence starts right after
CROP={'x':'crop=1296:2304:540:1080,','y':'crop=1296:2304:330:940,'}
def seg(s):
    fr=round(s[3]*FR)
    sp.run(["nice","-n","5","ffmpeg","-v","error","-y","-threads","2","-ss",str(s[2]),"-t",str(s[3]+.3),"-i",R+s[1]+".MOV","-an","-vf",
     f"setpts=PTS-STARTPTS,fps={FR},{CROP.get(s[0],'')}scale=1080:1920:flags=bicubic:in_color_matrix=bt2020:out_color_matrix=bt709,{HDR},tpad=stop_mode=clone:stop_duration=0.3","-frames:v",str(fr),"-c:v","libx264","-preset","veryfast","-crf","14","-threads","2",f"seg/{s[0]}.mp4"],check=True,stdin=sp.DEVNULL)
def music():
    SR=48000; B=.5; rng=np.random.default_rng(7); N=int(SR*TOT); out=np.zeros((N+SR*2,2))
    tt=lambda d:np.arange(int(SR*d))/SR
    hp=lambda x:np.concatenate([[0],x[1:]-.86*x[:-1]])
    note=lambda m:440*2**((m-69)/12)
    kick=lambda:np.sin(2*np.pi*(48*tt(.32)+102/28*(1-np.exp(-28*tt(.32)))))*np.exp(-9*tt(.32))
    def clap(): x=tt(.2); return hp(rng.standard_normal(len(x)))*(np.exp(-22*x)*.6+sum(np.where(x>=d,np.exp(-60*(x-d)),0) for d in(0,.011,.022)))*.32
    def hat(o): x=tt(.16 if o else .05); return hp(hp(rng.standard_normal(len(x))))*np.exp(-(22 if o else 80)*x)*.16
    def pl(m,d=.45): x=tt(d); f=note(m); return (np.sin(2*np.pi*f*x)+.45*np.sin(4*np.pi*f*x)*np.exp(-9*x))*np.exp(-7*x)*(1-np.exp(-400*x))
    def bass(m,d): x=tt(d); f=note(m); return np.tanh(1.8*(np.sin(2*np.pi*f*x)+.3*np.sin(4*np.pi*f*x)))*(1-np.exp(-200*x))*np.minimum(1,(d-x)*40)
    ch=[(45,(57,60,64,69)),(41,(57,60,65,69)),(48,(55,60,64,67)),(43,(55,59,62,67))]
    bar0=0
    for gi,(a,b) in enumerate(G):
        n=int((b-a)*SR); m=np.zeros((n+SR,2))
        def add(x,t,g=1,p=0.):
            i=int(t*SR)
            if i>=len(m): return
            x=x[:len(m)-i]; m[i:i+len(x),0]+=x*g*(1-max(p,0)); m[i:i+len(x),1]+=x*g*(1+min(p,0))
        k=0
        while k*B<b-a:
            t=k*B; add(kick(),t,.9)
            if k%2: add(clap(),t,.8)
            for h in range(2): add(hat(h==1 and k%4==3),t+h*B/2,.8,.25)
            r,c=ch[int(t//1+bar0)%4]; add(bass(r-12+12*(r<43),.2),t,.3); add(bass(r-12+12*(r<43),.17),t+.25,.24)
            for q,s_ in enumerate((0,2,1,3)):
                if gi==3 or (k*4+q)%8 in(0,3,4,6,7): add(pl(c[s_]+12),t+q*.125,.17,(-.4,.4)[q%2])
            k+=1
        bar0+=int((b-a)//1)
        for z in(57,64,69): add(pl(z,1.),0,.16)
        m=m[:n]
        if gi<3: # record-stop into the next mishap: last 0.28 s slows down and dies
            q=int(.28*SR); src=m[n-q:].copy(); u=np.arange(q)/q; pos=(u-u*u/2)*q
            for c_ in(0,1): m[n-q:,c_]=np.interp(pos,np.arange(q),src[:,c_])*(1-u)
        else: q=int(.35*SR); m[-q:]*=np.linspace(1,0,q)[:,None]
        i=int(a*SR); out[i:i+n]+=m
    # dry woodblock tick while things go wrong
    x=tt(.06); tick=np.sin(2*np.pi*1150*x)*np.exp(-90*x)*.16; edges=[(T["b"],G[0][0]),(T["e"],G[1][0]),(T["l"],G[2][0]),(T["p"],G[3][0])]
    for a,b in edges:
        y=a
        while y<b-.1: i=int(y*SR); out[i:i+len(tick)]+=tick[:,None]; y+=B
    y=np.tanh(out[:N]*1.1); y/=abs(y).max()/.89
    w=wave.open("music.wav","wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y*32767).astype(np.int16).tobytes()); w.close()
def final(out="out.mp4"):
    ts=lambda x:"0:%02d:%05.2f"%(x//60,x%60); ev=[]
    Y="&H0000D7FF&"; GR="&H0050C83C&"; W="&H00FFFFFF&"
    def line(a,b,st,x,y,txt,fx="",ly=0): ev.append(f"Dialogue: {ly},{ts(a)},{ts(b)},{st},,0,0,0,,{{\\an5\\pos({x},{y}){fx}}}{txt}")
    for s in S: # spoken words, short groups, current word in yellow, VIBE words green
        ws=s[7]
        if not ws: continue
        end=T[s[0]]+L[s[0]]; groups=[]; cur=[]
        for w in ws:
            if cur and (sum(len(x[0]) for x in cur)+len(cur)+len(w[0])>13): groups.append(cur); cur=[]
            cur.append(w)
        groups.append(cur); flat=[w for g in groups for w in g]; k=0
        for g in groups:
            for i,w in enumerate(g):
                a=max(T[s[0]],at(s[0],w[1])); k+=1
                b=at(s[0],flat[k][1]) if k<len(flat) else end
                hot=w[0] in("VIBE","VIBING","THRIVING","BLAST"); c=GR if hot else Y
                txt=" ".join((r"{\c%s}%s{\c%s}"%(c,x[0],W) if j==i else x[0]) for j,x in enumerate(g))
                pop=r"\fscx80\fscy80\t(0,80,\fscx100\fscy100)" if i==0 else ""
                line(a,b,"Say",540,1430,txt,pop)
    def pill(a,b,txt,ok=False): line(a,b,"Ok" if ok else "Pill",540,300,txt,r"\fscx60\fscy60\t(0,90,\fscx108\fscy108)\t(90,150,\fscx100\fscy100)",1)
    pill(0,T["b"],"SINGAPORE: THE VIBE CHECK")
    pill(T["b"],G[0][0],"PROBLEM 1: NO LOUNGE"); pill(G[0][0],G[0][1],"VIBE CHECK: PASSED",1)
    pill(T["e"],G[1][0],"PROBLEM 2: LEFT THE BAG"); pill(G[1][0],G[1][1],"VIBE CHECK: PASSED",1)
    pill(T["l"],G[2][0],"PROBLEM 3: WRONG WAY, TWICE"); pill(G[2][0],G[2][1],"VIBE CHECK: PASSED",1)
    pill(T["p"],G[3][0],"PROBLEM 4: RAIN"); pill(G[3][0],T["x"],"VIBE CHECK: PASSED",1)
    pill(T["x"],T["z"],"13TH WORLD ZOROASTRIAN CONGRESS",1); pill(T["z"],TOT,"VIBE CHECK: PASSED",1)
    st="Format: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, BorderStyle, Outline, Shadow, Alignment\n"
    head="[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\n[V4+ Styles]\n"+st
    head+="Style: Say,Anton,150,&H00FFFFFF,&H00000000,&H80000000,0,1,8,4,5\nStyle: Pill,Anton,88,&H00FFFFFF,&H002828D2,&H00000000,0,3,22,0,5\nStyle: Ok,Anton,88,&H00FFFFFF,&H00468C1E,&H00000000,0,3,22,0,5\n"
    open("cap.ass","w").write(head+"[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"+"\n".join(ev)+"\n")
    open("list.txt","w").write("".join(f"file 'seg/{s[0]}.mp4'\n" for s in S))
    inp=["-f","concat","-i","list.txt","-i","music.wav"]; f=""; n=2; mx=""
    for s in S:
        if s[6]==0: continue
        A=ALEN.get(s[0],L[s[0]]); c=s[4] or s[1]; inp+=["-ss",str(s[5]),"-t",str(A),"-i",R+c+".MOV"]; ms=round(T[s[0]]*1000)
        lv="highpass=f=110,dynaudnorm=f=150:g=5:p=0.7:m=12,loudnorm=I=-15:TP=-2," if s[6]=="v" else f"volume={s[6]},"
        f+=f"[{n}:a:0]aresample=48000,aformat=channel_layouts=stereo,{lv}aresample=48000,atrim=0:{A},afade=t=in:d=0.02,afade=t=out:st={A-.03:.3f}:d=0.03,adelay={ms}|{ms}[a{n}];"; mx+=f"[a{n}]"; n+=1
    talk="+".join(f"between(t,{T[s[0]]:.3f},{T[s[0]]+L[s[0]]:.3f})" for s in S if s[6]=="v")
    f+=f"[1:a]volume='if({talk},0.34,0.62)':eval=frame[mu];[mu]{mx}amix=inputs={n-1}:normalize=0:duration=first,alimiter=limit=0.9,loudnorm=I=-14:TP=-1.2,aresample=48000[au];[0:v]ass=cap.ass:fontsdir=../fonts,format=yuv420p[v]"
    sp.run(["ffmpeg","-v","error","-y",*inp,"-filter_complex",f,"-map","[v]","-map","[au]","-t",str(TOT),"-c:v","libx264","-preset","veryfast","-crf","20","-maxrate","12M","-bufsize","24M","-threads","4","-color_primaries","bt709","-color_trc","bt709","-colorspace","bt709","-c:a","aac","-b:a","192k","-movflags","+faststart",out],check=True,stdin=sp.DEVNULL)
if __name__=="__main__":
    A=sys.argv[1:]; print("total %.2f"%TOT,{k:round(v,2) for k,v in T.items()},[tuple(round(x,2) for x in g) for g in G])
    if "segs" in A or "all" in A:
        only=[x for x in A if len(x)==1]
        with TP(3) as p: list(p.map(seg,[s for s in S if not only or s[0] in only]))
    if "music" in A or "all" in A: music()
    if "final" in A or "all" in A: final()
