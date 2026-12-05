# ============================================================
# GestureFlow AI
# Multi-stage headless computer vision environment
# ============================================================

# ============================================================
# STAGE 1: Python dependency builder
# ============================================================

FROM python:3.14.10-slim@sha256:f57c4c23b985d95deea5bc5249e2f9c8a512b4cc9d5d3fd31900cbd2f5f0a604 AS builder

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /build

# Upgrade the package installer
RUN python -m pip install \
    --no-cache-dir \
    --only-binary=:all: \
    --no-deps \
    --upgrade pip==26.3

# Install locked Python dependencies
COPY requirements-docker-lock.txt .

RUN python -m pip install \
    --no-cache-dir \
    --only-binary=:all: \
    -r requirements-docker-lock.txt

# Validate dependency consistency
RUN python -m pip check

# Remove package installation tools
RUN python -m pip uninstall -y pip && \
    python -c "import ensurepip; import shutil; from pathlib import Path; shutil.rmtree(Path(ensurepip.__file__).parent)"

# Verify removal
RUN python -c "import importlib.util; assert importlib.util.find_spec('pip') is None; assert importlib.util.find_spec('ensurepip') is None; print('Clean Python runtime prepared')"


# ============================================================
# STAGE 2: Independent runtime
# ============================================================

FROM debian:trixie-slim@sha256:8aa5a7bf5a1955bddbe7d74fcdd0b91ab30e74362a8b73af672b0481b35b44a0 AS runtime

LABEL org.opencontainers.image.title="GestureFlow AI"
LABEL org.opencontainers.image.version="1.0.0"
LABEL org.opencontainers.image.description="Hardened headless computer vision testing environment"

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    MPLBACKEND=Agg \
    MPLCONFIGDIR=/tmp/gestureflow-matplotlib \
    PATH="/usr/local/bin:${PATH}"

# Install required native runtime dependencies
RUN apt-get update && \
    apt-get upgrade -y --no-install-recommends && \
    apt-get install -y --no-install-recommends \
        ca-certificates \
        netbase \
        tzdata \
        libbz2-1.0 \
        libc6 \
        libdb5.3t64 \
        libexpat1 \
        libffi8 \
        libgdbm6t64 \
        liblzma5 \
        libncursesw6 \
        libreadline8t64 \
        libsqlite3-0 \
        libssl3t64 \
        libtinfo6 \
        libuuid1 \
        libzstd1 \
        zlib1g \
        libgl1 \
        libegl1 \
        libgles2 \
        libglib2.0-0t64 \
        libgomp1 \
        libportaudio2 \
        libsm6 \
        libxext6 \
        libxrender1 \
    && rm -rf /var/lib/apt/lists/*

# Copy the cleaned Python installation
COPY --from=builder /usr/local/bin/ /usr/local/bin/
COPY --from=builder /usr/local/lib/ /usr/local/lib/

# Refresh the dynamic linker cache
RUN ldconfig

# Validate Python
RUN python --version

# Verify package installers are absent
RUN python -c "import importlib.util; assert importlib.util.find_spec('pip') is None; assert importlib.util.find_spec('ensurepip') is None"

# Create non-root runtime user
RUN groupadd --gid 10001 gestureflow && \
    useradd \
        --uid 10001 \
        --gid 10001 \
        --create-home \
        --shell /usr/sbin/nologin \
        gestureflow

WORKDIR /app

# Copy application components
COPY hand_landmarker.task .
COPY modules/ ./modules/
COPY tests/ ./tests/

# Run all application validation as non-root
USER gestureflow

# Validate standard library native extensions
RUN python -c "import ssl, sqlite3, bz2, lzma, ctypes, readline, dbm.gnu, zlib, pyexpat; print('Python native extensions validated')"

# Validate AI dependencies
RUN python -c "import cv2; import mediapipe; import numpy; import matplotlib; import pytest; print('AI runtime validated')"

# Execute automated regression tests
RUN python -m pytest tests/ -q -p no:cacheprovider

# Default container execution
CMD ["python", "-m", "pytest", "tests/", "-v", "-p", "no:cacheprovider"]