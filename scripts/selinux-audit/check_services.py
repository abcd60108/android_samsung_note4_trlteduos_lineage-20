import os
import os,re,subprocess,glob,sys
OUT=os.environ.get('PRODUCT_OUT','out/target/product/trlteduos')
S=OUT+'/system'
fcs=[S+'/etc/selinux/plat_file_contexts',S+'/system_ext/etc/selinux/system_ext_file_contexts',S+'/product/etc/selinux/product_file_contexts',S+'/vendor/etc/selinux/vendor_file_contexts']
fc='/tmp/all_fc'
open(fc,'w').write(''.join(open(f).read()+'\n' for f in fcs if os.path.exists(f)))
pol=S+'/vendor/etc/selinux/precompiled_sepolicy'
# init transitions
tt=subprocess.run(['sesearch','-T','-s','init','-c','process',pol],capture_output=True,text=True).stdout
trans={}
for l in tt.splitlines():
    m=re.match(r'type_transition init (\S+):process (\S+);',l.strip())
    if m: trans[m.group(1)]=m.group(2)
types=set(subprocess.run(['seinfo',pol,'-t'],capture_output=True,text=True).stdout.split())
rcs=[]
for base in [OUT+'/root',S]:
    for dp,dn,fn in os.walk(base):
        for f in fn:
            if f.endswith('.rc'): rcs.append(os.path.join(dp,f))
SPECS=[]
for l in open(fc):
    t=l.split()
    if not t or t[0].startswith('#'): continue
    if len(t)==3: path,ft,ctx=t
    elif len(t)==2: path,ctx=t; ft=None
    else: continue
    meta=bool(re.search(r'[.^$?*+|\[({]',path.replace('\\.','')))
    SPECS.append((meta,path,ft,ctx))
ORD=[x for x in SPECS if x[0]]+[x for x in SPECS if not x[0]]
CMP=[(re.compile('^'+p+'$'),ft,c) for m,p,ft,c in ORD]
def lookup(p):
    for rx,ft,c in reversed(CMP):
        if ft not in (None,'--'): continue
        if rx.match(p): return c.split(':')[2]
    return None
def ondisk(p):
    # map device path to out path
    for pre,rep in [('/system/vendor/',S+'/vendor/'),('/vendor/',S+'/vendor/'),('/system_ext/',S+'/system_ext/'),('/product/',S+'/product/'),('/system/',S+'/'),('/',OUT+'/root/')]:
        if p.startswith(pre): return os.path.exists(rep+p[len(pre):]) or os.path.islink(rep+p[len(pre):])
    return False
probs=[]
for rc in sorted(rcs):
    cur=None
    for line in open(rc,errors='ignore'):
        t=line.strip().split()
        if not t: continue
        if t[0]=='service' and len(t)>=3:
            cur={'name':t[1],'path':t[2],'seclabel':None,'rc':rc}
            svc=cur; 
            probs.append(cur)
        elif t[0] in('on','import'): cur=None
        elif cur and t[0]=='seclabel': cur['seclabel']=t[1]
res=[]
for s in probs:
    p=s['path']
    if s['seclabel']:
        d=s['seclabel'].split(':')[2]
        ok = d in types
        res.append(('SECLABEL-OK' if ok else 'SECLABEL-MISSINGTYPE',s['name'],p,d,s['rc']));continue
    if p.startswith('/apex/'):
        res.append(('APEX-SKIP',s['name'],p,'',s['rc']));continue
    lab=lookup(p)
    vendorish = '/vendor/' in p
    real = p.replace('/vendor/','/system/vendor/',1) if p.startswith('/vendor/') else p
    st='OK' if lab in trans else 'NO-DOMAIN'
    res.append((st,s['name'],p,f"{lab}->{trans.get(lab)} exists={ondisk(p)}",s['rc'].replace(OUT,'')))
for r in res:
    if r[0]!='OK' or '-v' in sys.argv: print(*r,sep=' | ')
print('total',len(res),'bad',sum(1 for r in res if r[0] not in('OK','APEX-SKIP','SECLABEL-OK')))
