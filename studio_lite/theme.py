import os
import tkinter as tk
from tkinter import ttk


def set_window_icon(window):
    """Устанавливает иконку для окна. Ищет app.ico или app.png в assets/."""
    try:
        ico_path = os.path.join("assets", "app.ico")
        if os.name == 'nt' and os.path.exists(ico_path):
            window.iconbitmap(ico_path)
            return
        png_path = os.path.join("assets", "app.png")
        if os.path.exists(png_path):
            window._icon_img = tk.PhotoImage(file=png_path)
            window.iconphoto(True, window._icon_img)
    except Exception as e:
        print(f"Не удалось загрузить иконку: {e}")


def apply_theme(root, dark=True):
    style = ttk.Style(root)
    try:
        style.theme_use("clam")
    except tk.TclError:
        pass

    if dark:
        bg = "#2b2b2b"
        fg = "#e0e0e0"
        field_bg = "#3c3c3c"
        accent = "#4a7dbd"
        sel_bg = "#4a7dbd"
        sel_fg = "#ffffff"
        root.configure(bg=bg)
        style.configure(".", background=bg, foreground=fg, fieldbackground=field_bg, bordercolor="#555555")
        style.configure("TFrame", background=bg)
        style.configure("TLabel", background=bg, foreground=fg)
        style.configure("TLabelframe", background=bg, foreground=fg, bordercolor="#555555")
        style.configure("TLabelframe.Label", background=bg, foreground="#ffffff")
        style.configure("TButton", background="#444444", foreground=fg, bordercolor="#555555", focuscolor=accent)
        style.map("TButton", background=[("active", "#555555")])
        style.configure("TEntry", fieldbackground=field_bg, foreground=fg, bordercolor="#555555")
        style.configure("TCombobox", fieldbackground=field_bg, foreground=fg, bordercolor="#555555", arrowcolor=fg)
        style.map("TCombobox", fieldbackground=[("readonly", field_bg)], foreground=[("readonly", fg)])
        style.configure("Treeview", background="#333333", fieldbackground="#333333", foreground=fg,
                        bordercolor="#555555")
        style.map("Treeview", background=[("selected", sel_bg)], foreground=[("selected", sel_fg)])
        style.configure("Treeview.Heading", background="#444444", foreground=fg)
        style.configure("TScrollbar", background="#444444", troughcolor=bg, bordercolor="#555555", arrowcolor=fg)
        style.configure("TPanedwindow", background=bg)
        style.configure("Sash", background="#555555")
    else:
        style.configure(".", background="#f0f0f0", foreground="#000000", fieldbackground="#ffffff")
        style.configure("TFrame", background="#f0f0f0")
        style.configure("TLabel", background="#f0f0f0", foreground="#000000")
        style.configure("TLabelframe", background="#f0f0f0")
        style.configure("TLabelframe.Label", background="#f0f0f0")
        style.configure("TButton", background="#e1e1e1")
        style.configure("TEntry", fieldbackground="#ffffff", foreground="#000000")
        style.configure("TCombobox", fieldbackground="#ffffff", foreground="#000000")
        style.configure("Treeview", background="#ffffff", foreground="#000000")
        style.configure("Treeview.Heading", background="#e1e1e1")
        style.configure("TPanedwindow", background="#f0f0f0")

    for widget in root.winfo_children():
        _apply_theme_recursive(widget, dark)


def _apply_theme_recursive(widget, dark):
    bg = "#2b2b2b" if dark else "#ffffff"
    fg = "#e0e0e0" if dark else "#000000"
    field_bg = "#3c3c3c" if dark else "#ffffff"

    if isinstance(widget, tk.Text):
        widget.configure(bg=field_bg, fg=fg, insertbackground=fg,
                         highlightbackground="#555555", highlightcolor="#4a7dbd",
                         relief="solid", borderwidth=1)
    elif isinstance(widget, tk.Listbox):
        widget.configure(bg=field_bg, fg=fg, selectbackground="#4a7dbd", selectforeground="#ffffff")
    elif isinstance(widget, tk.Canvas):
        widget.configure(bg=bg)

    for child in widget.winfo_children():
        _apply_theme_recursive(child, dark)
