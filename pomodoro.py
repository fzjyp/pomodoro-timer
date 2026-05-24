import tkinter as tk
from tkinter import messagebox
import winsound

# time constants (seconds)
FOCUS_SECONDS = 25 * 60
SHORT_BREAK_SECONDS = 5 * 60
LONG_BREAK_SECONDS = 15 * 60
SESSIONS_BEFORE_LONG_BREAK = 4

COLORS = {
    "focus": {"bg": "#E74C3C", "label": "专注时间"},
    "short_break": {"bg": "#2ECC71", "label": "短休息"},
    "long_break": {"bg": "#3498DB", "label": "长休息"},
}


class PomodoroTimer:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("番茄钟 Pomodoro")
        self.root.configure(bg="#2C3E50")
        self.root.resizable(False, False)

        # state
        self.current_phase = "focus"
        self.remaining = FOCUS_SECONDS
        self.session = 1
        self.completed = 0
        self.running = False
        self.after_id = None

        self._build_ui()
        self._update_display()

    # ---------- UI construction ----------

    def _build_ui(self):
        # main frame
        main = tk.Frame(self.root, bg="#2C3E50", padx=40, pady=30)
        main.pack()

        # title
        tk.Label(
            main, text="Pomodoro", font=("Helvetica", 18, "bold"),
            fg="#ECF0F1", bg="#2C3E50",
        ).pack(pady=(0, 20))

        # timer display
        self.timer_frame = tk.Frame(main, bg=COLORS["focus"]["bg"], width=240, height=140)
        self.timer_frame.pack(pady=(0, 10))
        self.timer_frame.pack_propagate(False)

        self.time_label = tk.Label(
            self.timer_frame, font=("Helvetica", 48, "bold"),
            fg="white", bg=COLORS["focus"]["bg"],
        )
        self.time_label.pack(pady=(20, 0))

        self.phase_label = tk.Label(
            self.timer_frame, font=("Helvetica", 14),
            fg="white", bg=COLORS["focus"]["bg"], text=COLORS["focus"]["label"],
        )
        self.phase_label.pack()

        # progress info
        self.info_label = tk.Label(
            main, text="", font=("Helvetica", 11),
            fg="#BDC3C7", bg="#2C3E50",
        )
        self.info_label.pack(pady=(5, 15))

        # button row
        btn_frame = tk.Frame(main, bg="#2C3E50")
        btn_frame.pack()

        self.start_btn = tk.Button(
            btn_frame, text="开始", command=self.start,
            font=("Helvetica", 12), width=8,
            bg="#27AE60", fg="white", activebackground="#2ECC71",
            relief="flat", cursor="hand2",
        )
        self.start_btn.pack(side="left", padx=4)

        self.pause_btn = tk.Button(
            btn_frame, text="暂停", command=self.pause,
            font=("Helvetica", 12), width=8,
            bg="#F39C12", fg="white", activebackground="#F1C40F",
            relief="flat", cursor="hand2", state="disabled",
        )
        self.pause_btn.pack(side="left", padx=4)

        self.reset_btn = tk.Button(
            btn_frame, text="重置", command=self.reset,
            font=("Helvetica", 12), width=8,
            bg="#7F8C8D", fg="white", activebackground="#95A5A6",
            relief="flat", cursor="hand2",
        )
        self.reset_btn.pack(side="left", padx=4)

        # skip button
        self.skip_btn = tk.Button(
            main, text="跳过当前阶段", command=self.skip,
            font=("Helvetica", 10), width=15,
            bg="#8E44AD", fg="white", activebackground="#9B59B6",
            relief="flat", cursor="hand2",
        )
        self.skip_btn.pack(pady=(10, 0))

        # always-on-top toggle
        self.ontop_var = tk.BooleanVar(value=True)
        tk.Checkbutton(
            main, text="窗口置顶", variable=self.ontop_var,
            command=self._toggle_ontop,
            font=("Helvetica", 9), fg="#BDC3C7", bg="#2C3E50",
            selectcolor="#2C3E50",
        ).pack(pady=(8, 0))

        self.root.attributes("-topmost", True)

    # ---------- timer logic ----------

    def _tick(self):
        if self.remaining > 0:
            self.remaining -= 1
            self._update_display()
            self.after_id = self.root.after(1000, self._tick)
        else:
            self.running = False
            self._update_buttons()
            self._notify()

    def start(self):
        if not self.running:
            self.running = True
            self._update_buttons()
            self.after_id = self.root.after(1000, self._tick)

    def pause(self):
        if self.running:
            self.running = False
            if self.after_id:
                self.root.after_cancel(self.after_id)
                self.after_id = None
            self._update_buttons()

    def reset(self):
        self.running = False
        if self.after_id:
            self.root.after_cancel(self.after_id)
            self.after_id = None
        self.remaining = {  # reset to initial time of current phase
            "focus": FOCUS_SECONDS,
            "short_break": SHORT_BREAK_SECONDS,
            "long_break": LONG_BREAK_SECONDS,
        }[self.current_phase]
        self._update_display()
        self._update_buttons()

    def skip(self):
        if self.after_id:
            self.root.after_cancel(self.after_id)
            self.after_id = None
        self.running = False
        self.remaining = 0
        self._switch_phase()
        self._update_display()
        self._update_buttons()

    def _switch_phase(self):
        if self.current_phase == "focus":
            self.completed += 1
            if self.session >= SESSIONS_BEFORE_LONG_BREAK:
                self.current_phase = "long_break"
                self.remaining = LONG_BREAK_SECONDS
                self.session = 1
            else:
                self.current_phase = "short_break"
                self.remaining = SHORT_BREAK_SECONDS
        else:
            if self.current_phase == "short_break":
                self.session += 1
            self.current_phase = "focus"
            self.remaining = FOCUS_SECONDS

    def _notify(self):
        phase_name = COLORS[self.current_phase]["label"]
        self.root.lift()
        self.root.focus_force()
        try:
            winsound.MessageBeep(winsound.MB_ICONINFORMATION)
        except Exception:
            pass
        messagebox.showinfo("番茄钟提醒", f"{phase_name} 结束！\n进入下一阶段。")
        self._switch_phase()
        self._update_display()
        self._update_buttons()

    # ---------- display helpers ----------

    def _update_display(self):
        mins, secs = divmod(self.remaining, 60)
        self.time_label.config(text=f"{mins:02d}:{secs:02d}")

        color = COLORS[self.current_phase]["bg"]
        self.timer_frame.configure(bg=color)
        self.time_label.configure(bg=color)
        self.phase_label.configure(bg=color, text=COLORS[self.current_phase]["label"])

        self.info_label.config(
            text=f"Session: {self.session}/{SESSIONS_BEFORE_LONG_BREAK}    共完成: {self.completed}"
        )

    def _update_buttons(self):
        if self.running:
            self.start_btn.config(state="disabled")
            self.pause_btn.config(state="normal")
        else:
            self.start_btn.config(state="normal")
            self.pause_btn.config(state="disabled")

    def _toggle_ontop(self):
        self.root.attributes("-topmost", self.ontop_var.get())


def main():
    root = tk.Tk()
    # center window on screen
    root.update_idletasks()
    w, h = 340, 390
    sw = root.winfo_screenwidth()
    sh = root.winfo_screenheight()
    x = (sw - w) // 2
    y = (sh - h) // 2
    root.geometry(f"{w}x{h}+{x}+{y}")

    PomodoroTimer(root)
    root.mainloop()


if __name__ == "__main__":
    main()
