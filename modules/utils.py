import sys

from pathlib import Path


def resource_path(relative_path):

    # Running as a packaged executable
    if getattr(sys, "frozen", False):

        base_path = Path(sys._MEIPASS)

    # Running as normal Python source code
    else:

        base_path = Path(__file__).resolve().parent.parent

    return base_path / relative_path


def application_data_path():

    # Store writable files outside the executable bundle
    directory = (
        Path.home()
        / "GestureFlowAI"
    )

    directory.mkdir(
        parents=True,
        exist_ok=True
    )

    return directory