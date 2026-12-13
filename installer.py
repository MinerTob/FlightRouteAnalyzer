import os
import shutil
import sys
import tempfile
import threading
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk
from zipfile import ZipFile

payload = Path(getattr(sys, "_MEIPASS", Path(__file__).parent)) / "payload.zip"
default = Path(os.environ["LOCALAPPDATA"]) / "Programs" / "Flight Route Analyzer 0.6.2"

def install(target):
    target.parent.mkdir(parents=True, exist_ok=True)
    if target.exists():
        raise FileExistsError("目标目录已存在，请选择新目录。")
    staging = Path(tempfile.mkdtemp(dir=target.parent))
    try:
        with ZipFile(payload) as archive:
            archive.extractall(staging)
        staging.rename(target)
    finally:
        if staging.exists():
            shutil.rmtree(staging)

if len(sys.argv) == 3 and sys.argv[1] == "--test-install":
    install(Path(sys.argv[2]))
    sys.exit()

root = tk.Tk()
root.title("Flight Route Analyzer 安装向导")
root.geometry("720x430")
root.minsize(660, 430)
root.configure(bg="#0e2035")
assets = payload.parent
root.iconbitmap(str(assets / "flight.ico"))
style = ttk.Style(root)
style.theme_use("clam")
style.configure("TFrame", background="#122e48")
style.configure("TLabel", background="#122e48", foreground="#eff8ff", font=("Microsoft YaHei UI", 10))
style.configure("TButton", padding=(15, 8), font=("Microsoft YaHei UI", 10))
style.configure("Primary.TButton", foreground="#092638", background="#66dafa")
style.map("Primary.TButton", background=[("active", "#a2ecff")])
style.configure("Horizontal.TProgressbar", background="#63dbff", troughcolor="#203f5a")
hero = tk.Frame(root, bg="#0e2035", padx=26, pady=18)
hero.pack(fill="x")
logo = tk.PhotoImage(file=str(assets / "flight.png"))
tk.Label(hero, image=logo, bg="#0e2035").pack(side="left", padx=(0, 14))
head = tk.Frame(hero, bg="#0e2035")
head.pack(side="left")
tk.Label(head, text="Flight Route Analyzer", font=("Segoe UI", 23, "bold"),
         bg="#0e2035", fg="#eff8ff").pack(anchor="w")
tk.Label(head, text="航路分析工具   /   Windows x64   /   0.6.2", font=("Microsoft YaHei UI", 10),
         bg="#0e2035", fg="#68d7f6").pack(anchor="w")
panel = ttk.Frame(root, padding=(26, 20))
panel.pack(fill="both", expand=True, padx=16, pady=(0, 16))
ttk.Label(panel, text="选择安装位置", font=("Microsoft YaHei UI", 16, "bold")).pack(anchor="w")
ttk.Label(panel, text="离线安装，使用当前用户权限。请选择一个新目录。").pack(anchor="w", pady=(6, 12))
folder = tk.StringVar(value=str(default))
row = ttk.Frame(panel)
row.pack(fill="x")
entry = ttk.Entry(row, textvariable=folder)
entry.pack(side="left", fill="x", expand=True)

def browse():
    parent = filedialog.askdirectory()
    if parent:
        folder.set(str(Path(parent) / default.name))

picker = ttk.Button(row, text="浏览…", command=browse)
picker.pack(side="left", padx=(8, 0))
status = tk.StringVar(value="")
ttk.Label(panel, textvariable=status).pack(anchor="w", pady=(10, 2))
progress = ttk.Progressbar(panel, mode="indeterminate")
progress.pack(fill="x")

def done(target, error):
    progress.stop()
    if error:
        root.protocol("WM_DELETE_WINDOW", root.destroy)
        for widget in (entry, picker, button):
            widget.configure(state="normal")
        status.set("安装未完成")
        messagebox.showerror("安装失败", str(error))
    else:
        root.protocol("WM_DELETE_WINDOW", root.destroy)
        status.set("安装完成。可运行程序，或关闭此向导。")
        progress.configure(mode="determinate", value=100)
        button.configure(text="运行程序", state="normal",
                         command=lambda: launch(target))

def launch(target):
    os.startfile(target / "FlightRouteAnalyzer.exe")
    root.destroy()

def begin():
    if not folder.get().strip() or not Path(folder.get()).is_absolute():
        messagebox.showerror("安装目录", "请输入完整的安装路径。")
        return
    target = Path(folder.get())
    for widget in (entry, picker, button):
        widget.configure(state="disabled")
    root.protocol("WM_DELETE_WINDOW", lambda: None)
    status.set("正在解压和安装…")
    progress.start(12)

    def worker():
        try:
            install(target)
        except Exception as error:
            root.after(0, done, target, error)
        else:
            root.after(0, done, target, None)

    threading.Thread(target=worker, daemon=True).start()

button = ttk.Button(panel, text="安装", command=begin, style="Primary.TButton")
button.pack(anchor="e", pady=10)
root.mainloop()
