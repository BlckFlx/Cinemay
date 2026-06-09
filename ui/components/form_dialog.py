import tkinter as tk
import customtkinter as ctk
from typing import Dict, List, Callable, Optional, Any


class FormField:
    """Tek bir form alanı tanımı."""

    def __init__(
        self,
        key: str,
        label: str,
        field_type: str = "entry",   # "entry" | "checkbox" | "dropdown" | "textarea"
        options: Optional[List[str]] = None,
        required: bool = False,
        placeholder: str = "",
    ):
        self.key = key
        self.label = label
        self.field_type = field_type
        self.options = options or []
        self.required = required
        self.placeholder = placeholder


class FormDialog(ctk.CTkToplevel):
    """
    Generic form dialog.
    fields: List[FormField]
    on_submit: Callable[[dict], None]
    initial_data: dict (düzenleme modu için)
    """

    def __init__(
        self,
        master,
        title: str,
        fields: List[FormField],
        on_submit: Callable[[dict], None],
        initial_data: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(master)
        self.title(title)
        self.resizable(False, False)
        self.grab_set()  # Modal

        self.fields = fields
        self.on_submit = on_submit
        self.initial_data = initial_data or {}
        self._widgets: Dict[str, Any] = {}

        self._build()
        self._center()

    def _build(self):
        self.configure(fg_color="#0a1828")

        title_lbl = ctk.CTkLabel(
            self,
            text=self.title(),
            font=ctk.CTkFont(size=16, weight="bold"),
            text_color="#ffb3b6",
        )
        title_lbl.pack(padx=20, pady=(16, 4))

        form_frame = ctk.CTkFrame(self, fg_color="#0d1c2d", corner_radius=10)
        form_frame.pack(padx=20, pady=8, fill="both", expand=True)

        for field in self.fields:
            row = ctk.CTkFrame(form_frame, fg_color="transparent")
            row.pack(fill="x", padx=12, pady=4)

            lbl_text = field.label + (" *" if field.required else "")
            ctk.CTkLabel(
                row,
                text=lbl_text,
                font=ctk.CTkFont(size=12),
                anchor="w",
                width=140,
            ).pack(side="left")

            widget = self._create_widget(row, field)
            widget.pack(side="left", fill="x", expand=True)
            self._widgets[field.key] = widget

        # ── Buttons ───────────────────────────────────────────────────────────
        btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        btn_frame.pack(padx=20, pady=(4, 16), fill="x")

        ctk.CTkButton(
            btn_frame,
            text="İptal",
            fg_color="#1c2b3c",
            hover_color="#273647",
            command=self.destroy,
            width=100,
        ).pack(side="right", padx=(8, 0))

        ctk.CTkButton(
            btn_frame,
            text="Kaydet",
            fg_color="#e11d48",
            hover_color="#c41038",
            command=self._submit,
            width=100,
        ).pack(side="right")

    def _create_widget(self, parent, field: FormField):
        init_val = self.initial_data.get(field.key, "")

        if field.field_type == "checkbox":
            var = tk.BooleanVar(value=bool(init_val))
            widget = ctk.CTkCheckBox(parent, text="", variable=var)
            widget._var = var
            return widget

        if field.field_type == "dropdown":
            var = ctk.StringVar(value=str(init_val) if init_val else (field.options[0] if field.options else ""))
            widget = ctk.CTkOptionMenu(parent, values=field.options, variable=var)
            widget._var = var
            return widget

        if field.field_type == "textarea":
            widget = ctk.CTkTextbox(parent, height=80)
            if init_val:
                widget.insert("0.0", str(init_val))
            return widget

        if field.field_type == "datetime":
            widget = ctk.CTkEntry(parent, placeholder_text=field.placeholder or "YYYY-MM-DDTHH:MM:SS")
            if init_val:
                widget.insert(0, str(init_val))
            return widget

        # default: entry
        widget = ctk.CTkEntry(parent, placeholder_text=field.placeholder)
        if init_val:
            widget.insert(0, str(init_val))
        return widget

    def _get_value(self, field: FormField):
        widget = self._widgets[field.key]
        if field.field_type == "checkbox":
            return widget._var.get()
        if field.field_type == "dropdown":
            return widget._var.get()
        if field.field_type == "textarea":
            return widget.get("0.0", "end").strip()
        if field.field_type == "datetime":
            return widget.get().strip()
        return widget.get().strip()

    def _submit(self):
        data = {}
        for field in self.fields:
            val = self._get_value(field)
            if field.required and not val and val != False:
                self._show_error(f"'{field.label}' alanı zorunludur.")
                return
            data[field.key] = val if val != "" else None
        self.on_submit(data)
        self.destroy()

    def _show_error(self, msg: str):
        if not hasattr(self, "_error_lbl"):
            self._error_lbl = ctk.CTkLabel(
                self, text="", text_color="#ff6b6b",
                font=ctk.CTkFont(size=11),
            )
            self._error_lbl.pack(pady=(0, 4))
        self._error_lbl.configure(text=f"⚠  {msg}")

    def _center(self):
        self.update_idletasks()
        w, h = self.winfo_width(), self.winfo_height()
        sw = self.winfo_screenwidth()
        sh = self.winfo_screenheight()
        x = (sw - w) // 2
        y = (sh - h) // 2
        self.geometry(f"+{x}+{y}")