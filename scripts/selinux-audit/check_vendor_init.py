import sys,re,subprocess,glob,os
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__))); from fclib import *
POL=S+'/vendor/etc/selinux/precompiled_sepolicy'
G={}
for l in open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'genfs.txt')):
    t=l.split()
    if len(t)>=4 and t[0]=='genfscon':
        G.setdefault(t[1],[]).append((t[2],t[-1].split(':')[2]))
def genfs(fs,p):
    best=None
    for path,c in G.get(fs,[]):
        if p==path or p.startswith(path.rstrip('/')+'/') or path=='/':
            if best is None or len(path)>len(best[0]): best=(path,c)
    return best[1] if best else None
def lab(p,isdir=False):
    if p.startswith('/sys/'):
        fc=lookup(p); g=genfs('sysfs',p[4:])
        return (fc if fc not in ('sysfs',None) else g), f'fc={fc} genfs={g}'
    if p.startswith('/proc/'): return genfs('proc',p[5:]),''
    if p.startswith('/vendor/'): p='/system'+p
    return lookup(p,'-d' if isdir else None),''
PC=[]
for f in [S+'/etc/selinux/plat_property_contexts',S+'/system_ext/etc/selinux/system_ext_property_contexts',S+'/vendor/etc/selinux/vendor_property_contexts']:
    for l in open(f):
        t=l.split()
        if len(t)>=2 and not t[0].startswith('#'): PC.append((t[0],t[1].split(':')[2], len(t)>2 and t[2]=='exact'))
def plab(name):
    best=None
    for k,c,ex in PC:
        if ex:
            if name==k: return c
        elif name.startswith(k) and (best is None or len(k)>=len(best[0])): best=(k,c)
    return best[1] if best else 'default_prop'
cache={}
def allowed(src,tgt,cls,perm):
    k=(src,tgt,cls,perm)
    if k not in cache:
        cache[k]=bool(subprocess.run(['sesearch','-A','-s',src,'-t',tgt,'-c',cls,'-p',perm,POL],capture_output=True,text=True).stdout.strip())
    return cache[k]
D='vendor_init'
out=[]
for rc in glob.glob(S+'/vendor/etc/init/hw/*.rc')+glob.glob(S+'/vendor/etc/init/*.rc'):
    trig=None
    for n,line in enumerate(open(rc,errors='ignore'),1):
        t=line.split()
        if not t or t[0].startswith('#'): continue
        if t[0]=='on': trig=' '.join(t[1:]); continue
        if t[0]=='service': trig=None; continue
        if trig is None: continue
        cmd=t[0]; res=None
        try:
            if cmd=='write' and t[1].startswith('/'):
                l,info=lab(t[1]); res=('write',t[1],l,info,bool(l and allowed(D,l,'file','write')))
            elif cmd=='chown' and t[3].startswith('/'):
                l,info=lab(t[3]); res=('chown',t[3],l,info,bool(l and any(allowed(D,l,c,'setattr') for c in ('file','dir','chr_file','lnk_file'))))
            elif cmd=='chmod' and t[2].startswith('/'):
                l,info=lab(t[2]); res=('chmod',t[2],l,info,bool(l and any(allowed(D,l,c,'setattr') for c in ('file','dir','chr_file'))))
            elif cmd=='mkdir':
                l,info=lab(t[1],True); res=('mkdir',t[1],l,info,bool(l and allowed(D,l,'dir','create')))
            elif cmd=='setprop':
                l=plab(t[1]); res=('setprop',t[1],l,'',allowed(D,l,'property_service','set'))
            elif cmd in ('symlink','copy','insmod','rm','mount','restorecon_recursive','exec','swapon_all','mount_all'):
                res=(cmd,' '.join(t[1:3]),'-','',None)
        except IndexError: pass
        if res: out.append((os.path.basename(rc),n,trig)+res)
for o in out:
    if o[-1] is not True: print(*o,sep=' | ')
print('checked',len(out),'denied',sum(1 for o in out if o[-1] is False))
