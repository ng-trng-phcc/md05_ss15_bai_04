#!/usr/bin/env bash
# Display recorded actual outputs; user selects terminal-only regions.
set -euo pipefail
cd "$(dirname "$0")/.."
out=homework/session_15/exercise_04; mkdir -p "$out"
command -v grim >/dev/null; command -v slurp >/dev/null
capture() { local f="$1" g; printf '\nPress Enter and select only the terminal output for %s (exclude desktop bar).\n' "$f"; read -r; g=$(slurp); [[ -n "$g" ]]; grim -g "$g" "$out/$f"; }
clear; printf 'Original coursework static config:\n\n'; cat docs/legacy/prometheus.yml
capture 01_original_static_target_configuration.png
clear; printf 'Final executable Prometheus configuration:\n\n'; cat prometheus/prometheus.yml
capture 02_file_sd_prometheus_configuration.png
clear; printf 'Restored actual lab inventory:\n\n'; cat prometheus/targets.json
capture 03_targets_json_production_labels.png
clear; cat docs/evidence/prometheus-config-validation.txt
capture 04_prometheus_configuration_validation.png
clear
python3 - <<'PY'
import json
x=json.load(open('docs/evidence/initial-file-discovery-targets.json'))
for t in x['data']['activeTargets']:
 if t['labels'].get('job')=='microservices':print(t['labels'],'health:',t['health'])
PY
capture 05_initial_two_discovered_targets.png
clear
python3 - <<'PY'
import json
x=json.load(open('docs/evidence/initial-file-discovery-targets.json'))
for t in x['data']['activeTargets']:
 if t['labels'].get('job')=='microservices':print('Discovered labels:',t['discoveredLabels'],'\nFinal labels:',t['labels'],'\n')
PY
capture 06_prometheus_service_discovery_metadata.png
clear
python3 - <<'PY'
import json
x=json.load(open('docs/evidence/third-backend-before-discovery.json'));print('Backend-03 running:',x['running']);print('Actual endpoint response:\n',x['metrics']);print('Microservices before adding backend-03:',[(t['labels']['instance'],t['health']) for t in x['targets']['data']['activeTargets'] if t['labels'].get('job')=='microservices'])
PY
capture 07_third_backend_started.png
clear
python3 - <<'PY'
import json
x=json.load(open('docs/evidence/target-addition-results.json'));print('Actual atomic update result:');print(json.dumps(x['update'],indent=2))
PY
capture 08_targets_json_dynamic_addition.png
clear
python3 - <<'PY'
import json
x=json.load(open('docs/evidence/target-addition-results.json'));print('Actual discovery:',x['first_discovered_unix'],'; first UP:',x['first_up_unix']);print('Observed discovery latency:',x['detection_latency_seconds'],'seconds; first UP latency:',x['first_up_latency_seconds'],'seconds');print('Targets when discovered:',[(t['labels']['instance'],t['health']) for t in x['targets_on_discovery']['data']['activeTargets'] if t['labels'].get('job')=='microservices'])
PY
capture 09_third_target_automatically_discovered.png
clear
python3 - <<'PY'
import json
x=json.load(open('docs/evidence/target-addition-results.json'));print('Actual targets after addition:')
for t in x['targets_when_up']['data']['activeTargets']:
 if t['labels'].get('job')=='microservices':print(t['labels'],'health:',t['health'])
PY
capture 10_three_healthy_microservices_targets.png
clear
python3 - <<'PY'
import json
x=json.load(open('docs/evidence/target-removal-results.json'));print('Removed backend still running:',x['removed_backend_still_running']);print('Removal observation latency:',x['removal_latency_seconds']);print('Active targets:',[(t['labels']['instance'],t['health']) for t in x['targets']['data']['activeTargets'] if t['labels'].get('job')=='microservices'])
PY
capture 11_target_removed_automatically.png
clear
python3 - <<'PY'
import json
x=json.load(open('docs/evidence/target-label-update-results.json'));print('Actual target labels:')
for t in x['targets']['data']['activeTargets']:
 if t['labels'].get('job')=='microservices':print(t['labels'])
print('PromQL result:',json.dumps(x['query_result']))
PY
capture 12_dynamic_target_label_update.png
clear
python3 - <<'PY'
import json
x=json.load(open('docs/evidence/no-reload-no-restart-verification.json'))
for k in ('before','after'): print(k,':',x[k]['container_id'],x[k]['container_started_at'],'process start:',x[k]['process_start_time_seconds'],'volume:',x[k]['volume'])
PY
capture 13_prometheus_process_unchanged.png
clear
python3 - <<'PY'
import json
x=json.load(open('docs/evidence/no-reload-no-restart-verification.json'))
for k in ('before','after'):print(k,'config SHA-256:',x[k]['config_sha256'],'reload timestamp:',x[k]['reload_timestamp_seconds'])
print('Actual identity comparison:',x['identities_equal'])
PY
capture 14_no_configuration_reload_verified.png
clear; cat docs/evidence/verification-summary.txt
capture 15_service_discovery_verification_passed.png
sha256sum "$out"/*.png > "$out/SHA256SUMS"
printf '\nAll selected terminal evidence saved.\n'
