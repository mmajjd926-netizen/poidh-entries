"""Cut list -> 1080x1920 SDR segments -> captions (ASS) -> mix. Usage: build.py [segs] [final]"""
import subprocess as sp, sys
from concurrent.futures import ThreadPoolExecutor as TP
# name, clip, source in, output length, speed, voice gain
S=[("a","IMG_5037.MOV",4.55,1.35,1,.35),("b","IMG_5003.MOV",0.0,.65,1,.3),("c","IMG_5002.MOV",3.15,2.5,1,1.5),
("d","IMG_5008.MOV",.5,1.0,6,0),("e","IMG_5020.MOV",.78,1.7,1,1.5),("f","IMG_5020.MOV",3.3,1.3,1,1.5),
("g","IMG_5036.MOV",1.25,.75,1,.3),("h","IMG_5041.MOV",9.6,.5,4,0),("i","IMG_5042.MOV",.9,.75,1.6,.2),("j","IMG_5043.MOV",1.0,.5,1.5,.2),
("k","IMG_5058.MOV",2.4,.75,1,.3),("l","IMG_5059.MOV",3.5,1.25,1,.3),("m","IMG_5002.MOV",9.95,1.5,1,1.5)]
HDR="zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=mobius:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p"
def seg(s):
    n,c,t,d,v,_=s; fr=round(d*30)
    sp.run(["nice","-n","5","ffmpeg","-v","error","-y","-threads","2","-ss",str(t),"-t",str(d*v+.3),"-i","raw/"+c,"-an","-vf",
     f"setpts=(PTS-STARTPTS)/{v},fps=30,scale=1080:1920:flags=bicubic,{HDR}","-frames:v",str(fr),"-c:v","libx264","-preset","veryfast","-crf","14","-threads","2",f"seg/{n}.mp4"],check=True)
if "segs" in sys.argv:
    with TP(3) as p: list(p.map(seg,S))
if "final" in sys.argv:
    st=0; st_={}
    for s in S: st_[s[0]]=st; st+=round(s[3]*30)/30
    print("total",st)
    ts=lambda x:"0:%02d:%05.2f"%(x//60,x%60)
    W,Y="&H00FFFFFF","&H0000D7FF"
    ev=[]
    def cap(a,b,txt,style="Big",y=1480,pop=True):
        fx=r"{\an5\pos(540,%d)%s}"%(y,r"\fscx70\fscy70\t(0,90,\fscx106\fscy106)\t(90,150,\fscx100\fscy100)" if pop else "")
        ev.append(f"Dialogue: 0,{ts(a)},{ts(b)},{style},,0,0,0,,{fx}{txt}")
    q=lambda n,src:st_[n]+src-[s for s in S if s[0]==n][0][2]
    cap(0,1.35,"SINGAPORE'S AIRPORT\\NHAS A ROBOT COP",y=1440,pop=False)
    cap(.65,1.35,"...STILL IN TESTING","Yel",1705)
    cap(1.35,2.0,"HOW ZAAL\\NGOT HERE","Yel",330)
    cap(2.0,q("c",4.28),"FIRST STOP"); cap(q("c",4.28),q("c",4.98),"ISTANBUL","Yel"); cap(q("c",4.98),4.5,"TURKEY","Yel")
    cap(4.5,5.5,"TOUCHDOWN")
    cap(5.5,7.2,"FLIGHT {\\c"+Y+"}NUMBER TWO",y=1560); cap(7.2,8.5,"ABOUT {\\c"+Y+"}NINE HOURS",y=1560)
    cap(8.5,9.25,"HELLO SINGAPORE","Yel"); cap(9.25,11.0,"HOP ON THE MRT",y=1560)
    cap(11.0,13.0,"PRIORITIES.",y=330)
    cap(13.0,14.5,"LET'S GET IT","Yel",330); cap(13.45,14.5,"NEXT: 13TH WORLD\\NZOROASTRIAN CONGRESS","Mid",1530)
    head="[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\n[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, BorderStyle, Outline, Shadow, Alignment\n"
    for n,z,c in(("Big",178,W),("Yel",188,Y),("Mid",128,W)): head+=f"Style: {n},Anton,{z},{c},&H00000000,&H80000000,0,1,7,3,5\n"
    open("cap.ass","w").write(head+"[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"+"\n".join(ev)+"\n")
    open("list.txt","w").write("".join(f"file 'seg/{s[0]}.mp4'\n" for s in S))
    inp=["-f","concat","-i","list.txt","-i","music.wav"]; f=""; n=2; mx=""
    for s in S:
        if not s[5]: continue
        inp+=["-ss",str(s[2]),"-t",str(s[3]*s[4]),"-i","raw/"+s[1]]
        ms=round(st_[s[0]]*1000); lv="highpass=f=110,loudnorm=I=-15:TP=-2," if s[5]>1 else f"volume={s[5]},"
        f+=f"[{n}:a:0]aresample=48000,aformat=channel_layouts=stereo,{'atempo=%s,'%s[4] if s[4]!=1 else ''}{lv}aresample=48000,afade=t=in:d=0.02,adelay={ms}|{ms}[a{n}];"; mx+=f"[a{n}]"; n+=1
    talk="between(t,2,4.5)+between(t,5.5,8.5)+between(t,13,14)"
    f+=f"[1:a]volume='if({talk},0.20,0.55)':eval=frame[mu];[mu]{mx}amix=inputs={n-1}:normalize=0:duration=first,alimiter=limit=0.9,loudnorm=I=-14:TP=-1.2,aresample=48000[au];[0:v]ass=cap.ass:fontsdir=fonts,format=yuv420p[v]"
    sp.run(["ffmpeg","-v","error","-y",*inp,"-filter_complex",f,"-map","[v]","-map","[au]","-t","14.5","-c:v","libx264","-preset","veryfast","-crf","21","-maxrate","12M","-bufsize","24M","-threads","4","-c:a","aac","-b:a","160k","-movflags","+faststart","out.mp4"],check=True)
