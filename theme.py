from tkinter import ttk

BG_COLOR = "#101012"
CARD_COLOR = "#1a1a1e"
FG_COLOR = "#f2f2f4"
MUTED_COLOR = "#8e8e98"
ACCENT_COLOR = "#3b82f6"

BUTTON_COLORS = {
    "Standard": ("#3b5998", "#4c70ba"),
    "Office":   ("#0f766e", "#14968c"),
    "Coding":   ("#15803d", "#1c9c4c"),
    "Reading":  ("#b45309", "#d4650c"),
    "Movie":    ("#6d28d9", "#813cf0"),
    "Photo":    ("#0284c7", "#0ea5e9"),
    "Video":    ("#db2777", "#ec4899"),
    "Custom":   ("#be185d", "#db2777"),
    "NewMode":  ("#059669", "#10b981"),
    "Reset":    ("#b91c1c", "#dc2626"),
}

SLIDER_COLORS = {
    "brightness": ("#eab308", "#423815"),
    "gamma":      ("#38bdf8", "#163647"),
    "black_lift": ("#a855f7", "#2e1a47"),
    "warmth":     ("#f97316", "#452310"),
    "vibrance":   ("#ec4899", "#45162e"),
    "red":        ("#ef4444", "#451616"),
    "green":      ("#22c55e", "#143d23"),
    "blue":       ("#3b82f6", "#172c4f"),
}

def apply_studio_theme(root):
    root.configure(bg=BG_COLOR)
    style = ttk.Style()
    style.theme_use("clam")

    style.configure("TFrame", background=BG_COLOR)
    style.configure("Card.TFrame", background=CARD_COLOR)
    style.configure("TLabel", background=BG_COLOR, foreground=FG_COLOR, font=("Segoe UI", 9))
    style.configure("Card.TLabel", background=CARD_COLOR, foreground=FG_COLOR, font=("Segoe UI", 9))
    style.configure("Header.TLabel", background=BG_COLOR, foreground=MUTED_COLOR, font=("Segoe UI", 8, "bold"))

    style.configure("TButton", background="#28282e", foreground=FG_COLOR, borderwidth=0, padding=(6, 6), font=("Segoe UI", 9))
    style.map("TButton", background=[("active", ACCENT_COLOR)])
    style.configure("Accent.TButton", background=ACCENT_COLOR, foreground="#ffffff", font=("Segoe UI", 9, "bold"))
    style.map("Accent.TButton", background=[("active", "#2563eb")])

    for name, (bg_c, act_c) in BUTTON_COLORS.items():
        style.configure(f"{name}.TButton", background=bg_c, foreground="#ffffff", font=("Segoe UI", 9, "bold"))
        style.map(f"{name}.TButton", background=[("active", act_c)])

    for key, (thumb_c, trough_c) in SLIDER_COLORS.items():
        style.configure(f"{key}.Horizontal.TScale", background=thumb_c, troughcolor=trough_c)
        style.map(f"{key}.Horizontal.TScale", background=[("active", "#ffffff")])

    style.configure("TEntry", fieldbackground="#0d0d0f", foreground=FG_COLOR, insertcolor=FG_COLOR, borderwidth=0)
    style.configure("TCombobox", fieldbackground=CARD_COLOR, background="#28282e", foreground=FG_COLOR)
    style.map(
        "TCombobox",
        fieldbackground=[("readonly", CARD_COLOR)],
        foreground=[("readonly", FG_COLOR)],
        selectbackground=[("readonly", CARD_COLOR)],
        selectforeground=[("readonly", FG_COLOR)],
    )
