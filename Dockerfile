# ==================================================
# GestureFlow AI v1.0.0
# Hardened headless AI testing environment
# ==================================================

# Pinned Python base image
FROM python:3.14.10-slim@sha256:f57c4c23b985d95deea5bc5249e2f9c8a512b4cc9d5d3fd31900cbd2f5f0a604

# Image metadata
LABEL org.opencontainers.image.title="GestureFlow AI"
LABEL org.opencontainers.image.version="1.0.0"
LABEL org.opencontainers.image.description="Headless computer vision testing environment"

# Python runtime configuration
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    MPLBACKEND=Agg \
    MPLCONFIGDIR=/tmp/matplotlib

# Working directory
WORKDIR /app

# Install all Linux runtime dependencies
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
        libgl1 \
        libglib2.0-0 \
        libgomp1 \
        libportaudio2 \
        libsm6 \
        libxext6 \
        libxrender1 \
        libegl1 \
        libgles2 \
    && rm -rf /var/lib/apt/lists/*

# Install locked Python dependencies
COPY requirements-docker-lock.txt .

RUN python -m pip install \
    --only-binary=:all: \
    -r requirements-docker-lock.txt

# Validate Python dependencies
RUN python -m pip check

# Validate core AI imports
RUN python -c "import cv2; import mediapipe; import numpy; print('AI dependencies validated')"

# Create an unprivileged application user
RUN groupadd --gid 10001 gestureflow && \
    useradd \
        --uid 10001 \
        --gid 10001 \
        --create-home \
        --shell /usr/sbin/nologin \
        gestureflow

# Copy AI model
COPY hand_landmarker.task .

# Copy application modules
COPY modules/ ./modules/

# Copy automated tests
COPY tests/ ./tests/

# Run as non-root user
USER gestureflow

# Validate the application during image construction
RUN python -m pytest tests/ -q -p no:cacheprovider

# Default container execution
CMD ["python", "-m", "pytest", "tests/", "-v", "-p", "no:cacheprovider"]
