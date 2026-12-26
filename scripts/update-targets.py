#!/usr/bin/env python3
"""Safely edit only the lab inventory, replacing it atomically."""
import argparse,datetime,json,os,re,tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
DEST=ROOT/'prometheus/targets.json'
INITIAL=ROOT/'docs/reference/targets-initial.json'
ALLOWED={f'backend-0{i}:8080' for i in (1,2,3)}
LABEL=re.compile(r'^[a-zA-Z_][a-zA-Z0-9_]*$')
def validate(groups):
 if not isinstance(groups,list): raise ValueError('root must be an array')
 seen=set()
 for g in groups:
  if not isinstance(g,dict) or set(g)!={'targets','labels'} or not isinstance(g['targets'],list) or not isinstance(g['labels'],dict):raise ValueError('invalid group structure')
  if not g['targets'] or not all(isinstance(t,str) and t in ALLOWED for t in g['targets']):raise ValueError('invalid lab target')
  if g['labels'].get('env')!='production':raise ValueError('env must be production')
  for k,v in g['labels'].items():
   if not isinstance(k,str) or not LABEL.fullmatch(k) or k.startswith('__') or not isinstance(v,str):raise ValueError('invalid label')
  for t in g['targets']:
   if t in seen:raise ValueError('duplicate target')
   seen.add(t)
 return groups
def publish(groups):
 validate(groups); tmp=None
 try:
  with tempfile.NamedTemporaryFile('w',encoding='utf-8',dir=DEST.parent,prefix='.targets-',suffix='.tmp',delete=False) as f:
   tmp=Path(f.name);json.dump(groups,f,indent=2);f.write('\n');f.flush();os.fsync(f.fileno())
  validate(json.loads(tmp.read_text()));os.chmod(tmp,0o644);os.replace(tmp,DEST);tmp=None
  fd=os.open(DEST.parent,os.O_RDONLY);os.fsync(fd);os.close(fd)
 finally:
  if tmp is not None:tmp.unlink(missing_ok=True)
 print(json.dumps({'updated_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'targets':groups}))
def main():
 p=argparse.ArgumentParser();sub=p.add_subparsers(dest='cmd',required=True)
 for name in ('add','remove'):
  x=sub.add_parser(name);x.add_argument('target',choices=sorted(ALLOWED))
 x=sub.add_parser('set-label');x.add_argument('target',choices=sorted(ALLOWED));x.add_argument('name');x.add_argument('value')
 sub.add_parser('list');sub.add_parser('restore-initial');a=p.parse_args()
 groups=validate(json.loads(DEST.read_text()))
 if a.cmd=='list':print(json.dumps(groups,indent=2));return
 if a.cmd=='restore-initial':publish(validate(json.loads(INITIAL.read_text())));return
 matches=[g for g in groups if a.target in g['targets']]
 if a.cmd=='add':
  if matches:raise ValueError('target already present')
  group=next((g for g in groups if g['labels']=={'env':'production'}),None)
  if group is None:groups.append({'targets':[a.target],'labels':{'env':'production'}})
  else:group['targets'].append(a.target)
 elif a.cmd=='remove':
  if not matches:raise ValueError('target not present')
  matches[0]['targets'].remove(a.target);groups=[g for g in groups if g['targets']]
 else:
  if not matches:raise ValueError('target not present')
  if not LABEL.fullmatch(a.name) or a.name.startswith('__') or a.name=='env':raise ValueError('invalid or protected label')
  g=matches[0];labels=dict(g['labels']);labels[a.name]=a.value;g['targets'].remove(a.target);groups=[g for g in groups if g['targets']];groups.append({'targets':[a.target],'labels':labels})
 publish(groups)
if __name__=='__main__':main()
