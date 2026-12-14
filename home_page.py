import customtkinter as ctk

CATEGORIES_DESIGN = [
    ("Мужская обувь", "Мужская", "👟", "Кроссовки, ботинки и туфли", ("#EFF6FF", "#1E293B"), ("#DBEAFE", "#2563EB")),
    ("Женская обувь", "Женская", "👠", "Стильные модели на каждый день", ("#FDF2F8", "#1E293B"), ("#FCE7F3", "#DB2777")),
    ("Детская обувь", "Детская", "🧒", "Удобная обувь для детей", ("#F0FDF4", "#1E293B"), ("#DCFCE7", "#16A34A")),
    ("Летняя коллекция", "Лето", "☀️", "Лёгкие дышащие кеды и кроссовки", ("#FFFBEB", "#1E293B"), ("#FEF3C7", "#D97706")),
    ("Зимняя обувь", "Зима", "❄️", "Тёплые ботинки и сапоги", ("#F0F9FF", "#1E293B"), ("#E0F2FE", "#0284C7")),
    ("Демисезон", "Демисезон", "🍂", "Практичные модели на межсезонье", ("#FFF7ED", "#1E293B"), ("#FFEDD5", "#EA580C")),
    ("Бренд Nike", "Nike", "⚡", "Фирменная линейка Air Max и Dunk", ("#F8FAFC", "#1E293B"), ("#E2E8F0", "#3B82F6")),
    ("Бренд Adidas", "Adidas", "🔥", "Классика Forum, Ultraboost, Terrex", ("#F8FAFC", "#1E293B"), ("#E2E8F0", "#0D9488")),
    ("Весь каталог", "Все", "🛍️", "Смотреть все доступные пары", ("#EEF2FF", "#1E1B4B"), ("#E0E7FF", "#4F46E5")),
]


class HomePage(ctk.CTkFrame):
    def __init__(self, master, on_category_select):
        super().__init__(master, fg_color="transparent")
        self.on_category_select = on_category_select
        self._build_ui()

    def _build_ui(self):
        # Приветственный баннер-шапка
        banner = ctk.CTkFrame(
            self,
            corner_radius=16,
            fg_color=("#2563EB", "#1D4ED8"),
            height=96
        )
        banner.pack(fill="x", pady=(2, 16))
        banner.pack_propagate(False)

        left_b = ctk.CTkFrame(banner, fg_color="transparent")
        left_b.pack(side="left", padx=24, pady=14)

        ctk.CTkLabel(
            left_b,
            text="Добро пожаловать в магазин «Шаг вперёд»",
            font=ctk.CTkFont(size=22, weight="bold"),
            text_color="#FFFFFF",
            anchor="w"
        ).pack(anchor="w")

        ctk.CTkLabel(
            left_b,
            text="Выберите категорию ниже или воспользуйтесь быстрым поиском по каталогу",
            font=ctk.CTkFont(size=13),
            text_color="#DBEAFE",
            anchor="w"
        ).pack(anchor="w", pady=(2, 0))

        ctk.CTkButton(
            banner,
            text="Перейти в каталог →",
            font=ctk.CTkFont(size=14, weight="bold"),
            fg_color="#FFFFFF",
            text_color="#1D4ED8",
            hover_color="#EFF6FF",
            corner_radius=10,
            height=40,
            width=185,
            command=lambda: self.on_category_select("Все")
        ).pack(side="right", padx=24)

        # Заголовок сетки
        ctk.CTkLabel(
            self,
            text="Популярные категории и подборки",
            font=ctk.CTkFont(size=18, weight="bold"),
            text_color=("#0F172A", "#F8FAFC")
        ).pack(anchor="w", pady=(0, 10))

        grid_frame = ctk.CTkFrame(self, fg_color="transparent")
        grid_frame.pack(fill="both", expand=True)

        for i in range(3):
            grid_frame.columnconfigure(i, weight=1, uniform="col")
            grid_frame.rowconfigure(i, weight=1, uniform="row")

        for idx, (title_txt, filter_val, icon, subtitle, bg_col, hover_col) in enumerate(CATEGORIES_DESIGN):
            row, col = divmod(idx, 3)
            card = ctk.CTkFrame(
                grid_frame,
                corner_radius=14,
                fg_color=bg_col,
                border_width=1,
                border_color=("#CBD5E1", "#334155"),
                cursor="hand2"
            )
            card.grid(row=row, column=col, padx=8, pady=8, sticky="nsew")

            inner = ctk.CTkFrame(card, fg_color="transparent")
            inner.place(relx=0.5, rely=0.5, anchor="center")

            icon_lbl = ctk.CTkLabel(inner, text=icon, font=ctk.CTkFont(size=30))
            icon_lbl.pack(pady=(0, 4))

            title_lbl = ctk.CTkLabel(
                inner,
                text=title_txt,
                font=ctk.CTkFont(size=17, weight="bold"),
                text_color=("#0F172A", "#F8FAFC")
            )
            title_lbl.pack()

            sub_lbl = ctk.CTkLabel(
                inner,
                text=subtitle,
                font=ctk.CTkFont(size=12),
                text_color=("#64748B", "#94A3B8")
            )
            sub_lbl.pack(pady=(2, 0))

            # Интерактивная подсветка при наведении и клик по всей карточке
            widgets = [card, inner, icon_lbl, title_lbl, sub_lbl]
            for w in widgets:
                w.bind("<Enter>", lambda e, c=card, hc=hover_col: c.configure(fg_color=hc, border_color="#3B82F6"))
                w.bind("<Leave>", lambda e, c=card, bc=bg_col: c.configure(fg_color=bc, border_color=("#CBD5E1", "#334155")))
                w.bind("<Button-1>", lambda e, f=filter_val: self.on_category_select(f))
