from modules.gesture_stabilizer import GestureStabilizer

def test_initial_state():

    stabilizer = GestureStabilizer(
        required_frames=3
    )

    assert stabilizer.stable_mode == "IDLE"

def test_gesture_confirmation():

    stabilizer = GestureStabilizer(
        required_frames=3
    )

    assert stabilizer.update("MOVE") == "IDLE"

    assert stabilizer.update("MOVE") == "IDLE"

    assert stabilizer.update("MOVE") == "MOVE"

def test_temporary_noise():

    stabilizer = GestureStabilizer(
        required_frames=3
    )

    for _ in range(3):

        stabilizer.update("SCROLL")

    assert stabilizer.update("IDLE") == "SCROLL"

    assert stabilizer.update("SCROLL") == "SCROLL"

def test_gesture_transition():

    stabilizer = GestureStabilizer(
        required_frames=3
    )

    for _ in range(3):

        stabilizer.update("MOVE")

    for _ in range(3):

        stabilizer.update("SCROLL")

    assert stabilizer.stable_mode == "SCROLL"

def test_reset():

    stabilizer = GestureStabilizer(
        required_frames=3
    )

    for _ in range(3):

        stabilizer.update("MOVE")

    stabilizer.reset()

    assert stabilizer.stable_mode == "IDLE"

    assert stabilizer.counter == 0