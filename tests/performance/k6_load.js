import http from 'k6/http';
import { check, sleep } from 'k6';

export const options = {
    vus: 10,              // Reduced for local validation
    duration: '10s', 
    thresholds: {
        http_req_duration: ['p(95)<2000'], // P95 latency < 2s
        http_req_failed: ['rate<0.01'],   // Error rate < 1%
    },
};

const BASE_URL = 'http://localhost:8000/chat';
const API_KEY = 'sk-sentinelx-dev-123456';

export default function () {
    const payload = JSON.stringify({
        query: "Explain AI control planes in simple terms"
    });

    const params = {
        headers: {
            'Content-Type': 'application/json',
            'x-api-key': API_KEY,
        },
    };

    const res = http.post(BASE_URL, payload, params);

    check(res, {
        'status is 200': (r) => r.status === 200,
        'has response': (r) => r.json('response') !== undefined,
        'has trace': (r) => r.json('trace') !== undefined,
    });

    sleep(1);
}
