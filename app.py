import os
import threading
from pathlib import Path
from queue import Empty, Queue
import tkinter as tk
from tkinter import filedialog, ttk

from protect import batch
from demo import create_demo


class Window:
    def __init__(self, root):
        self.root = root
        self.folder = None
        self.messages = Queue()
        root.title("PDF Protect")
        root.minsize(560, 340)
        panel = ttk.Frame(root, padding=22)
        panel.pack(expand=True, fill="both")
        ttk.Label(panel, text="PDF Protect", font=("Segoe UI", 20, "bold")).pack(anchor="w")
        self.choose = ttk.Button(panel, text="Choose batch folder…", command=self.select)
        self.choose.pack(anchor="w", pady=8)
        self.demo = ttk.Button(panel, text="Create test batch…", command=self.sample)
        self.demo.pack(anchor="w", pady=(0, 8))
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

    def sample(self):
        parent = filedialog.askdirectory(title="Where should the demo folder be created?")
        if parent:
            try:
                self.folder = create_demo(parent)
            except OSError as error:
                self.status.config(text=str(error))
                return
            self.path.config(text=str(self.folder))
            self.start(False)

    def select(self):
        chosen = filedialog.askdirectory(title="Choose batch folder")
        if chosen:
            self.folder = Path(chosen)
            self.path.config(text=chosen)
            self.start(False)

    def start(self, write):
        for button in (self.choose, self.demo, self.run, self.open):
            button.config(state="disabled")
        self.root.protocol("WM_DELETE_WINDOW", self.root.bell)
        self.status.config(text="Protecting PDFs…" if write else "Checking register…")
        self.notes.config(state="normal")
        self.notes.delete("1.0", "end")
        self.notes.config(state="disabled")

        def work():
            try:
                self.messages.put(batch(self.folder, write))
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
        self.root.protocol("WM_DELETE_WINDOW", self.root.destroy)
        self.choose.config(state="normal")
        self.demo.config(state="normal")
        if isinstance(result, Exception):
            self.status.config(text="Check the batch folder and try again.")
            issues = [str(result)]
        else:
            total, count, issues = result
            label = "protected" if write else "ready"
            self.status.config(text=f"{count} of {total} register rows {label}   |   {len(issues)} issues")
            if count and not write:
                self.run.config(state="normal", text=f"Protect {count} PDFs")
            if write and count:
                self.open.config(state="normal")
        self.notes.config(state="normal")
        self.notes.insert("end", "\n".join(issues))
        self.notes.config(state="disabled")


if __name__ == "__main__":
    root = tk.Tk()
    Window(root)
    root.mainloop()
