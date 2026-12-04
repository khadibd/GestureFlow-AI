import cv2
import customtkinter as ctk

from PIL import Image
from tkinter import messagebox

from modules.vision_engine import VisionEngine


class Dashboard(ctk.CTk):

    def __init__(self):

        super().__init__()

        # ==============================================
        # WINDOW CONFIGURATION
        # ==============================================

        self.title("AI Virtual Mouse")

        self.geometry("1200x800")
        self.minsize(950, 700)

        ctk.set_appearance_mode("Dark")
        ctk.set_default_color_theme("blue")

        # Initialize computer vision engine
        self.engine = VisionEngine()

        # Scheduled camera callback
        self.update_job = None

        # Store current camera image
        self.camera_image = None

        # Configure window layout
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Build graphical components
        self.create_sidebar()
        self.create_main_panel()

        # Application close event
        self.protocol(
            "WM_DELETE_WINDOW",
            self.close_application
        )

        # Emergency keyboard stop
        # Works when the dashboard has focus
        self.bind(
            "<Escape>",
            lambda event: self.stop_camera()
        )

    # ==============================================
    # SIDEBAR
    # ==============================================

    def create_sidebar(self):

        sidebar = ctk.CTkScrollableFrame(
            self,
            width=245,
            corner_radius=0
        )

        sidebar.grid(
            row=0,
            column=0,
            sticky="nsew"
        )

        # Application title
        ctk.CTkLabel(
            sidebar,
            text="AI Virtual Mouse",
            font=ctk.CTkFont(
                size=23,
                weight="bold"
            )
        ).pack(pady=(25, 5))

        ctk.CTkLabel(
            sidebar,
            text="Computer Vision System",
            text_color="gray"
        ).pack(pady=(0, 25))

        # ==========================================
        # CAMERA CONTROLS
        # ==========================================

        self.start_button = ctk.CTkButton(
            sidebar,
            text="Start Camera",
            command=self.start_camera,
            height=40,
            fg_color="#15803d",
            hover_color="#166534"
        )

        self.start_button.pack(
            fill="x",
            padx=15,
            pady=5
        )

        self.pause_button = ctk.CTkButton(
            sidebar,
            text="Resume Control",
            command=self.toggle_pause,
            height=40,
            state="disabled"
        )

        self.pause_button.pack(
            fill="x",
            padx=15,
            pady=5
        )

        self.stop_button = ctk.CTkButton(
            sidebar,
            text="Stop Camera",
            command=self.stop_camera,
            height=40,
            fg_color="#b91c1c",
            hover_color="#991b1b",
            state="disabled"
        )

        self.stop_button.pack(
            fill="x",
            padx=15,
            pady=5
        )

        # ==========================================
        # CONTROL SETTINGS
        # ==========================================

        ctk.CTkLabel(
            sidebar,
            text="Control Settings",
            font=ctk.CTkFont(
                size=18,
                weight="bold"
            )
        ).pack(pady=(25, 10))

        # Scrolling speed
        self.scroll_label = ctk.CTkLabel(
            sidebar,
            text="Scroll speed: 6"
        )

        self.scroll_label.pack(
            anchor="w",
            padx=15
        )

        self.scroll_slider = ctk.CTkSlider(
            sidebar,
            from_=1,
            to=15,
            number_of_steps=14,
            command=self.update_scroll_speed
        )

        self.scroll_slider.set(6)

        self.scroll_slider.pack(
            fill="x",
            padx=15,
            pady=(5, 15)
        )

        self.engine.set_scroll_speed(6)

        # Cursor smoothing
        self.smoothing_label = ctk.CTkLabel(
            sidebar,
            text="Minimum alpha: 0.12"
        )

        self.smoothing_label.pack(
            anchor="w",
            padx=15
        )

        self.smoothing_slider = ctk.CTkSlider(
            sidebar,
            from_=0.05,
            to=0.50,
            number_of_steps=45,
            command=self.update_smoothing
        )

        self.smoothing_slider.set(0.12)

        self.smoothing_slider.pack(
            fill="x",
            padx=15,
            pady=(5, 15)
        )

        self.engine.set_smoothing(0.12)

        # Keyboard shortcuts
        self.shortcuts_switch = ctk.CTkSwitch(
            sidebar,
            text="Keyboard gestures",
            command=self.update_shortcuts
        )

        self.shortcuts_switch.select()

        self.shortcuts_switch.pack(
            anchor="w",
            padx=15,
            pady=10
        )


        # ==========================================
        # PERFORMANCE BENCHMARK
        # ==========================================

        ctk.CTkLabel(
            sidebar,
            text="Performance Benchmark",
            font=ctk.CTkFont(
                size=18,
                weight="bold"
            )
        ).pack(pady=(25, 10))

        self.benchmark_start_button = ctk.CTkButton(
            sidebar,
            text="Start Benchmark",
            command=self.start_benchmark
        )

        self.benchmark_start_button.pack(
            fill="x",
            padx=15,
            pady=5
        )

        self.benchmark_stop_button = ctk.CTkButton(
            sidebar,
            text="Stop & Export Benchmark",
            command=self.stop_benchmark
        )

        self.benchmark_stop_button.pack(
            fill="x",
            padx=15,
            pady=5
        )

        self.benchmark_label = ctk.CTkLabel(
            sidebar,
            text="Benchmark: Idle"
        )

        self.benchmark_label.pack(
            pady=10
        )

        # ==========================================
        # APPEARANCE SETTINGS
        # ==========================================

        ctk.CTkLabel(
            sidebar,
            text="Appearance"
        ).pack(
            anchor="w",
            padx=15,
            pady=(15, 5)
        )

        appearance_menu = ctk.CTkOptionMenu(
            sidebar,
            values=["Dark", "Light", "System"],
            command=ctk.set_appearance_mode
        )

        appearance_menu.set("Dark")

        appearance_menu.pack(
            fill="x",
            padx=15,
            pady=5
        )

        # ==========================================
        # GESTURE GUIDE
        # ==========================================

        ctk.CTkLabel(
            sidebar,
            text="Gesture Guide",
            font=ctk.CTkFont(
                size=18,
                weight="bold"
            )
        ).pack(pady=(25, 10))

        gestures = [
            "Index finger: Move",
            "Pinch: Click / Drag",
            "Two fingers: Scroll",
            "Three fingers: Copy",
            "Four fingers: Paste",
            "Index + Pinky: Undo",
            "Middle + Ring: Alt+Tab",
            "Fist: Pause / Resume"
        ]

        for gesture in gestures:

            ctk.CTkLabel(
                sidebar,
                text=gesture,
                anchor="w",
                font=ctk.CTkFont(size=12)
            ).pack(
                fill="x",
                padx=15,
                pady=2
            )

        ctk.CTkLabel(
            sidebar,
            text="ESC: Stop camera",
            text_color="gray"
        ).pack(pady=20)

    # ==============================================
    # MAIN DASHBOARD
    # ==============================================

    def create_main_panel(self):

        main_panel = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )

        main_panel.grid(
            row=0,
            column=1,
            sticky="nsew",
            padx=20,
            pady=20
        )

        main_panel.grid_columnconfigure(
            0, weight=1
        )

        main_panel.grid_rowconfigure(
            3, weight=1
        )

        # Header
        ctk.CTkLabel(
            main_panel,
            text="Real-Time Control Dashboard",
            font=ctk.CTkFont(
                size=25,
                weight="bold"
            )
        ).grid(
            row=0,
            column=0,
            sticky="w",
            pady=(0, 10)
        )

        # Application status
        self.status_label = ctk.CTkLabel(
            main_panel,
            text="CAMERA OFFLINE",
            text_color="#9ca3af",
            font=ctk.CTkFont(
                size=14,
                weight="bold"
            )
        )

        self.status_label.grid(
            row=1,
            column=0,
            sticky="w",
            pady=(0, 15)
        )

        # ==========================================
        # PERFORMANCE CARDS
        # ==========================================

        stats_frame = ctk.CTkFrame(
            main_panel,
            fg_color="transparent"
        )

        stats_frame.grid(
            row=2,
            column=0,
            sticky="ew",
            pady=(0, 15)
        )

        for column in range(3):

            stats_frame.grid_columnconfigure(
                column,
                weight=1
            )

        self.fps_value = self.create_stat_card(
            stats_frame,
            "Frame Rate",
            "0.0 FPS",
            0
        )

        self.mode_value = self.create_stat_card(
            stats_frame,
            "Current Gesture",
            "IDLE",
            1
        )

        self.hand_value = self.create_stat_card(
            stats_frame,
            "Hand Tracking",
            "Offline",
            2
        )

        # ==========================================
        # LIVE CAMERA PREVIEW
        # ==========================================

        self.camera_label = ctk.CTkLabel(
            main_panel,
            text="Camera is offline\n\nPress Start Camera",
            fg_color="#111827",
            text_color="#94a3b8",
            corner_radius=12
        )

        self.camera_label.grid(
            row=3,
            column=0,
            sticky="nsew"
        )

        # ==========================================
        # DEBUGGING INFORMATION
        # ==========================================

        self.debug_label = ctk.CTkLabel(
            main_panel,
            text="Waiting for camera...",
            anchor="w",
            justify="left",
            font=ctk.CTkFont(size=13)
        )

        self.debug_label.grid(
            row=4,
            column=0,
            sticky="ew",
            pady=(15, 0)
        )

    # ==============================================
    # REUSABLE STATISTICS CARD
    # ==============================================

    def create_stat_card(
        self, parent, title, value, column
    ):

        card = ctk.CTkFrame(
            parent,
            corner_radius=10
        )

        card.grid(
            row=0,
            column=column,
            sticky="nsew",
            padx=5
        )

        ctk.CTkLabel(
            card,
            text=title,
            text_color="gray"
        ).pack(
            pady=(12, 5)
        )

        value_label = ctk.CTkLabel(
            card,
            text=value,
            font=ctk.CTkFont(
                size=19,
                weight="bold"
            )
        )

        value_label.pack(
            pady=(0, 12)
        )

        return value_label

    # ==============================================
    # START CAMERA
    # ==============================================

    def start_camera(self):

        if self.engine.running:
            return

        try:

            self.engine.start()

            self.start_button.configure(
                state="disabled"
            )

            self.stop_button.configure(
                state="normal"
            )

            self.pause_button.configure(
                state="normal",
                text="Resume Control"
            )

            self.update_frame()

        except Exception as error:

            self.stop_camera()

            messagebox.showerror(
                "Camera Error",
                str(error)
            )

    # ==============================================
    # UPDATE CAMERA FRAME
    # ==============================================

    def update_frame(self):

        self.update_job = None

        if not self.engine.running:
            return

        try:

            # Process one frame
            frame, stats = (
                self.engine.process_frame()
            )

            if frame is not None:

                # Convert OpenCV BGR to RGB
                rgb_frame = cv2.cvtColor(
                    frame,
                    cv2.COLOR_BGR2RGB
                )

                # Convert NumPy array into PIL image
                pil_image = Image.fromarray(
                    rgb_frame
                )

                # Fit image into available preview area
                available_width = max(
                    1,
                    self.camera_label.winfo_width() - 10
                )

                available_height = max(
                    1,
                    self.camera_label.winfo_height() - 10
                )

                frame_height, frame_width = (
                    frame.shape[:2]
                )

                scale = min(
                    available_width / frame_width,
                    available_height / frame_height,
                    1.5
                )

                display_size = (
                    max(1, int(frame_width * scale)),
                    max(1, int(frame_height * scale))
                )

                # Create CustomTkinter-compatible image
                self.camera_image = ctk.CTkImage(
                    light_image=pil_image,
                    dark_image=pil_image,
                    size=display_size
                )

                self.camera_label.configure(
                    image=self.camera_image,
                    text=""
                )

                # Update dashboard information
                self.update_statistics(stats)

            # Schedule the next frame
            if self.engine.running:

                self.update_job = self.after(
                    10,
                    self.update_frame
                )

        except Exception as error:

            self.stop_camera()

            messagebox.showerror(
                "Vision Engine Stopped",
                str(error)
            )

    # ==============================================
    # UPDATE DASHBOARD STATISTICS
    # ==============================================

    def update_statistics(self, stats):

        self.fps_value.configure(
            text=f"{stats['fps']:.1f} FPS"
        )

        self.mode_value.configure(
            text=stats["mode"]
        )

        hand_detected = stats["hand_detected"]

        self.hand_value.configure(
            text=(
                "Detected"
                if hand_detected
                else "Not detected"
            ),
            text_color=(
                "#22c55e"
                if hand_detected
                else "#ef4444"
            )
        )

        enabled = stats["enabled"]

        self.status_label.configure(
            text=(
                "CONTROL ACTIVE"
                if enabled
                else "CONTROL PAUSED"
            ),
            text_color=(
                "#22c55e"
                if enabled
                else "#f59e0b"
            )
        )

        self.pause_button.configure(
            text=(
                "Pause Control"
                if enabled
                else "Resume Control"
            )
        )

        debug_text = (
            f"Raw gesture: {stats['raw_mode']}\n"

            f"Fingers: {stats['fingers']} | "
            f"Pinch: {stats['pinch_ratio']:.2f}\n"

            f"Last command: {stats['last_command']}\n"

            f"Processing: "
            f"{stats['processing_ms']:.2f} ms | "

            f"Detection: "
            f"{stats['detection_ms']:.2f} ms"
        )

        self.debug_label.configure(
            text=debug_text
        )

    # ==============================================
    # PAUSE / RESUME
    # ==============================================

    def toggle_pause(self):

        self.engine.toggle_pause()

    # ==============================================
    # UPDATE SETTINGS
    # ==============================================

    def update_scroll_speed(self, value):

        value = int(value)

        self.scroll_label.configure(
            text=f"Scroll speed: {value}"
        )

        self.engine.set_scroll_speed(value)

    def update_smoothing(self, value):

        self.smoothing_label.configure(
            text=f"Minimum alpha: {value:.2f}"
        )

        self.engine.set_smoothing(value)

    def update_shortcuts(self):

        enabled = self.shortcuts_switch.get()

        self.engine.set_shortcuts(enabled)

    # ==============================================
    # STOP CAMERA
    # ==============================================

    def stop_camera(self):

        # Cancel scheduled camera update
        if self.update_job is not None:

            self.after_cancel(self.update_job)

            self.update_job = None

        # Release camera and detector
        self.engine.stop()

        # Reset camera preview
        self.camera_label.configure(
            image=None,
            text="Camera is offline\n\nPress Start Camera"
        )

        self.camera_image = None

        # Reset statistics
        self.fps_value.configure(
            text="0.0 FPS"
        )

        self.mode_value.configure(
            text="IDLE"
        )

        self.hand_value.configure(
            text="Offline",
            text_color="gray"
        )

        self.status_label.configure(
            text="CAMERA OFFLINE",
            text_color="#9ca3af"
        )

        self.debug_label.configure(
            text="Waiting for camera..."
        )

        # Reset button states
        self.start_button.configure(
            state="normal"
        )

        self.stop_button.configure(
            state="disabled"
        )

        self.pause_button.configure(
            state="disabled",
            text="Resume Control"
        )


    def start_benchmark(self):

        if not self.engine.running:

            messagebox.showwarning(
                "Benchmark",
                "Start the camera first."
            )

            return

        if self.engine.performance.recording:
            return

        self.engine.performance.start()

        self.benchmark_label.configure(
            text="Benchmark: Recording",
            text_color="#22c55e"
        )

    def stop_benchmark(self):

        monitor = self.engine.performance

        if not monitor.records:

            messagebox.showwarning(
                "Benchmark",
                "No benchmark data available."
            )

            return

        summary = monitor.get_summary()

        file_path = monitor.stop()

        self.benchmark_label.configure(
            text="Benchmark: Completed",
            text_color="#22c55e"
        )

        result = (
            f"Frames: {summary['total_frames']}\n"
            f"Duration: "
            f"{summary['duration_seconds']:.1f} s\n"
            f"Average FPS: "
            f"{summary['average_fps']:.2f}\n"
            f"Average processing: "
            f"{summary['average_processing_ms']:.2f} ms\n"
            f"P95 latency: "
            f"{summary['p95_processing_ms']:.2f} ms\n"
            f"CPU: "
            f"{summary['average_cpu_percent']:.2f}%\n"
            f"Peak memory: "
            f"{summary['peak_memory_mb']:.2f} MB\n\n"
            f"Saved to:\n{file_path}"
        )

        messagebox.showinfo(
            "Benchmark Results",
            result
        )

    # ==============================================
    # CLOSE APPLICATION
    # ==============================================

    def close_application(self):

        self.benchmark_label.configure(
            text="Benchmark: Idle",
            text_color="gray"
        )

        try:

            self.stop_camera()

        finally:

            self.destroy()