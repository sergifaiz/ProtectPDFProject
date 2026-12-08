import os
import sys
import threading
from pathlib import Path
from queue import Empty, Queue
import tkinter as tk
from tkinter import filedialog, ttk


class Window:
    def __init__(self, root):
        self.root = root
        self.folder = None
        self.messages = Queue()
        root.title("PDF Protect")
        if os.name == "nt":
            root.iconbitmap(default=str(Path(__file__).with_name("penguin.ico")))
        root.minsize(560, 340)
        panel = ttk.Frame(root, padding=22)
        panel.pack(expand=True, fill="both")
        ttk.Label(panel, text="PDF Protect", font=("Segoe UI", 20, "bold")).pack(anchor="w")
        self.choose = ttk.Button(panel, text="Choose folder…", command=self.select)
        self.choose.pack(anchor="w", pady=8)
        self.path = ttk.Label(panel, text="Select the folder containing Register.xlsx and Input.", wraplength=500)
        self.path.pack(anchor="w")
        self.status = ttk.Label(panel, text="")
        self.status.pack(anchor="w", pady=8)
        self.notes = tk.Text(panel, height=6, width=60, wrap="word", state="disabled")
        self.notes.pack(fill="both", expand=True)
        actions = ttk.Frame(panel)
        actions.pack(fill="x", pady=8)
        self.run = ttk.Button(actions, text="Protect PDFs", state="disabled", command=lambda: self.start(True))
        self.run.pack(side="left")
        self.open = ttk.Button(actions, text="Open Protected folder", state="disabled",
                               command=lambda: os.startfile(self.folder / "Protected"))
        self.open.pack(side="right")

    def select(self):
        chosen = filedialog.askdirectory(title="Choose folder")
        if chosen:
            self.folder = Path(chosen)
            self.path.config(text=chosen)
            self.start(False)

    def start(self, write):
        for button in (self.choose, self.run, self.open):
            button.config(state="disabled")
        self.root.protocol("WM_DELETE_WINDOW", self.root.bell if write else self.root.destroy)
        self.status.config(text="Protecting PDFs…" if write else "Checking register…")
        self.notes.config(state="normal")
        self.notes.delete("1.0", "end")
        self.notes.config(state="disabled")

        def work():
            try:
                from protect import batch

                self.messages.put(batch(self.folder, write, progress=self.messages.put))
            except Exception as error:
                self.messages.put(error)

        threading.Thread(target=work, daemon=True).start()
        self.root.after(100, self.finish, write)

    def finish(self, write):
        try:
            result = self.messages.get_nowait()
        except Empty:
            self.root.after(100, self.finish, write)
            return
        if isinstance(result, str):
            self.status.config(text=result)
            self.root.after(10, self.finish, write)
            return
        self.root.protocol("WM_DELETE_WINDOW", self.root.destroy)
        self.choose.config(state="normal")
        if isinstance(result, Exception):
            self.status.config(text="Check the batch folder and try again.")
            issues = [str(result)]
        else:
            total, count, issues = result
            label = "protected" if write else "ready"
            self.status.config(text=f"{count} of {total} register rows {label}   |   {len(issues)} issues")
            if count and not write:
                self.run.config(state="normal", text=f"Protect {count} PDF{'s' if count != 1 else ''}")
            if write and count:
                self.open.config(state="normal")
        self.notes.config(state="normal")
        self.notes.insert("end", "\n".join(issues))
        self.notes.config(state="disabled")


if __name__ == "__main__":
    if sys.argv[1:] == ["--test-encryption"]:
        from verify_batch import verify_batch
        verify_batch()
        sys.exit(0)
    root = tk.Tk()
    window = Window(root)
    if len(sys.argv) == 3 and sys.argv[1] == "--test-preview":
        from time import monotonic
        deadline = monotonic() + 45
        window.folder = Path(sys.argv[2])
        window.start(False)

        def check_preview():
            if window.run.instate(["!disabled"]) or monotonic() >= deadline:
                root.quit()
            else:
                root.after(100, check_preview)

        root.after(100, check_preview)
        root.mainloop()
        passed = window.run.instate(["!disabled"]) and window.status.cget("text").startswith("50 of 50 register rows ready")
        root.destroy()
        sys.exit(0 if passed else 1)
    root.mainloop()
