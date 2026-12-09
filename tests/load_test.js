
import http from 'k6/http';
import { check } from 'k6';
import { Rate, Trend } from 'k6/metrics';

// --------------------------------------------------
// Configuration
// --------------------------------------------------

const BASE_URL =
    __ENV.BASE_URL || 'http://127.0.0.1:5000';

const DURATION = __ENV.TEST_DURATION || '60s';

// --------------------------------------------------
// Custom SLI metrics
// --------------------------------------------------

const profileSuccess = new Rate('profile_success');
const profileTimely = new Rate('profile_timely');
const profileLatency = new Trend('profile_latency', true);

const inferenceSuccess = new Rate('inference_success');
const inferenceTimely = new Rate('inference_timely');
const inferenceLatency = new Trend('inference_latency', true);

const recommendationSuccess =
    new Rate('recommendation_success');

const recommendationTimely =
    new Rate('recommendation_timely');

const recommendationLatency =
    new Trend('recommendation_latency', true);

// --------------------------------------------------
// Load scenarios and quality gate thresholds
// --------------------------------------------------

export const options = {

    
scenarios: {

    profile_traffic: {
        executor: 'constant-arrival-rate',
        exec: 'testProfile',
        rate: 20,
        timeUnit: '1s',
        duration: DURATION,
        preAllocatedVUs: 40,
        maxVUs: 80,
    },

    inference_traffic: {
        executor: 'constant-arrival-rate',
        exec: 'testInference',
        rate: 10,
        timeUnit: '1s',
        duration: DURATION,
        preAllocatedVUs: 30,
        maxVUs: 80,
    },

    recommendation_traffic: {
        executor: 'constant-arrival-rate',
        exec: 'testRecommendation',
        rate: 20,
        timeUnit: '1s',
        duration: DURATION,
        preAllocatedVUs: 60,
        maxVUs: 120,
    },
},

    thresholds: {

        // TC-01: SLO-01 Profile availability
        profile_success: ['rate>=0.999'],

        // TC-02: SLO-02 Profile latency
        profile_latency: ['p(95)<=300'],
        profile_timely: ['rate>=0.95'],

        // TC-03: SLO-03 Recommendation availability
        recommendation_success: ['rate>=0.999'],

        // TC-04: SLO-04 ML inference latency
        inference_latency: ['p(95)<=800'],
        inference_timely: ['rate>=0.95'],

        // TC-05: SLO-05 End-to-end latency
        recommendation_latency: ['p(95)<=1200'],
        recommendation_timely: ['rate>=0.95'],

        // TC-06: Test workload validity
        dropped_iterations: ['count==0'],
    },

    summaryTrendStats: [
        'avg',
        'min',
        'med',
        'max',
        'p(90)',
        'p(95)',
        'p(99)',
    ],
};

// --------------------------------------------------
// Verify mock availability before testing
// --------------------------------------------------

export function setup() {

    const response = http.get(`${BASE_URL}/health`);

    if (response.status !== 200) {
        throw new Error(
            'BrightPath mock service is unavailable.'
        );
    }

    console.log('BrightPath mock health check passed.');
}

// --------------------------------------------------
// Safely parse JSON response
// --------------------------------------------------

function parseResponse(response) {
    try {
        return response.json();
    } catch (error) {
        return null;
    }
}

// --------------------------------------------------
// TC-01 and TC-02: Student profile
// --------------------------------------------------

export function testProfile() {

    const response = http.get(
        `${BASE_URL}/profile`,
        {
            timeout: '5s',
            tags: { endpoint: 'profile' },
        }
    );

    const body = parseResponse(response);

    const success =
        response.status === 200 &&
        body !== null &&
        body.status === 'success' &&
        typeof body.profile?.student_id === 'string' &&
        typeof body.profile?.subject === 'string';

    const duration = response.timings.duration;

    profileSuccess.add(success);
    profileLatency.add(duration);

    profileTimely.add(
        success && duration <= 300
    );

    check(response, {
        'profile response is valid': () => success,
        'profile completes within 300 ms':
            () => success && duration <= 300,
    });
}

// --------------------------------------------------
// TC-04: ML inference
// --------------------------------------------------

export function testInference() {

    const response = http.get(
        `${BASE_URL}/inference`,
        {
            timeout: '5s',
            tags: { endpoint: 'inference' },
        }
    );

    const body = parseResponse(response);

    const success =
        response.status === 200 &&
        body !== null &&
        body.status === 'success' &&
        typeof body.inference?.recommended_subject
            === 'string' &&
        typeof body.inference?.tutoring_type
            === 'string';

    const duration = response.timings.duration;

    inferenceSuccess.add(success);
    inferenceLatency.add(duration);

    inferenceTimely.add(
        success && duration <= 800
    );

    check(response, {
        'inference response is valid': () => success,
        'inference completes within 800 ms':
            () => success && duration <= 800,
    });
}

// --------------------------------------------------
// TC-03 and TC-05: End-to-end recommendation
// --------------------------------------------------

export function testRecommendation() {

    const response = http.get(
        `${BASE_URL}/recommendation`,
        {
            timeout: '5s',
            tags: { endpoint: 'recommendation' },
        }
    );

    const body = parseResponse(response);

    const success =
        response.status === 200 &&
        body !== null &&
        body.status === 'success' &&
        typeof body.student_id === 'string' &&
        typeof body.recommendation?.recommended_subject
            === 'string' &&
        typeof body.recommendation?.tutoring_type
            === 'string';

    const duration = response.timings.duration;

    recommendationSuccess.add(success);
    recommendationLatency.add(duration);

    recommendationTimely.add(
        success && duration <= 1200
    );

    check(response, {
        'recommendation response is valid':
            () => success,
        'recommendation completes within 1200 ms':
            () => success && duration <= 1200,
    });
}
