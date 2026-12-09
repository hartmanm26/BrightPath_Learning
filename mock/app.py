
import os
import time
import random

from flask import Flask, jsonify

app = Flask(__name__)

# --------------------------------------------------
# Configurable synthetic performance settings
# --------------------------------------------------

PROFILE_DELAY_MS = int(
    os.getenv("PROFILE_DELAY_MS", "150")
)

INFERENCE_DELAY_MS = int(
    os.getenv("INFERENCE_DELAY_MS", "500")
)

RECOMMENDATION_OVERHEAD_MS = int(
    os.getenv("RECOMMENDATION_OVERHEAD_MS", "100")
)

JITTER_MS = int(
    os.getenv("JITTER_MS", "30")
)

PROFILE_ERROR_RATE = float(
    os.getenv("PROFILE_ERROR_RATE", "0.0")
)

INFERENCE_ERROR_RATE = float(
    os.getenv("INFERENCE_ERROR_RATE", "0.0")
)

RECOMMENDATION_ERROR_RATE = float(
    os.getenv("RECOMMENDATION_ERROR_RATE", "0.0")
)

# --------------------------------------------------
# Validate configuration
# --------------------------------------------------

for delay in (
    PROFILE_DELAY_MS,
    INFERENCE_DELAY_MS,
    RECOMMENDATION_OVERHEAD_MS,
    JITTER_MS
):
    if delay < 0:
        raise ValueError("Delays cannot be negative.")

for rate in (
    PROFILE_ERROR_RATE,
    INFERENCE_ERROR_RATE,
    RECOMMENDATION_ERROR_RATE
):
    if not 0 <= rate <= 1:
        raise ValueError(
            "Error rates must be between 0 and 1."
        )

# --------------------------------------------------
# Helper functions
# --------------------------------------------------

def simulate_delay(delay_ms):
    """Simulate processing time with random jitter."""
    jitter = random.uniform(0, JITTER_MS)
    time.sleep((delay_ms + jitter) / 1000)

def should_fail(error_rate):
    """Simulate a configurable probability of failure."""
    return random.random() < error_rate

def elapsed_ms(start):
    return round(
        (time.perf_counter() - start) * 1000, 2
    )

def get_profile():
    simulate_delay(PROFILE_DELAY_MS)

    if should_fail(PROFILE_ERROR_RATE):
        return None

    return {
        "student_id": "STU-1001",
        "subject": "Mathematics",
        "grade_level": 10,
        "learning_preference": "Visual"
    }

def run_inference():
    simulate_delay(INFERENCE_DELAY_MS)

    if should_fail(INFERENCE_ERROR_RATE):
        return None

    return {
        "recommended_subject": "Algebra",
        "tutoring_type": "One-on-one",
        "simulated_confidence": 0.92,
        "model": "brightpath-mock-v1"
    }

# --------------------------------------------------
# Health endpoint
# --------------------------------------------------

@app.route("/health", methods=["GET"])
def health():
    return jsonify({
        "status": "healthy",
        "service": "BrightPath Learning Mock",
        "environment": "local-test"
    }), 200

# --------------------------------------------------
# Student profile endpoint
# SLO-01 and SLO-02
# --------------------------------------------------

@app.route("/profile", methods=["GET"])
def profile():
    start = time.perf_counter()
    result = get_profile()

    if result is None:
        return jsonify({
            "status": "error",
            "message": "Profile service unavailable",
            "latency_ms": elapsed_ms(start)
        }), 503

    return jsonify({
        "status": "success",
        "profile": result,
        "latency_ms": elapsed_ms(start)
    }), 200

# --------------------------------------------------
# ML inference endpoint
# SLO-04
# --------------------------------------------------

@app.route("/inference", methods=["GET"])
def inference():
    start = time.perf_counter()
    result = run_inference()

    if result is None:
        return jsonify({
            "status": "error",
            "message": "Inference service unavailable",
            "latency_ms": elapsed_ms(start)
        }), 503

    return jsonify({
        "status": "success",
        "inference": result,
        "latency_ms": elapsed_ms(start)
    }), 200

# --------------------------------------------------
# End-to-end recommendation endpoint
# SLO-03 and SLO-05
# --------------------------------------------------

@app.route("/recommendation", methods=["GET"])
def recommendation():
    start = time.perf_counter()

    student = get_profile()

    if student is None:
        return jsonify({
            "status": "error",
            "message": "Profile retrieval failed",
            "latency_ms": elapsed_ms(start)
        }), 503

    result = run_inference()

    if result is None:
        return jsonify({
            "status": "error",
            "message": "Model inference failed",
            "latency_ms": elapsed_ms(start)
        }), 503

    simulate_delay(RECOMMENDATION_OVERHEAD_MS)

    if should_fail(RECOMMENDATION_ERROR_RATE):
        return jsonify({
            "status": "error",
            "message": "Recommendation processing failed",
            "latency_ms": elapsed_ms(start)
        }), 503

    return jsonify({
        "status": "success",
        "student_id": student["student_id"],
        "recommendation": result,
        "latency_ms": elapsed_ms(start)
    }), 200

# --------------------------------------------------
# Start local development server
# --------------------------------------------------

if __name__ == "__main__":
    print("Starting BrightPath Learning Mock Service")
    print(f"Profile delay: {PROFILE_DELAY_MS} ms")
    print(f"Inference delay: {INFERENCE_DELAY_MS} ms")
    print(
        f"Recommendation overhead: "
        f"{RECOMMENDATION_OVERHEAD_MS} ms"
    )
    print(f"Profile error rate: {PROFILE_ERROR_RATE}")
    print(f"Inference error rate: {INFERENCE_ERROR_RATE}")
    print(
        f"Recommendation error rate: "
        f"{RECOMMENDATION_ERROR_RATE}"
    )

    app.run(
        host="127.0.0.1",
        port=5000,
        threaded=True,
        debug=False
    )