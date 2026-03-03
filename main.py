import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import os
import shutil
from datetime import datetime
import threading

# ─── File Category Rules ─────────────────────────────────────────
FILE_CATEGORIES = {
    "Images":    [".jpg", ".jpeg", ".png", ".gif", ".bmp", ".svg", ".webp"],
    "Videos":    [".mp4", ".mkv", ".avi", ".mov", ".wmv", ".flv"],
    "Documents": [".pdf", ".doc", ".docx", ".txt", ".pptx", ".xlsx", ".csv"],
    "Audio":     [".mp3", ".wav", ".aac", ".flac", ".ogg"],
    "Archives":  [".zip", ".rar", ".tar", ".gz", ".7z"],
    "Code":      [".py", ".js", ".html", ".css", ".cpp", ".c", ".java", ".ts"],
    "Others":    []
}

def get_category(extension):
    for category, extensions in FILE_CATEGORIES.items():
        if extension.lower() in extensions:
            return category
    return "Others"

# ─── Core Logic ──────────────────────────────────────────────────
class FileOrganizer:
    def __init__(self):
        self.history = []  # For undo

    def organize(self, folder_path, log_callback):
        moved, errors, batch = 0, 0, []
        for filename in os.listdir(folder_path):
            src = os.path.join(folder_path, filename)
            if os.path.isdir(src) or filename.startswith("."):
                continue
            _, ext = os.path.splitext(filename)
            category = get_category(ext)
            dest_folder = os.path.join(folder_path, category)
            os.makedirs(dest_folder, exist_ok=True)
            dst = os.path.join(dest_folder, filename)
            if os.path.exists(dst):
                base, extension = os.path.splitext(filename)
                dst = os.path.join(dest_folder, f"{base}_{datetime.now().strftime('%H%M%S')}{extension}")
            try:
                shutil.move(src, dst)
                batch.append((dst, src))
                log_callback(f"✅ Moved: {filename}  →  {category}/")
                moved += 1
            except Exception as e:
                log_callback(f"❌ Error: {filename}: {e}")
                errors += 1
        if batch:
            self.history.append(batch)
        log_callback(f"\n🎉 Done! {moved} files organized, {errors} errors.")

    def undo_last(self, log_callback):
        if not self.history:
            log_callback("⚠️ Nothing to undo.")
            return
        for dst, src in self.history.pop():
            try:
                shutil.move(dst, src)
                log_callback(f"↩️ Restored: {os.path.basename(src)}")
            except Exception as e:
                log_callback(f"❌ Undo error: {e}")
        log_callback("✅ Undo complete!")

    def preview(self, folder_path):
        result = []
        for filename in os.listdir(folder_path):
            src = os.path.join(folder_path, filename)
            if os.path.isdir(src) or filename.startswith("."):
                continue
            _, ext = os.path.splitext(filename)
            result.append((filename, get_category(ext)))
        return result

# ─── GUI ─────────────────────────────────────────────────────────
class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.organizer = FileOrganizer()
        self.selected_folder = tk.StringVar(value="No folder selected")
        self.title("🗂️ File Organizer")
        self.geometry("750x560")
        self.resizable(False, False)
        self.configure(bg="#1e1e2e")
        self._build_ui()

    def _build_ui(self):
        # Header
        header = tk.Frame(self, bg="#313244", pady=12)
        header.pack(fill="x")
        tk.Label(header, text="🗂️  File Organizer", font=("Segoe UI", 18, "bold"),
                 bg="#313244", fg="#cdd6f4").pack()
        tk.Label(header, text="Organize your messy folders in one click",
                 font=("Segoe UI", 10), bg="#313244", fg="#a6adc8").pack()

        # Folder row
        ft = tk.Frame(self, bg="#1e1e2e", pady=14, padx=20)
        ft.pack(fill="x")
        tk.Label(ft, text="Folder:", font=("Segoe UI", 10, "bold"),
                 bg="#1e1e2e", fg="#cdd6f4").pack(side="left")
        tk.Label(ft, textvariable=self.selected_folder, font=("Segoe UI", 9),
                 bg="#1e1e2e", fg="#89b4fa", width=50, anchor="w").pack(side="left", padx=8)
        tk.Button(ft, text="Browse", command=self.browse_folder,
                  bg="#89b4fa", fg="#1e1e2e", font=("Segoe UI", 9, "bold"),
                  relief="flat", padx=10, cursor="hand2").pack(side="right")

        # Table
        frame_table = tk.Frame(self, bg="#1e1e2e", padx=20)
        frame_table.pack(fill="both", expand=True)
        cols = ("File Name", "Category")
        self.tree = ttk.Treeview(frame_table, columns=cols, show="headings", height=10)
        for col in cols:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=320 if col == "File Name" else 140)
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", background="#313244", foreground="#cdd6f4",
                        fieldbackground="#313244", rowheight=24)
        style.configure("Treeview.Heading", background="#45475a", foreground="#cdd6f4")
        sb = ttk.Scrollbar(frame_table, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=sb.set)
        self.tree.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")

        # Buttons
        fb = tk.Frame(self, bg="#1e1e2e", pady=12, padx=20)
        fb.pack(fill="x")
        bs = {"font": ("Segoe UI", 10, "bold"), "relief": "flat", "padx": 16, "pady": 6, "cursor": "hand2"}
        tk.Button(fb, text="🔍 Preview",   command=self.preview,  bg="#a6e3a1", fg="#1e1e2e", **bs).pack(side="left", padx=4)
        tk.Button(fb, text="⚡ Organize!", command=self.organize, bg="#89b4fa", fg="#1e1e2e", **bs).pack(side="left", padx=4)
        tk.Button(fb, text="↩️ Undo Last", command=self.undo,    bg="#f38ba8", fg="#1e1e2e", **bs).pack(side="left", padx=4)
        tk.Button(fb, text="🗑️ Clear Log", command=self.clear_log,bg="#45475a", fg="#cdd6f4", **bs).pack(side="right", padx=4)

        # Log
        fl = tk.Frame(self, bg="#1e1e2e", padx=20, pady=4)
        fl.pack(fill="x")
        tk.Label(fl, text="Activity Log", font=("Segoe UI", 9, "bold"),
                 bg="#1e1e2e", fg="#a6adc8").pack(anchor="w")
        self.log = tk.Text(fl, height=6, bg="#181825", fg="#a6e3a1",
                           font=("Consolas", 9), relief="flat", state="disabled", wrap="word")
        self.log.pack(fill="x")

    def browse_folder(self):
        folder = filedialog.askdirectory()
        if folder:
            self.selected_folder.set(folder)
            self.preview()

    def preview(self):
        folder = self.selected_folder.get()
        if not os.path.isdir(folder):
            messagebox.showwarning("No Folder", "Please select a valid folder first.")
            return
        self.tree.delete(*self.tree.get_children())
        data = self.organizer.preview(folder)
        if not data:
            self.log_message("⚠️ No files found.")
            return
        for filename, category in data:
            self.tree.insert("", "end", values=(filename, category))
        self.log_message(f"👁️ Preview — {len(data)} files found.")

    def organize(self):
        folder = self.selected_folder.get()
        if not os.path.isdir(folder):
            messagebox.showwarning("No Folder", "Please select a valid folder first.")
            return
        if not messagebox.askyesno("Confirm", f"Organize all files in:\n{folder}?"):
            return
        threading.Thread(target=lambda: [self.organizer.organize(folder, self.log_message), self.preview()], daemon=True).start()

    def undo(self):
        self.organizer.undo_last(self.log_message)
        self.preview()

    def clear_log(self):
        self.log.config(state="normal")
        self.log.delete("1.0", "end")
        self.log.config(state="disabled")

    def log_message(self, msg):
        self.log.config(state="normal")
        self.log.insert("end", msg + "\n")
        self.log.see("end")
        self.log.config(state="disabled")

if __name__ == "__main__":
    App().mainloop()


