"""
Integration tests for the GestureFlow AI inference runtime.

These tests validate MediaPipe model loading and CPU
inference without requiring a physical webcam or GPU.
"""

from pathlib import Path

import mediapipe as mp
import numpy as np
import pytest

from mediapipe.tasks import python
from mediapipe.tasks.python import vision


MODEL_PATH = (
    Path(__file__).resolve().parents[1]
    / "hand_landmarker.task"
)


@pytest.fixture(scope="module")
def detector():
    """Initialize and release the MediaPipe detector."""

    assert MODEL_PATH.is_file(), (
        f"Model not found: {MODEL_PATH}"
    )

    options = vision.HandLandmarkerOptions(
        base_options=python.BaseOptions(
            model_asset_path=str(MODEL_PATH),
            delegate=python.BaseOptions.Delegate.CPU,
        ),
        running_mode=vision.RunningMode.IMAGE,
        num_hands=1,
    )

    with vision.HandLandmarker.create_from_options(
        options
    ) as landmarker:
        yield landmarker


def test_model_file_exists():
    """Verify that the model artifact is available."""

    assert MODEL_PATH.is_file()
    assert MODEL_PATH.stat().st_size > 0


def test_model_initialization(detector):
    """Verify native runtime and model initialization."""

    assert detector is not None


@pytest.mark.parametrize(
    "height,width",
    [
        (240, 320),
        (480, 640),
        (720, 1280),
    ],
)
def test_inference_on_blank_image(
    detector,
    height,
    width,
):
    """Validate inference at different resolutions."""

    image = np.zeros(
        (height, width, 3),
        dtype=np.uint8,
    )

    mp_image = mp.Image(
        image_format=mp.ImageFormat.SRGB,
        data=image,
    )

    result = detector.detect(mp_image)

    assert result is not None
    assert len(result.hand_landmarks) == 0
    assert len(result.hand_world_landmarks) == 0
    assert len(result.handedness) == 0


def test_repeated_inference(detector):
    """Verify that the detector supports repeated calls."""

    image = np.zeros(
        (480, 640, 3),
        dtype=np.uint8,
    )

    mp_image = mp.Image(
        image_format=mp.ImageFormat.SRGB,
        data=image,
    )

    for _ in range(5):
        result = detector.detect(mp_image)

        assert result is not None
        assert len(result.hand_landmarks) == 0
