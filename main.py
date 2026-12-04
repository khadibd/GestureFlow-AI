import logging

from tkinter import messagebox

from modules.utils import application_data_path


APP_NAME = "GestureFlow AI"
VERSION = "1.0.0"


def configure_logging():

    log_directory = (
        application_data_path()
        / "logs"
    )

    log_directory.mkdir(
        parents=True,
        exist_ok=True
    )

    logging.basicConfig(
        filename=log_directory / "application.log",
        level=logging.INFO,
        format=(
            "%(asctime)s | "
            "%(levelname)s | "
            "%(message)s"
        ),
        encoding="utf-8"
    )


def main():

    configure_logging()

    logging.info(
        "%s v%s started",
        APP_NAME,
        VERSION
    )

    try:

        from ui.dashboard import Dashboard

        app = Dashboard()

        app.title(
            f"{APP_NAME} v{VERSION}"
        )

        app.mainloop()

    except Exception as error:

        logging.exception(
            "Application error"
        )

        messagebox.showerror(
            APP_NAME,
            str(error)
        )

    finally:

        logging.info(
            "Application closed"
        )


if __name__ == "__main__":

    main()