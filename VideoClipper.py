import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import subprocess
import os
import threading
import json
from pathlib import Path


class ClipperApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Clipper - Instant Video Editor")
        self.root.geometry("800x600")
        self.root.configure(bg="#1e1e2e")

        self.input_file = tk.StringVar()
        self.output_file = tk.StringVar()
        self.start_time = tk.StringVar(value="00:00:00")
        self.end_time = tk.StringVar(value="00:00:10")
        self.preset = tk.StringVar(value="Copy (Fast)")
        self.progress_var = tk.DoubleVar()
        self.status_var = tk.StringVar(value="Ready")

        self.presets = {
            "Copy (Fast)": ["-c", "copy"],
            "H.264 (Compress)": ["-c:v", "libx264", "-crf", "23", "-c:a", "aac"],
            "H.265 (Small Size)": ["-c:v", "libx265", "-crf", "28", "-c:a", "aac"],
            "GIF Export": ["-vf", "fps=10,scale=480:-1", "-loop", "0"],
            "Audio Only (MP3)": ["-vn", "-acodec", "libmp3lame", "-q:a", "2"],
        }

        # Show generated FFmpeg command
        self.ffmpeg_cmd_var = tk.StringVar(value="")

        self._build_ui()

    def _get_ffmpeg_cmd(self) -> str:
        codec_args = self.presets.get(self.preset.get(), ["-c", "copy"])
        cmd = [
            "ffmpeg", "-y",
            "-ss", self.start_time.get(),
            "-to", self.end_time.get(),
            "-i", self.input_file.get() or "<input>",
        ] + codec_args + [self.output_file.get() or "<output>"]
        return " ".join(cmd)

    def _update_ffmpeg_preview(self, *_):
        self.ffmpeg_cmd_var.set(self._get_ffmpeg_cmd())
        self.root = root
        self.root.title("Clipper - Instant Video Editor")
        self.root.geometry("800x600")
        self.root.configure(bg="#1e1e2e")

        self.input_file = tk.StringVar()
        self.output_file = tk.StringVar()
        self.start_time = tk.StringVar(value="00:00:00")
        self.end_time = tk.StringVar(value="00:00:10")
        self.preset = tk.StringVar(value="Copy (Fast)")
        self.progress_var = tk.DoubleVar()
        self.status_var = tk.StringVar(value="Ready")

        self.presets = {
            "Copy (Fast)": ["-c", "copy"],
            "H.264 (Compress)": ["-c:v", "libx264", "-crf", "23", "-c:a", "aac"],
            "H.265 (Small Size)": ["-c:v", "libx265", "-crf", "28", "-c:a", "aac"],
            "GIF Export": ["-vf", "fps=10,scale=480:-1", "-loop", "0"],
            "Audio Only (MP3)": ["-vn", "-acodec", "libmp3lame", "-q:a", "2"],
        }

        self._build_ui()

    def _build_ui(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TLabel", background="#1e1e2e", foreground="#cdd6f4")
        style.configure("TEntry", fieldbackground="#313244", foreground="#cdd6f4")
        style.configure("TButton", background="#89b4fa", foreground="#1e1e2e", font=("Segoe UI", 10, "bold"))
        style.configure("TCombobox", fieldbackground="#313244", foreground="#cdd6f4")
        style.configure("TProgressbar", troughcolor="#313244", background="#89b4fa")

        title = tk.Label(self.root, text="✂ Clipper", font=("Segoe UI", 22, "bold"),
                         bg="#1e1e2e", fg="#89b4fa")
        title.pack(pady=(20, 4))

        subtitle = tk.Label(self.root, text="Instant Video Editor powered by FFmpeg",
                            font=("Segoe UI", 10), bg="#1e1e2e", fg="#6c7086")
        subtitle.pack(pady=(0, 20))

        # Main card frame
        card = tk.Frame(self.root, bg="#313244", bd=0, relief="flat")
        card.pack(padx=40, pady=10, fill="both", expand=True)

        pad = {"padx": 16, "pady": 8}

        # Input file
        self._row(card, "Input File:", self.input_file, self._browse_input, 0, pad)

        # Output file
        self._row(card, "Output File:", self.output_file, self._browse_output, 1, pad)

        # Time range
        time_frame = tk.Frame(card, bg="#313244")
        time_frame.grid(row=2, column=0, columnspan=3, sticky="ew", **pad)

        tk.Label(time_frame, text="Start Time:", bg="#313244", fg="#cdd6f4",
                 font=("Segoe UI", 10)).pack(side="left")
        ttk.Entry(time_frame, textvariable=self.start_time, width=12).pack(side="left", padx=(4, 20))

        tk.Label(time_frame, text="End Time:", bg="#313244", fg="#cdd6f4",
                 font=("Segoe UI", 10)).pack(side="left")
        ttk.Entry(time_frame, textvariable=self.end_time, width=12).pack(side="left", padx=(4, 0))

        tk.Label(time_frame, text="  (HH:MM:SS)", bg="#313244", fg="#6c7086",
                 font=("Segoe UI", 9)).pack(side="left")

        # Preset
        preset_frame = tk.Frame(card, bg="#313244")
        preset_frame.grid(row=3, column=0, columnspan=3, sticky="ew", **pad)

        tk.Label(preset_frame, text="Export Preset:", bg="#313244", fg="#cdd6f4",
                 font=("Segoe UI", 10)).pack(side="left")
        combo = ttk.Combobox(preset_frame, textvariable=self.preset,
                             values=list(self.presets.keys()), state="readonly", width=24)
        combo.pack(side="left", padx=(8, 0))

        # Export button
        export_btn = tk.Button(card, text="▶  Export Clip", font=("Segoe UI", 12, "bold"),
                               bg="#a6e3a1", fg="#1e1e2e", relief="flat", cursor="hand2",
                               padx=20, pady=8, command=self._start_export)
        export_btn.grid(row=4, column=0, columnspan=3, pady=16)

        # Progress bar
        self.progress = ttk.Progressbar(card, variable=self.progress_var,
                                        maximum=100, length=400, mode="determinate")
        self.progress.grid(row=5, column=0, columnspan=3, padx=16, pady=(0, 8), sticky="ew")

        # Status label
        self.status_label = tk.Label(card, textvariable=self.status_var,
                                     bg="#313244", fg="#a6e3a1", font=("Segoe UI", 10))
        self.status_label.grid(row=6, column=0, columnspan=3, pady=(0, 12))

        card.columnconfigure(1, weight=1)

        # Footer
        footer = tk.Label(self.root, text="Requires FFmpeg installed and available in PATH",
                          font=("Segoe UI", 8), bg="#1e1e2e", fg="#45475a")
        footer.pack(pady=(4, 10))

    def _row(self, parent, label, var, command, row, pad):
        tk.Label(parent, text=label, bg="#313244", fg="#cdd6f4",
                 font=("Segoe UI", 10)).grid(row=row, column=0, sticky="w", **pad)
        entry = ttk.Entry(parent, textvariable=var, width=40)
        entry.grid(row=row, column=1, sticky="ew", **pad)
        btn = tk.Button(parent, text="Browse", font=("Segoe UI", 9),
                        bg="#585b70", fg="#cdd6f4", relief="flat", cursor="hand2",
                        padx=10, command=command)
        btn.grid(row=row, column=2, **pad)

    def _browse_input(self):
        path = filedialog.askopenfilename(
            title="Select Input Video",
            filetypes=[("Video Files", "*.mp4 *.mkv *.mov *.avi *.webm *.flv"), ("All Files", "*.*")]
        )
        if path:
            self.input_file.set(path)
            # Auto-suggest output path
            p = Path(path)
            self.output_file.set(str(p.parent / (p.stem + "_clip" + p.suffix)))

    def _browse_output(self):
        path = filedialog.asksaveasfilename(
            title="Save Output As",
            defaultextension=".mp4",
            filetypes=[("MP4", "*.mp4"), ("MKV", "*.mkv"), ("GIF", "*.gif"), ("MP3", "*.mp3"), ("All Files", "*.*")]
        )
        if path:
            self.output_file.set(path)

    def _start_export(self):
        if not self.input_file.get():
            messagebox.showerror("Missing Input", "Please select an input video file.")
            return
        if not self.output_file.get():
            messagebox.showerror("Missing Output", "Please specify an output file path.")
            return

        thread = threading.Thread(target=self._run_ffmpeg, daemon=True)
        thread.start()

    def _run_ffmpeg(self):
        self.progress_var.set(0)
        self.status_var.set("Processing...")
        self.status_label.configure(fg="#f9e2af")

        codec_args = self.presets.get(self.preset.get(), ["-c", "copy"])

        cmd = [
            "ffmpeg", "-y",
            "-ss", self.start_time.get(),
            "-to", self.end_time.get(),
            "-i", self.input_file.get(),
        ] + codec_args + [self.output_file.get()]

        try:
            process = subprocess.Popen(
                cmd,
                stderr=subprocess.PIPE,
                stdout=subprocess.DEVNULL,
                text=True,
                encoding="utf-8",
                errors="replace"
            )

            # Parse FFmpeg stderr for progress
            duration = self._time_to_seconds(self.end_time.get()) - self._time_to_seconds(self.start_time.get())

            for line in process.stderr:
                if "time=" in line:
                    try:
                        time_str = line.split("time=")[1].split()[0]
                        elapsed = self._time_to_seconds(time_str)
                        if duration > 0:
                            pct = min((elapsed / duration) * 100, 99)
                            self.progress_var.set(pct)
                    except Exception:
                        pass

            process.wait()

            if process.returncode == 0:
                self.progress_var.set(100)
                self.status_var.set(f"Done! Saved to: {Path(self.output_file.get()).name}")
                self.status_label.configure(fg="#a6e3a1")
                messagebox.showinfo("Export Complete", f"Clip saved to:\n{self.output_file.get()}")
            else:
                self.status_var.set("Export failed. Check FFmpeg installation.")
                self.status_label.configure(fg="#f38ba8")
                messagebox.showerror("Export Failed",
                                     "FFmpeg returned an error.\n"
                                     "Make sure FFmpeg is installed and your time range is valid.")

        except FileNotFoundError:
            self.status_var.set("FFmpeg not found.")
            self.status_label.configure(fg="#f38ba8")
            messagebox.showerror("FFmpeg Not Found",
                                 "FFmpeg was not found on your system.\n"
                                 "Install it from https://ffmpeg.org and add it to your PATH.")

    @staticmethod
    def _time_to_seconds(time_str: str) -> float:
        try:
            parts = time_str.strip().split(":")
            if len(parts) == 3:
                h, m, s = parts
                return int(h) * 3600 + int(m) * 60 + float(s)
            elif len(parts) == 2:
                m, s = parts
                return int(m) * 60 + float(s)
            else:
                return float(parts[0])
        except Exception:
            return 0.0


def main():
    root = tk.Tk()
    app = ClipperApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
