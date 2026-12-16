import sys,socket,struct,subprocess as sp,threading,time,json,os,traceback,random
import av
import numpy as np
from PySide6.QtCore import *
from PySide6.QtGui import *
from PySide6.QtWidgets import *

JAR='scrcpy-server.jar';PT=27183;CF='b.json';MS=1920;BR=16000000;FPS=60
NK={'tap':1,'stick':4,'cstick':4,'cam':1,'lmb':0,'rmb':0}
def lg(m):
    try:open('log.txt','a',encoding='utf-8').write(str(m)+'\n')
    except Exception:pass
    try:print(m,flush=True)
    except Exception:pass
CSS="""
QWidget{background:#313338;color:#dbdee1;font-family:'Segoe UI',Arial;font-size:13px}
#sb{background:#2b2d31}
#bb{background:#232428}
QPushButton{background:#4e5058;border:none;border-radius:4px;padding:7px 14px;color:#fff}
QPushButton:hover{background:#6d6f78}
QPushButton#a{background:#5865f2}
QPushButton#a:hover{background:#4752c4}
QPushButton#d{background:#da373c}
QPushButton#d:hover{background:#a12828}
QListWidget{background:#1e1f22;border:none;border-radius:4px;outline:0}
QListWidget::item{padding:7px}
QListWidget::item:selected{background:#404249}
QLabel{background:transparent;color:#949ba4;font-weight:bold}
QPushButton#h{background:#232428;padding:0;border-radius:0;color:#949ba4}
QPushButton#h:hover{background:#404249}
"""

def kl():
    try:
        sp.run(['adb','shell','pkill','-f','com.genymobile.scrcpy.Serve[r]'],capture_output=True,timeout=5)
        r=sp.run(['adb','shell','ps -A -o PID,ARGS'],capture_output=True,text=True,timeout=5)
        for l in r.stdout.splitlines():
            if 'scrcpy.Server' in l and l.split()[0].isdigit():
                sp.run(['adb','shell','kill','-9',l.split()[0]],capture_output=True,timeout=5)
    except Exception:lg(traceback.format_exc())

class V(QWidget):
    def __init__(s,a):
        super().__init__();s.a=a
        s.setFocusPolicy(Qt.StrongFocus);s.setMouseTracking(True);s.setMinimumSize(480,270)
    def rc(s):
        w,h=s.a.w or 1,s.a.h or 1
        k=min(s.width()/w,s.height()/h)
        return QRectF((s.width()-w*k)/2,(s.height()-h*k)/2,w*k,h*k)
    def vn(s,p):
        r=s.rc()
        return (min(max((p.x()-r.x())/r.width(),0),1),min(max((p.y()-r.y())/r.height(),0),1))
    def paintEvent(s,e):
        p=QPainter(s);p.fillRect(s.rect(),QColor('#1e1f22'))
        if s.a.im is None: return
        r=s.rc();p.setRenderHint(QPainter.SmoothPixmapTransform);p.drawImage(r,s.a.im)
        p.setRenderHint(QPainter.Antialiasing)
        for b in s.a.bs:
            if b['x'] is None: continue
            x=r.x()+b['x']*r.width();y=r.y()+b['y']*r.height()
            p.setPen(QPen(QColor('#5865f2'),2));p.setBrush(QColor(88,101,242,70))
            rr=r.height()*.12 if b['t'] in('stick','cstick') else 18
            p.drawEllipse(QPointF(x,y),rr,rr)
            p.setPen(QColor('#fff'))
            n=b['t'].upper() if b['t'] in('lmb','rmb') else ' '.join(QKeySequence(k).toString() for k in b['k']) or '?'
            p.drawText(QRectF(x-40,y-10,80,20),Qt.AlignCenter,n if b['t']!='cam' else 'CAM '+n)
        g=s.a.gp
        if s.a.pl is not None and g is not None:
            q=s.a.bs[s.a.pl]['t'];rr=r.height()*.12 if q in('stick','cstick') else 18
            p.setPen(QPen(QColor('#ffffff'),2));p.setBrush(QColor(255,255,255,50))
            p.drawEllipse(QPointF(g.x(),g.y()),rr,rr)
    def mousePressEvent(s,e):s.a.me(e,0)
    def mouseReleaseEvent(s,e):s.a.me(e,1)
    def mouseMoveEvent(s,e):s.a.me(e,2)
    def keyPressEvent(s,e):s.a.kp(e,1)
    def keyReleaseEvent(s,e):s.a.kp(e,0)

class A(QWidget):
    fr=Signal(QImage)
    def __init__(s):
        super().__init__()
        s.setWindowTitle('Mirror');s.resize(1100,720);s.setStyleSheet(CSS)
        s.im=None;s.w=s.h=0;s.v=s.c=s.pr=None
        s.bs=[];s.ks=set();s.ts={};s.cam=None;s.ct=0;s.cp=[0,0];s.lm=0;s.md=0;s.so=1;s.bz=0;s.le=0;s.pl=None;s.gp=None;s.hm=set();s.bu=0;s.gn=0;s.ti='';s.io=None;s.cf=None;s.nk=0
        s.fr.connect(s.sf)
        try:s.bs=json.load(open(CF))
        except Exception:pass
        s.vw=V(s)
        L=QHBoxLayout(s);L.setContentsMargins(0,0,0,0);L.setSpacing(0)
        lf=QVBoxLayout();lf.setSpacing(0);lf.addWidget(s.vw,1)
        bb=QWidget();bb.setObjectName('bb');hb=QHBoxLayout(bb)
        for t,f,o in(('Stream',s.sc,'a'),):
            x=QPushButton(t);x.setFocusPolicy(Qt.NoFocus)
            if o:x.setObjectName(o)
            x.clicked.connect(f);hb.addWidget(x)
            if t=='Stream':s.ind=QLabel('\u25cf Off');s.ind.setStyleSheet('color:#f23f43;font-weight:bold');hb.addWidget(s.ind);hb.addStretch(1)
        lf.addWidget(bb);s.mk(L);L.addLayout(lf,1)
        sb=QWidget();sb.setObjectName('sb');sb.setFixedWidth(230);sv=QVBoxLayout(sb)
        sv.addWidget(QLabel('BINDS'))
        s.ls=QListWidget();s.ls.setFocusPolicy(Qt.NoFocus);sv.addWidget(s.ls,1)
        for t,n in(('tap','Tap'),('stick','Stick'),('cstick','Stick 2'),('cam','Cam'),('lmb','LMB'),('rmb','RMB')):
            x=QPushButton(n);x.setFocusPolicy(Qt.NoFocus)
            x.clicked.connect(lambda _,t=t:s.ad(t));sv.addWidget(x)
        x=QPushButton('Delete');x.setObjectName('d');x.setFocusPolicy(Qt.NoFocus);x.clicked.connect(s.dl);sv.addWidget(x)
        L.addWidget(sb)
        s.rl()
        s.tm=QTimer();s.tm.timeout.connect(s.idle);s.tm.start(40)
        threading.Thread(target=s.go,daemon=True).start()
        s.vw.setFocus()
    def mk(s,L):
        s.pn=QWidget();s.pn.setObjectName('sb');s.pn.setFixedWidth(0);s.po=0
        pv=QVBoxLayout(s.pn);pv.addWidget(QLabel('DEVICE'))
        for t,f in(('Display On',s.don),('Display Off',s.dof),('Vol +',lambda:s.kc(24)),('Vol -',lambda:s.kc(25)),('Mute',lambda:s.kc(164))):
            x=QPushButton(t);x.setFocusPolicy(Qt.NoFocus);x.clicked.connect(f);pv.addWidget(x)
        x=QPushButton('Hold Power');x.setFocusPolicy(Qt.NoFocus);x.pressed.connect(lambda:s.kd(26,0));x.released.connect(lambda:s.kd(26,1));pv.addWidget(x)
        for t,f in(('Reboot',s.rb),('Shutdown',s.sd)):
            x=QPushButton(t);x.setObjectName('d');x.setFocusPolicy(Qt.NoFocus);x.clicked.connect(f);pv.addWidget(x)
        pv.addStretch(1)
        s.hd=QPushButton('\u203a');s.hd.setObjectName('h');s.hd.setFixedWidth(14);s.hd.setFocusPolicy(Qt.NoFocus);s.hd.clicked.connect(s.tg)
        s.an=QVariantAnimation(s);s.an.setDuration(180);s.an.valueChanged.connect(lambda v:s.pn.setFixedWidth(int(v)))
        L.addWidget(s.pn);L.addWidget(s.hd)
    def tg(s):
        s.po^=1;s.an.stop();s.an.setStartValue(s.pn.width());s.an.setEndValue(170 if s.po else 0);s.an.start()
        s.hd.setText('\u2039' if s.po else '\u203a')
    def don(s):
        s.snd(struct.pack('>BB',10,1));s.kc(224)
    def dof(s):
        s.snd(struct.pack('>BB',10,0))
    def kd(s,k,a):
        s.snd(struct.pack('>BBiii',0,a,k,0,0))
    def rb(s):s.pw_('Reboot phone?',['adb','reboot'])
    def sd(s):s.pw_('Shut down phone?',['adb','shell','reboot','-p'])
    def pw_(s,m,c):
        r=QMessageBox.question(s,'Mirror',m);s.vw.setFocus()
        if r!=QMessageBox.Yes:return
        s.stp()
        threading.Thread(target=lambda:sp.run(c,capture_output=True),daemon=True).start()
    def sf(s,i):
        s.im=i;s.bu=0;s.vw.update()
    def sv_(s):
        json.dump(s.bs,open(CF,'w'))
    def rl(s):
        s.ls.clear()
        for b in s.bs:
            n=' '.join(QKeySequence(k).toString() for k in b['k'])
            s.ls.addItem('%s %s%s'%(b['t'],n,' ...' if (b['x'] is None or len(b['k'])<NK[b['t']]) else ''))
    def ad(s,t):
        if s.pl is not None:s.cx()
        k={'tap':[],'stick':[87,65,83,68],'cstick':[],'cam':[16777264],'lmb':[],'rmb':[]}[t]
        s.bs.append({'t':t,'x':None,'y':None,'k':k});s.pl=len(s.bs)-1;s.gp=None
        s.vw.setCursor(Qt.CrossCursor);s.sv_();s.rl();s.vw.setFocus()
    def cx(s):
        if s.pl is None:return
        del s.bs[s.pl];s.pl=None;s.gp=None;s.vw.unsetCursor();s.sv_();s.rl();s.vw.update()
    def dl(s):
        r=s.ls.currentRow()
        if r<0:return
        s.rel();del s.bs[r]
        if s.pl is not None:
            if r==s.pl:s.pl=None;s.gp=None
            elif r<s.pl:s.pl-=1
        s.sv_();s.rl();s.vw.update()
    def rh(s):
        for i in list(s.hm):
            b=s.bs[i]
            if b['x'] is not None:s.tc(1,10+i,b['x'],b['y'])
        s.hm=set()
    def cb(s,e,k):
        n='lmb' if e.button()==Qt.LeftButton else 'rmb' if e.button()==Qt.RightButton else None
        if not n:return
        for i,b in enumerate(s.bs):
            if b['t']==n and b['x'] is not None:
                if k==0:s.hm.add(i);s.tc(0,10+i,b['x'],b['y'])
                elif i in s.hm:s.hm.discard(i);s.tc(1,10+i,b['x'],b['y'])
                return
    def rel(s):
        s.rh()
        for i in list(s.ts):
            b=s.bs[i];s.tc(1,10+i,b['x'],b['y'])
        s.ts={}
        if s.ct:s.tc(1,10+s.cam,*s.cp);s.ct=0
        s.cam=None;s.vw.unsetCursor()
    def snd(s,d):
        if not s.c:return
        try:s.c.sendall(d)
        except Exception:pass
    def tc(s,a,i,x,y):
        if not s.w:return
        x=min(max(x,0),.999);y=min(max(y,0),.999)
        s.snd(struct.pack('>BBqiiHHHii',2,a,i,int(x*s.w),int(y*s.h),s.w,s.h,0 if a==1 else 65535,0,0))
    def kc(s,k):
        for a in(0,1):s.snd(struct.pack('>BBiii',0,a,k,0,0))
    def lk(s):
        s.so^=1;s.snd(struct.pack('>BB',10,s.so))
        if s.so:s.kc(224)
    def stp(s):
        try:s.rel()
        except Exception:pass
        v,c,pr=s.v,s.c,s.pr
        s.gn+=1;s.ti='stopped'
        s.v=s.c=None;s.w=s.h=0;s.im=None
        for x in(v,c):
            try:x.close()
            except Exception:pass
        try:pr.terminate()
        except Exception:pass
        s.vw.update()
    def sc(s):
        if s.v:s.stp()
        elif not s.bz:threading.Thread(target=s.go,daemon=True).start()
    def idle(s):
        n=('Mirror '+s.ti).strip()
        if s.windowTitle()!=n:s.setWindowTitle(n)
        o=s.ti=='live'
        if o!=s.io:
            s.io=o;s.ind.setText('\u25cf On' if o else '\u25cf Off');s.ind.setStyleSheet('color:#23a55a;font-weight:bold' if o else 'color:#f23f43;font-weight:bold')
        if s.ct and time.time()-s.lm>.15:
            s.tc(1,10+s.cam,*s.cp);s.ct=0
    def me(s,e,k):
        if s.pl is not None:
            if k==2:s.gp=e.position();s.vw.update()
            elif k==0 and e.button()==Qt.LeftButton:
                b=s.bs[s.pl];b['x'],b['y']=s.vw.vn(e.position());s.pl=None;s.gp=None;s.vw.unsetCursor();s.sv_();s.rl();s.vw.update()
            elif k==0:s.cx()
            return
        if s.cam is not None:
            if k==2:s.cm(e)
            else:s.cb(e,k)
            return
        x,y=s.vw.vn(e.position())
        if k==0 and e.button()==Qt.LeftButton:
            s.md=1;s.tc(0,0,x,y)
        elif k==2 and s.md:s.tc(2,0,x,y)
        elif k==1 and s.md:s.md=0;s.tc(1,0,x,y)
    def cm(s,e):
        g=e.globalPosition().toPoint();c=s.vw.mapToGlobal(s.vw.rect().center())
        dx,dy=g.x()-c.x(),g.y()-c.y()
        if not dx and not dy:return
        QCursor.setPos(c);b=s.bs[s.cam];r=s.vw.rc();s.lm=time.time()
        if not s.ct:
            s.cp=[b['x'],b['y']];s.tc(0,10+s.cam,*s.cp);s.ct=1
        s.cp[0]+=dx/r.width()*1.6;s.cp[1]+=dy/r.height()*1.6
        if abs(s.cp[0]-b['x'])>.25 or abs(s.cp[1]-b['y'])>.25:
            s.tc(1,10+s.cam,*s.cp);s.ct=0;return
        s.tc(2,10+s.cam,*s.cp)
    def cg(s,i):
        if s.cam==i:
            if s.ct:s.tc(1,10+i,*s.cp);s.ct=0
            s.rh();s.cam=None;s.vw.unsetCursor()
        else:
            s.cam=i;s.vw.setCursor(Qt.BlankCursor);QCursor.setPos(s.vw.mapToGlobal(s.vw.rect().center()))
            if s.md:s.md=0
    def sti(s,i,b):
        u,l,d,r=[x in s.ks for x in b['k']]
        dx=r-l;dy=d-u;n=(dx*dx+dy*dy)**.5
        if n:
            dx/=n;dy/=n;ry=.12;rx=ry*s.h/s.w
            if i not in s.ts:s.ts[i]=1;s.tc(0,10+i,b['x'],b['y'])
            s.tc(2,10+i,b['x']+dx*rx,b['y']+dy*ry)
        elif i in s.ts:
            del s.ts[i];s.tc(1,10+i,b['x'],b['y'])
    def kp(s,e,d):
        if e.isAutoRepeat():return
        k=e.key();b=s.bs[-1] if s.bs else None
        if d and b and b['x'] is not None and len(b['k'])<NK[b['t']]:
            b['k'].append(k);s.sv_();s.rl();s.vw.update();return
        (s.ks.add if d else s.ks.discard)(k)
        for i,b in enumerate(s.bs):
            if b['x'] is None or len(b['k'])<NK[b['t']]:continue
            if b['t']=='tap' and b['k'][0]==k:s.tc(0 if d else 1,10+i,b['x'],b['y'])
            elif b['t'] in('stick','cstick') and k in b['k']:s.sti(i,b)
            elif b['t']=='cam' and b['k'][0]==k and d:s.cg(i)
    def go(s):
        s.bz=1;s.gn+=1;g=s.gn
        try:s.go2(g)
        except Exception:
            lg(traceback.format_exc());s.ti='error'
        s.bz=0
    def go2(s,g):
        s.ti='adb'
        r=sp.run(['adb','devices'],capture_output=True,text=True);lg(r.stdout+r.stderr)
        ds=[l.split() for l in r.stdout.splitlines()[1:] if l.strip()]
        if not any(len(x)>1 and x[1]=='device' for x in ds):
            s.ti='no device'+(' unauthorized' if any(len(x)>1 and x[1]=='unauthorized' for x in ds) else '');return
        sp.run(['adb','shell','input','keyevent','224'],capture_output=True)
        r=sp.run(['adb','push',JAR,'/data/local/tmp/scrcpy-server.jar'],capture_output=True,text=True);lg(r.stdout+r.stderr)
        sd_='%08x'%random.randint(1,0x7fffffff)
        r=sp.run(['adb','forward','tcp:%d'%PT,'localabstract:scrcpy_'+sd_],capture_output=True,text=True);lg(r.stdout+r.stderr)
        kl();time.sleep(.5)
        s.ti='starting'
        s.pr=sp.Popen(['adb','shell','CLASSPATH=/data/local/tmp/scrcpy-server.jar','app_process','/','com.genymobile.scrcpy.Server','3.1','scid='+sd_,'audio=false','control=true','tunnel_forward=true','send_dummy_byte=false','send_device_meta=false','send_codec_meta=false','send_frame_meta=true','max_size=%d'%MS,'video_bit_rate=%d'%BR,'max_fps=%d'%FPS],stdout=sp.DEVNULL,stderr=open('srv.log','wb'))
        time.sleep(1.5)
        s.ti='connecting'
        for i in range(40):
            if g!=s.gn:return
            if s.pr.poll() is not None:
                lg('server exited');s.ti='server exited';return
            try:
                v=socket.create_connection(('127.0.0.1',PT));time.sleep(.2)
                c=socket.create_connection(('127.0.0.1',PT));c.setsockopt(socket.IPPROTO_TCP,socket.TCP_NODELAY,1)
            except Exception:
                time.sleep(.7);continue
            s.v=v;s.c=c;s.ti='waiting video'
            s.snd(struct.pack('>BB',10,1))
            if s.rd(g):return
            s.v=s.c=None
            for x in(v,c):
                try:x.close()
                except Exception:pass
            time.sleep(.7)
        s.ti='no connection'
    def nd(s):
        c=av.CodecContext.create('h264','r')
        try:c.thread_type='SLICE'
        except Exception:pass
        return c
    def rd(s,g):
        sk=s.v;got=0;b=bytearray();s.cf=None;s.nk=0;ne=0
        cd=s.nd()
        while 1:
            while len(b)>=12:
                n=struct.unpack('>I',b[8:12])[0]
                if n>8000000:
                    s.ti='bad stream';lg('bad header '+bytes(b[:32]).hex());b.clear();break
                if len(b)<12+n:break
                fl=b[0];pk=bytes(b[12:12+n]);del b[:12+n]
                if fl&0x80:s.cf=pk
                elif s.nk:
                    if not fl&0x40:continue
                    s.nk=0
                try:
                    for f in cd.decode(av.Packet(pk)):
                        s.w,s.h=f.width,f.height
                        if s.bu:continue
                        a=np.ascontiguousarray(f.to_ndarray(format='rgb24'));s.bu=1
                        s.fr.emit(QImage(a.data,f.width,f.height,f.width*3,QImage.Format_RGB888).copy())
                        if s.ti!='live':s.ti='live'
                except Exception as x:
                    s.ti='decode error: '+(type(x).__name__+' '+str(x))[:60]
                    if ne<5:ne+=1;lg(traceback.format_exc())
                    cd=s.nd();s.nk=1
                    if s.cf:
                        try:cd.decode(av.Packet(s.cf))
                        except Exception:pass
            try:d=sk.recv(262144)
            except Exception:break
            if not d:break
            if not got:lg('first '+bytes(d[:24]).hex())
            got=1;b+=d
        if got and g==s.gn:s.ti='stopped'
        return got or g!=s.gn
    def closeEvent(s,e):
        try:s.snd(struct.pack('>BB',10,1));time.sleep(.15)
        except Exception:pass
        try:s.pr.terminate()
        except Exception:pass
        kl()
        sp.run(['adb','forward','--remove','tcp:%d'%PT],capture_output=True)
        os._exit(0)

if __name__=='__main__':
    q=QApplication(sys.argv);a=A();a.show();sys.exit(q.exec())
