:::writing{variant="document" id="73501"}
# BrightPath Learning – Reliability Assurance Capstone

## Project Overview

This project demonstrates a reliability assurance strategy for a fictional ML-powered tutoring recommendation service.

The project includes service-level objectives, error budget calculations, monitoring and alerting specifications, architecture tradeoff analysis, a local mock service, automated load testing, and a CI/CD quality gate.

## Local Mock Service

The Python Flask application simulates student profile retrieval, machine-learning inference, and end-to-end tutoring recommendations.

### Requirements

- Python 3
- Flask
- Visual Studio Code
- k6 (for subsequent load testing)

### Installation

Run the following command from the project root:

`python -m pip install -r mock/requirements.txt`

### Start the Service

`python mock/app.py`

The service runs at http://127.0.0.1:5000.

### API Endpoints

| Endpoint | Description |
|---|---|
| /health | Application health check |
| /profile | Student profile retrieval |
| /inference | Simulated ML inference |
| /recommendation | End-to-end recommendation |

### Fault Injection

The application supports configurable processing delays, random latency variation, and simulated error probabilities through environment variables.

These settings allow controlled demonstrations of passing and failing performance quality gates.

### Limitations

The application is a synthetic local mock. It does not deploy actual distributed microservices, execute a real machine-learning model, reproduce GPU saturation, or establish production capacity.

All student records and recommendations are fictional. Local performance testing demonstrates quality gate behavior rather than production SLO compliance.
:::Step 5.12 – Update your assurance plan
Add the following section immediately after Section 6 – Architecture Tradeoff and Performance Budget.

We will expand Section 7 when the automated load tests and CI/CD workflow are completed.
:::writing{variant="document" id="73502"}
## 7. Automated Performance Testing and Quality Gates

### 7.1 Local Testing Environment

A Python Flask mock service was developed to simulate the critical user journeys identified in the BrightPath Learning assurance plan.

The mock service provides endpoints for application health, student profile retrieval, model inference, and end-to-end tutoring recommendations.

Configurable artificial processing delays and error probabilities enable controlled fault injection. The baseline configuration is designed to operate within the proposed latency thresholds, while the failure configuration introduces excessive inference latency and simulated service errors.

### 7.2 Threats to Validity

The local mock does not execute a real machine-learning model or reproduce the full distributed production architecture. Consequently, its performance characteristics do not represent actual GPU processing, network communication, database contention, or production traffic patterns.

The Flask development server also differs from a production-grade deployment environment.

The testing environment is appropriate for demonstrating automated quality gate behavior and validating threshold enforcement. However, representative staging-environment testing and production monitoring are required before concluding that BrightPath Learning satisfies its reliability objectives.
:::