import pytest

from modules.gesture_recognizer import GestureRecognizer

@pytest.fixture
def recognizer():

    return GestureRecognizer()

def test_distance(recognizer):

    result = recognizer.calculate_distance(
        (0, 0),
        (3, 4)
    )

    assert result == pytest.approx(5.0)

def test_straight_finger_angle(recognizer):

    angle = recognizer.calculate_angle(
        (0, 0),
        (0, 1),
        (0, 2)
    )

    assert angle == pytest.approx(180.0)

def test_right_angle(recognizer):

    angle = recognizer.calculate_angle(
        (0, 0),
        (0, 1),
        (1, 1)
    )

    assert angle == pytest.approx(90.0)

def test_folded_finger_angle(recognizer):

    angle = recognizer.calculate_angle(
        (0, 0),
        (0, 1),
        (0, 0)
    )

    assert angle == pytest.approx(0.0)

def test_invalid_angle(recognizer):

    angle = recognizer.calculate_angle(
        (0, 0),
        (0, 0),
        (1, 1)
    )

    assert angle == 0.0

def test_rotated_straight_finger(recognizer):

    angle = recognizer.calculate_angle(
        (0, 0),
        (1, 1),
        (2, 2)
    )

    assert angle == pytest.approx(180.0)

def test_pinch_hysteresis(recognizer):

    hand = [
        [i, 0, 0]
        for i in range(21)
    ]

    # Palm width = 100 pixels
    hand[5] = [5, 0, 0]
    hand[17] = [17, 100, 0]

    hand[4] = [4, 0, 0]

    # Pinch ratio = 0.20
    hand[8] = [8, 20, 0]

    state, ratio = recognizer.detect_pinch(hand)

    assert state is True
    assert ratio == pytest.approx(0.20)

    # Between activation and release thresholds
    hand[8] = [8, 40, 0]

    state, ratio = recognizer.detect_pinch(hand)

    assert state is True

    # Release threshold exceeded
    hand[8] = [8, 60, 0]

    state, ratio = recognizer.detect_pinch(hand)

    assert state is False