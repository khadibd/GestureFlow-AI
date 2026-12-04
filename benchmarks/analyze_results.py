import pandas as pd
import matplotlib.pyplot as plt

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent

REPORTS_DIRECTORY = (
    Path.home()
    / "GestureFlowAI"
    / "reports"
)

def load_latest_benchmark():

    files = list(
        REPORTS_DIRECTORY.glob("benchmark_*.csv")
    )

    if not files:

        raise FileNotFoundError(
            "No benchmark CSV files found."
        )

    latest_file = max(
        files,
        key=lambda file: file.stat().st_mtime
    )

    print(f"Analyzing: {latest_file.name}")

    return pd.read_csv(latest_file)

def calculate_metrics(df):

    intervals = df["frame_interval_ms"].dropna()

    average_fps = (
        1000 / intervals.mean()
        if not intervals.empty else 0
    )

    print("\n===== PERFORMANCE SUMMARY =====")

    print(f"Total frames: {len(df)}")

    print(f"Average FPS: {average_fps:.2f}")

    print(
        f"Average processing latency: "
        f"{df['processing_ms'].mean():.2f} ms"
    )

    print(
        f"P95 latency: "
        f"{df['processing_ms'].quantile(0.95):.2f} ms"
    )

    print(
        f"Average detection time: "
        f"{df['detection_ms'].mean():.2f} ms"
    )

    print(
        f"Average process CPU: "
        f"{df['cpu_percent'].mean():.2f}%"
    )

    print(
        f"Peak memory: "
        f"{df['memory_mb'].max():.2f} MB"
    )

    print(
        f"Hand detection rate: "
        f"{df['hand_detected'].mean() * 100:.2f}%"
    )

def plot_fps(df):

    fps = 1000 / df["frame_interval_ms"]

    smoothed_fps = fps.rolling(
        window=30,
        min_periods=1
    ).mean()

    plt.figure(figsize=(12, 5))

    plt.plot(
        df["timestamp"],
        smoothed_fps,
        label="Rolling FPS"
    )

    plt.axhline(
        y=25,
        linestyle="--",
        label="Target FPS"
    )

    plt.title("Real-Time FPS Performance")
    plt.xlabel("Time (seconds)")
    plt.ylabel("FPS")

    plt.legend()
    plt.grid(alpha=0.3)
    plt.tight_layout()

    plt.savefig(
        REPORTS_DIRECTORY / "fps_performance.png",
        dpi=200
    )

    plt.show()

def plot_latency(df):

    plt.figure(figsize=(12, 5))

    plt.plot(
        df["timestamp"],
        df["processing_ms"],
        label="Processing latency"
    )

    plt.plot(
        df["timestamp"],
        df["detection_ms"],
        label="Hand detection latency"
    )

    plt.title("Frame Processing Latency")
    plt.xlabel("Time (seconds)")
    plt.ylabel("Latency (ms)")

    plt.legend()
    plt.grid(alpha=0.3)
    plt.tight_layout()

    plt.savefig(
        REPORTS_DIRECTORY / "latency.png",
        dpi=200
    )

    plt.show()

def plot_processing_breakdown(df):

    capture = df["capture_ms"].mean()

    detection = df["detection_ms"].mean()

    recognition = df["recognition_ms"].mean()

    other = max(
        0,
        df["processing_ms"].mean()
        - capture
        - detection
        - recognition
    )

    stages = [
        "Camera capture",
        "Hand detection",
        "Gesture recognition",
        "Other processing"
    ]

    values = [
        capture,
        detection,
        recognition,
        other
    ]

    plt.figure(figsize=(10, 5))

    plt.barh(stages, values)

    plt.title("Average Processing Time by Stage")
    plt.xlabel("Latency (ms)")

    plt.tight_layout()

    plt.savefig(
        REPORTS_DIRECTORY / "processing_breakdown.png",
        dpi=200
    )

    plt.show()

def plot_resources(df):

    for column, title, unit in [
        ("cpu_percent", "CPU Utilization", "%"),
        ("memory_mb", "Memory Consumption", "MB")
    ]:

        plt.figure(figsize=(12, 5))

        plt.plot(
            df["timestamp"],
            df[column]
        )

        plt.title(title)
        plt.xlabel("Time (seconds)")
        plt.ylabel(unit)

        plt.grid(alpha=0.3)
        plt.tight_layout()

        plt.savefig(
            REPORTS_DIRECTORY / f"{column}.png",
            dpi=200
        )

        plt.show()

def main():

    df = load_latest_benchmark()

    calculate_metrics(df)

    plot_fps(df)

    plot_latency(df)

    plot_processing_breakdown(df)

    plot_resources(df)

if __name__ == "__main__":

    main()