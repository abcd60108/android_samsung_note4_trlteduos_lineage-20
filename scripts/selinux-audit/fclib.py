import os
import re
OUT=os.environ.get('PRODUCT_OUT','out/target/product/trlteduos'); S=OUT+'/system'
FCS=[S+'/etc/selinux/plat_file_contexts',S+'/system_ext/etc/selinux/system_ext_file_contexts',S+'/vendor/etc/selinux/vendor_file_contexts']
SPECS=[]
for f in FCS:
  for l in open(f):
    t=l.split()
    if not t or t[0].startswith('#'): continue
    if len(t)==3: p,ft,c=t
    elif len(t)==2: p,c=t; ft=None
    else: continue
    meta=bool(re.search(r'[.^$?*+|\[({\\]',p))
    SPECS.append((meta,p,ft,c))
ORD=[x for x in SPECS if x[0]]+[x for x in SPECS if not x[0]]
CMP=[(re.compile('^'+p+'$'),ft,c) for m,p,ft,c in ORD]
def lookup(p,ftype=None):
  for rx,ft,c in reversed(CMP):
    if ft is not None and ftype is not None and ft!=ftype: continue
    if rx.match(p): return c.split(':')[2]
  return None
