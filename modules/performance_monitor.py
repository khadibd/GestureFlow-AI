import csv
import time
import psutil
import numpy as np

from pathlib import Path
from datetime import datetime
from modules.utils import application_data_path

class PerformanceMonitor:

    def __init__(self, max_samples=100000):

        self.max_samples = max_samples

        # Benchmark state
        self.recording = False
        self.records = []

        self.start_time = None
        self.previous_frame_time = None

        # Process monitoring
        self.process = psutil.Process()

        self.cpu_percent = 0.0
        self.memory_mb = 0.0

        self.last_resource_check = 0.0

        # Initialize CPU measurement
        self.process.cpu_percent(interval=None)

    # ==========================================
    # START BENCHMARK
    # ==========================================

    def start(self):

        self.records.clear()

        self.start_time = time.perf_counter()
        self.previous_frame_time = None

        self.last_resource_check = 0.0

        self.process.cpu_percent(interval=None)

        self.recording = True

        print("Performance benchmark started.")

    # ==========================================
    # SYSTEM RESOURCE MONITORING
    # ==========================================

    def update_resources(self):

        current_time = time.perf_counter()

        # Measure resources once per second
        if current_time - self.last_resource_check >= 1:

            self.cpu_percent = (
                self.process.cpu_percent(interval=None)
            )

            self.memory_mb = (
                self.process.memory_info().rss
                / (1024 ** 2)
            )

            self.last_resource_check = current_time

    # ==========================================
    # RECORD FRAME PERFORMANCE
    # ==========================================

    def record_frame(
        self,
        capture_ms,
        detection_ms,
        recognition_ms,
        processing_ms,
        raw_mode,
        stable_mode,
        hand_detected,
        enabled
    ):

        if not self.recording:
            return

        current_time = time.perf_counter()

        # Calculate actual interval between frames
        frame_interval_ms = None

        if self.previous_frame_time is not None:

            frame_interval_ms = (
                current_time - self.previous_frame_time
            ) * 1000

        self.previous_frame_time = current_time

        # Update CPU and memory measurements
        self.update_resources()

        # Store frame data
        record = {
            "timestamp": (
                current_time - self.start_time
            ),

            "capture_ms": capture_ms,

            "detection_ms": detection_ms,

            "recognition_ms": recognition_ms,

            "processing_ms": processing_ms,

            "frame_interval_ms": frame_interval_ms,

            "cpu_percent": self.cpu_percent,

            "memory_mb": self.memory_mb,

            "raw_mode": raw_mode,

            "stable_mode": stable_mode,

            "hand_detected": int(hand_detected),

            "control_enabled": int(enabled)
        }

        self.records.append(record)

        # Prevent unlimited memory growth
        if len(self.records) >= self.max_samples:

            self.recording = False

            print("Benchmark sample limit reached.")

    # ==========================================
    # GENERATE PERFORMANCE SUMMARY
    # ==========================================

    def get_summary(self):

        if not self.records:
            return {}

        processing_times = [
            row["processing_ms"]
            for row in self.records
        ]

        intervals = [
            row["frame_interval_ms"]
            for row in self.records
            if row["frame_interval_ms"] is not None
        ]

        average_fps = (
            1000 / np.mean(intervals)
            if intervals else 0
        )

        tracking_rate = np.mean([
            row["hand_detected"]
            for row in self.records
        ]) * 100

        return {
            "total_frames": len(self.records),

            "duration_seconds": (
                self.records[-1]["timestamp"]
            ),

            "average_fps": float(average_fps),

            "average_processing_ms": float(
                np.mean(processing_times)
            ),

            "p95_processing_ms": float(
                np.percentile(processing_times, 95)
            ),

            "maximum_processing_ms": float(
                np.max(processing_times)
            ),

            "average_detection_ms": float(
                np.mean([
                    row["detection_ms"]
                    for row in self.records
                ])
            ),

            "average_cpu_percent": float(
                np.mean([
                    row["cpu_percent"]
                    for row in self.records
                ])
            ),

            "peak_memory_mb": float(
                np.max([
                    row["memory_mb"]
                    for row in self.records
                ])
            ),

            "hand_tracking_rate": float(
                tracking_rate
            )
        }

    # ==========================================
    # STOP AND EXPORT BENCHMARK
    # ==========================================

    def stop(self, output_directory=None):

        self.recording = False

        if not self.records:
            return None

        if output_directory is None:

            directory = (
                    application_data_path()
                    / "reports"
            )

        else:

            directory = Path(output_directory)

        directory.mkdir(
            parents=True,
            exist_ok=True
        )

        timestamp = datetime.now().strftime(
            "%Y%m%d_%H%M%S_%f"
        )

        file_path = (
            directory /
            f"benchmark_{timestamp}.csv"
        )

        with open(
            file_path,
            "w",
            newline="",
            encoding="utf-8"
        ) as file:

            writer = csv.DictWriter(
                file,
                fieldnames=self.records[0].keys()
            )

            writer.writeheader()

            writer.writerows(self.records)

        print(f"Benchmark saved: {file_path}")

        return file_path