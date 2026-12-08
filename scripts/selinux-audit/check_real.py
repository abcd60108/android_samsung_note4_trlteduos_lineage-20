import os
import os,re,subprocess,sys
OUT=os.environ.get('PRODUCT_OUT','out/target/product/trlteduos'); S=OUT+'/system'
IMG=os.environ.get('SYSTEM_RAW_IMG','sys_raw.img'); DBG=os.environ.get('DEBUGFS','debugfs')
POL=S+'/vendor/etc/selinux/precompiled_sepolicy'
def dbg(cmd): return subprocess.run([DBG,'-R',cmd,IMG],capture_output=True,text=True).stdout
def imgpath(p):
    if p.startswith('/vendor/'): p='/system'+p
    elif p.startswith('/system_ext/'): p='/system'+p
    for _ in range(8):
        st=dbg(f'stat "{p}"')
        m=re.search(r'Fast link dest: "(.*)"',st)
        if not m: return p, ('Inode' in st)
        d=m.group(1)
        p = d if d.startswith('/') else os.path.normpath(os.path.join(os.path.dirname(p),d))
        if p.startswith('/vendor/'): p='/system'+p
    return p,True
def label(p):
    m=re.search(r'u:object_r:([^:]+):',dbg(f'ea_get "{p}" security.selinux')); return m.group(1) if m else None
def se(*a): return subprocess.run(['sesearch',*a,POL],capture_output=True,text=True).stdout
rcs=[]
for base in [S]:
    for dp,dn,fn in os.walk(base):
        if '/apex' in dp: continue
        rcs+= [os.path.join(dp,f) for f in fn if f.endswith('.rc')]
svcs=[]
for rc in rcs:
    cur=None
    for line in open(rc,errors='ignore'):
        t=line.split()
        if not t: continue
        if t[0]=='service' and len(t)>=3: cur={'n':t[1],'p':t[2],'sl':None,'rc':rc.replace(OUT,'')}; svcs.append(cur)
        elif t[0] in ('on','import','service'): cur=None
        elif cur is not None and t[0]=='seclabel': cur['sl']=t[1].split(':')[2]
bad=0
for s in svcs:
    if s['p'].startswith('/apex'): continue
    ip,exists=imgpath(s['p'])
    if not exists: print('MISSING-BINARY',s['n'],s['p'],s['rc']); continue
    lab=label(ip)
    if s['sl']:
        d=s['sl']
        ok=bool(se('-A','-s',d,'-t',lab,'-c','file','-p','entrypoint').strip())
        st='OK' if ok else 'NO-ENTRYPOINT'
    else:
        m=re.search(r'type_transition init \S+:process (\S+);',se('-T','-s','init','-t',lab,'-c','process'))
        d=m.group(1) if m else None
        st='OK' if d else 'NO-DOMAIN'
    if st!='OK' or '-v' in sys.argv: bad+=st!='OK'; print(st,s['n'],s['p'],'->',ip,lab,d,s['rc'])
print('services',len(svcs),'bad',bad)
