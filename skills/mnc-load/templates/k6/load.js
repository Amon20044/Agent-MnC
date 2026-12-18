// k6 load test template for Agent MNC (mnc-load).
// Run: k6 run -e BASE_URL=http://localhost:8080 load.js --summary-export .mnc/evidence/k6-summary.json
// Only against systems you own or are allowed to test. Set the thresholds from your SLOs.
import http from 'k6/http';
import { check, sleep } from 'k6';

const BASE_URL = __ENV.BASE_URL || 'http://localhost:8080';
const PROFILE = __ENV.PROFILE || 'load'; // smoke | load | stress | soak

const profiles = {
  smoke: [{ duration: '1m', target: 3 }],
  load: [
    { duration: '2m', target: 50 },
    { duration: '5m', target: 50 },
    { duration: '1m', target: 0 },
  ],
  stress: [
    { duration: '2m', target: 50 },
    { duration: '3m', target: 150 },
    { duration: '3m', target: 300 },
    { duration: '1m', target: 0 },
  ],
  soak: [
    { duration: '5m', target: 50 },
    { duration: '60m', target: 50 },
    { duration: '2m', target: 0 },
  ],
};

export const options = {
  stages: profiles[PROFILE],
  thresholds: {
    http_req_failed: ['rate<0.01'],          // under 1% errors
    http_req_duration: ['p(95)<300', 'p(99)<800'], // milliseconds
    checks: ['rate>0.99'],
  },
};

export default function () {
  const res = http.get(`${BASE_URL}/health`);
  check(res, {
    'status is 200': (r) => r.status === 200,
  });
  // Replace with your main journeys, for example:
  // http.post(`${BASE_URL}/api/orders`, JSON.stringify({ sku: 'A1', qty: 1 }), { headers: { 'Content-Type': 'application/json', 'Idempotency-Key': `${__VU}-${__ITER}` } });
  sleep(1);
}
