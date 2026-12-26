#!/usr/bin/env bash
# Full static-to-file-SD experiment on the isolated SS15 project only.
set -Eeuo pipefail
cd "$(dirname "$0")/.."
export DOCKER_HOST="${DOCKER_HOST:-unix:///run/user/1000/docker.sock}"
base="http://127.0.0.1:${PROMETHEUS_HOST_PORT:-19094}"
project=rikkei-ss15-bai04
final=$(mktemp)
cp prometheus/prometheus.yml "$final"
python3 -c 'from pathlib import Path;s=Path("prometheus/prometheus.yml").read_text();assert "file_sd_configs:" in s'
needs_restore=0
cleanup() {
 rc=$?; trap - EXIT INT TERM; set +e
 if (( needs_restore )); then cp "$final" prometheus/prometheus.yml; curl -fsS -X POST "$base/-/reload" >/dev/null 2>&1 || true; fi
 python3 scripts/update-targets.py restore-initial >/dev/null 2>&1 || true
 rm -f "$final"
 exit "$rc"
}
trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM
docker compose -p "$project" config -q
python3 -m json.tool prometheus/targets.json >/dev/null
python3 scripts/update-targets.py list
docker compose -p "$project" up -d
for ((n=0;n<45;n++)); do curl -fsS "$base/-/ready" >/dev/null 2>&1 && break; sleep 1; done
curl -fsS "$base/-/ready" >/dev/null
# These configuration activations precede the no-reload acceptance window.
needs_restore=1
cp prometheus/baseline/prometheus.yml prometheus/prometheus.yml
docker exec rikkei-ss15-bai04-prometheus promtool check config /etc/prometheus/prometheus.yml
curl -fsS -X POST "$base/-/reload" >/dev/null
python3 - <<'PY'
import json,time,urllib.request
from pathlib import Path
for _ in range(120):
 with urllib.request.urlopen('http://127.0.0.1:'+__import__('os').environ.get('PROMETHEUS_HOST_PORT','19094')+'/api/v1/targets?state=active',timeout=5) as r:d=json.load(r)
 x=[t for t in d['data']['activeTargets'] if t['labels'].get('job')=='microservices']
 if len(x)==2 and all(t['health']=='up' for t in x):Path('docs/evidence/static-baseline-targets.json').write_text(json.dumps(d,indent=2)+'\n');break
 time.sleep(0.5)
else:raise TimeoutError('static baseline targets not healthy')
PY
cp "$final" prometheus/prometheus.yml
docker exec rikkei-ss15-bai04-prometheus promtool check config /etc/prometheus/prometheus.yml
curl -fsS -X POST "$base/-/reload" >/dev/null
needs_restore=0
python3 scripts/verify-file-discovery.py
