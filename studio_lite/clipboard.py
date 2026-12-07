import os
import tkinter as tk


def enable_copy_paste(widget):
    """Включает горячие клавиши и контекстное меню для Text и Entry."""

    def on_ctrl_key(event):
        kc = event.keycode
        is_shift = bool(event.state & 0x0001)

        if kc == 67:  # C
            widget.event_generate("<<Copy>>")
            return "break"
        elif kc == 86:  # V
            widget.event_generate("<<Paste>>")
            return "break"
        elif kc == 88:  # X
            widget.event_generate("<<Cut>>")
            return "break"
        elif kc == 65:  # A
            widget.event_generate("<<SelectAll>>")
            return "break"
        elif kc == 90:  # Z
            widget.event_generate("<<Undo>>")
            return "break"
        elif kc == 89:  # Y
            widget.event_generate("<<Redo>>")
            return "break"
        elif kc == 77:  # M
            if is_shift:
                widget.insert("insert", "-%m")
            else:
                widget.insert("insert", "%m")
            widget.see("insert")
            return "break"
        elif 48 <= kc <= 57:  # Цифры 0-9
            roman_nums = {
                48: "X", 49: "I", 50: "II", 51: "III", 52: "IV",
                53: "V", 54: "VI", 55: "VII", 56: "VIII", 57: "IX"
            }
            roman = roman_nums.get(kc)
            if roman:
                widget.insert("insert", roman)
                widget.see("insert")
            return "break"

    widget.bind("<Control-KeyPress>", on_ctrl_key)

    if os.name != 'nt':
        widget.bind("<Command-c>", lambda e: widget.event_generate("<<Copy>>"))
        widget.bind("<Command-v>", lambda e: widget.event_generate("<<Paste>>"))
        widget.bind("<Command-x>", lambda e: widget.event_generate("<<Cut>>"))
        widget.bind("<Command-a>", lambda e: widget.event_generate("<<SelectAll>>"))
        widget.bind("<Command-z>", lambda e: widget.event_generate("<<Undo>>"))
        widget.bind("<Command-y>", lambda e: widget.event_generate("<<Redo>>"))

        def on_cmd_m(event):
            if bool(event.state & 0x0001):
                widget.insert("insert", "-%m")
            else:
                widget.insert("insert", "%m")
            widget.see("insert")
            return "break"

        widget.bind("<Command-m>", on_cmd_m)

    if isinstance(widget, tk.Text):
        try:
            widget.configure(undo=True, autoseparators=True, maxundo=-1)
        except tk.TclError:
            pass

    def show_menu(event):
        menu = tk.Menu(widget, tearoff=0)
        menu.add_command(label="Отменить", command=lambda: widget.event_generate("<<Undo>>"))
        menu.add_command(label="Повторить", command=lambda: widget.event_generate("<<Redo>>"))
        menu.add_separator()
        menu.add_command(label="Копировать", command=lambda: widget.event_generate("<<Copy>>"))
        menu.add_command(label="Вставить", command=lambda: widget.event_generate("<<Paste>>"))
        menu.add_command(label="Вырезать", command=lambda: widget.event_generate("<<Cut>>"))
        menu.add_separator()
        menu.add_command(label="Выделить всё", command=lambda: widget.event_generate("<<SelectAll>>"))
        menu.tk_popup(event.x_root, event.y_root)

    widget.bind("<Button-3>", show_menu)
    widget.bind("<Button-2>", show_menu)

    def on_tab(event):
        event.widget.tk_focusNext().focus_set()
        return "break"

    def on_shift_tab(event):
        event.widget.tk_focusPrev().focus_set()
        return "break"

    widget.bind("<Tab>", on_tab)
    widget.bind("<Shift-Tab>", on_shift_tab)
