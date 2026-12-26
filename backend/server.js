"use strict";
// Adapted from committed SS15 exercise 02 educational backend.
const http = require("http");
const service = process.env.SERVICE_NAME;
if (!/^backend-0[123]$/.test(service || "")) throw new Error("invalid service identity");
let requests = 0; const start = Date.now();
http.createServer((req, res) => {
  if (req.url !== "/metrics") { res.writeHead(404); res.end("not found\n"); return; }
  requests++;
  const body = `# HELP backend_info Synthetic lab service identity.\n# TYPE backend_info gauge\nbackend_info{service="${service}"} 1\n# HELP backend_metrics_requests_total Metrics requests served.\n# TYPE backend_metrics_requests_total counter\nbackend_metrics_requests_total ${requests}\n# HELP backend_uptime_seconds Process uptime in seconds.\n# TYPE backend_uptime_seconds gauge\nbackend_uptime_seconds ${(Date.now()-start)/1000}\n`;
  res.writeHead(200,{"Content-Type":"text/plain; version=0.0.4; charset=utf-8"}); res.end(body);
}).listen(8080,"0.0.0.0");
