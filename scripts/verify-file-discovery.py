#!/usr/bin/env python3
"""Verify file SD against the isolated SS15 lab; no reload or restart in this window."""
import hashlib,json,os,subprocess,time,urllib.parse,urllib.request
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent;os.chdir(ROOT)
OUT=ROOT/'docs/evidence';OUT.mkdir(parents=True,exist_ok=True)
BASE='http://127.0.0.1:'+os.environ.get('PROMETHEUS_HOST_PORT','19094')
ENV=os.environ.copy();ENV.setdefault('DOCKER_HOST','unix:///run/user/1000/docker.sock')
A='backend-01:8080';B='backend-02:8080';C='backend-03:8080'
def call(args):return subprocess.check_output(args,env=ENV,text=True,timeout=60).strip()
def get(path,params=None):
 with urllib.request.urlopen(BASE+path+('?' + urllib.parse.urlencode(params) if params else ''),timeout=8) as r:return json.load(r)
def query(q,when=None):
 d={'query':q};
 if when is not None:d['time']=when
 return get('/api/v1/query',d)
def snapshot():return get('/api/v1/targets',{'state':'active'})
def micro(d):return [x for x in d['data']['activeTargets'] if x['labels'].get('job')=='microservices']
def observed(d):return {x['labels']['instance']:x for x in micro(d)}
def wait(pred,timeout=90):
 end=time.monotonic()+timeout
 while time.monotonic()<end:
  d=snapshot(); now=time.time()
  if pred(d):return d,now
  time.sleep(.5)
 raise TimeoutError('target condition not met')
def save(name,value): (OUT/name).write_text(json.dumps(value,indent=2)+'\n')
def identity():
 raw=json.loads(call(['docker','inspect','rikkei-ss15-bai04-prometheus']))[0]
 with urllib.request.urlopen(BASE+'/metrics',timeout=8) as r:lines=r.read().decode().splitlines()
 def metric(name):
  found=[float(x.split()[-1]) for x in lines if x.startswith(name+' ')]
  if len(found)!=1:raise RuntimeError('metric unavailable: '+name)
  return found[0]
 mounts=[m['Name'] for m in raw['Mounts'] if m.get('Destination')=='/prometheus']
 return {'container_id':raw['Id'],'container_started_at':raw['State']['StartedAt'],'process_start_time_seconds':metric('process_start_time_seconds'),'reload_timestamp_seconds':metric('prometheus_config_last_reload_success_timestamp_seconds'),'reload_success':metric('prometheus_config_last_reload_successful'),'config_sha256':hashlib.sha256((ROOT/'prometheus/prometheus.yml').read_bytes()).hexdigest(),'volume':mounts}
def update(*args):
 before=time.time();r=json.loads(call(['python3','scripts/update-targets.py',*args]));return {'before_update_unix':before,'after_update_unix':time.time(),'update':r}
def exact(d,expected):return set(observed(d))==set(expected)
def healthy(d,expected):
 o=observed(d);return set(o)==set(expected) and all(x['health']=='up' and x['labels'].get('env')=='production' for x in o.values())
def endpoint(container):
 return call(['docker','exec',container,'node','-e','fetch("http://127.0.0.1:8080/metrics").then(async r=>{if(!r.ok)process.exit(1);console.log(await r.text())})'])
assert 'file_sd_configs' in get('/api/v1/status/config')['data']['yaml']
initial,initial_time=wait(lambda d:healthy(d,[A,B]));save('initial-file-discovery-targets.json',initial)
for t in micro(initial):
 assert t['discoveredLabels'].get('__meta_filepath')=='/etc/prometheus/targets.json' and t['discoveredLabels'].get('__address__') in [A,B]
ids=identity();assert ids['reload_success']==1 and ids['volume'];save('initial-prometheus-identity.json',ids)
initial_query=query('backend_info{job="microservices",env="production"}');assert len(initial_query['data']['result'])==2
history_before=time.time();assert query(f'up{{job="microservices",instance="{B}"}}')['data']['result']
print('Initial file SD: two healthy production targets',flush=True)
backend_started=False
try:
 call(['docker','compose','-p','rikkei-ss15-bai04','--profile','extra','up','-d','--no-deps','backend-03'])
 backend_started=True
 container=call(['docker','inspect','rikkei-ss15-bai04-backend-03','--format','{{.State.Running}}']);assert container=='true'
 deadline=time.monotonic()+30
 while True:
  try:
   metrics=endpoint('rikkei-ss15-bai04-backend-03');assert 'backend_info{service="backend-03"} 1' in metrics;break
  except (subprocess.CalledProcessError,AssertionError):
   if time.monotonic()>=deadline:raise
   time.sleep(1)
 prior=snapshot();assert healthy(prior,[A,B]) and C not in observed(prior)
 save('third-backend-before-discovery.json',{'running':True,'metrics':metrics,'targets':prior})
 add=update('add',C);detected,dt=wait(lambda d:exact(d,[A,B,C]));up,ut=wait(lambda d:healthy(d,[A,B,C]));
 info=query('backend_info{job="microservices",env="production",service="backend-03"}');assert info['data']['result']
 addition={'update':add,'first_discovered_unix':dt,'first_up_unix':ut,'detection_latency_seconds':dt-add['after_update_unix'],'first_up_latency_seconds':ut-add['after_update_unix'],'targets_on_discovery':detected,'targets_when_up':up,'backend_info_query':info}
 save('target-addition-results.json',addition);print('Added third target:',addition['detection_latency_seconds'],'s discovery,',addition['first_up_latency_seconds'],'s to UP',flush=True)
 removed=update('remove',B);after,rt=wait(lambda d:healthy(d,[A,C]));assert 'backend_info{service="backend-02"} 1' in endpoint('rikkei-ss15-bai04-backend-02')
 hist=query(f'up{{job="microservices",instance="{B}"}}',history_before);assert hist['data']['result'] and hist['data']['result'][0]['value'][1]=='1'
 save('target-removal-results.json',{'update':removed,'observed_unix':rt,'removal_latency_seconds':rt-removed['after_update_unix'],'removed_backend_still_running':True,'targets':after})
 save('historical-sample-verification.json',{'evaluation_time_unix':history_before,'query_result':hist,'meaning':'historical sample retained after active target removal'})
 print('Removed second target while backend stayed running; history retained',flush=True)
 label=update('set-label',C,'region','lab');labeled,lt=wait(lambda d:healthy(d,[A,C]) and observed(d)[C]['labels'].get('region')=='lab' and 'region' not in observed(d)[A]['labels'])
 deadline=time.monotonic()+60
 while time.monotonic()<deadline:
  qr=query('up{job="microservices",env="production",region="lab"}')
  if qr['data']['result'] and qr['data']['result'][0]['value'][1]=='1':break
  time.sleep(1)
 else:raise TimeoutError('labeled series did not become available')
 save('target-label-update-results.json',{'update':label,'observed_unix':lt,'targets':labeled,'query_result':qr});print('Region label reconciled and queried',flush=True)
 restored=update('restore-initial');final,ft=wait(lambda d:healthy(d,[A,B]));save('final-file-discovery-targets.json',final)
 fin=identity();save('final-prometheus-identity.json',fin)
 assert ids==fin,('Prometheus identity or reload changed',ids,fin)
 check={'before':ids,'after':fin,'identities_equal':True,'main_config_reload_during_window':False,'prometheus_restart_during_window':False,'restored_update':restored,'final_observed_unix':ft}
 save('no-reload-no-restart-verification.json',check)
 save('discovery-latency-measurements.json',{'add_discovery_seconds':addition['detection_latency_seconds'],'add_first_up_seconds':addition['first_up_latency_seconds'],'remove_seconds':rt-removed['after_update_unix'],'poll_interval_seconds':0.5})
 call(['docker','compose','-p','rikkei-ss15-bai04','--profile','extra','stop','backend-03'])
 backend_started=False
 (OUT/'verification-summary.txt').write_text('Initial targets: 2 healthy, env=production\nThird backend running but initially undiscovered: verified\nAddition: 3 healthy; discovery %.3fs; first UP %.3fs\nRemoval: 2 healthy; removed backend still running; historical sample retained\nLabel update: region=lab on backend-03 only; query succeeded\nFinal restored targets: 2 healthy\nContainer, process start, volume, configuration checksum and reload timestamp: unchanged\nPrometheus reloads or restarts during dynamic window: 0\nOverall dynamic verification: PASS\n' % (addition['detection_latency_seconds'],addition['first_up_latency_seconds']))
 print((OUT/'verification-summary.txt').read_text(),flush=True)
except BaseException:
 try:
  call(['python3','scripts/update-targets.py','restore-initial'])
  if backend_started:call(['docker','compose','-p','rikkei-ss15-bai04','--profile','extra','stop','backend-03'])
 finally:raise
