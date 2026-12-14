import os
import customtkinter as ctk
from tkinter import messagebox
from PIL import Image
import db


class ProductDetailModal(ctk.CTkToplevel):
    """Интерактивное окно быстрого просмотра карточки обуви"""
    def __init__(self, master, item, product_img, on_add_to_cart):
        super().__init__(master)
        self.title(item["name"])
        self.geometry("540x430")
        self.resizable(False, False)
        self.grab_set()

        self.item = item
        self.on_add_to_cart = on_add_to_cart

        container = ctk.CTkFrame(self, fg_color="transparent")
        container.pack(fill="both", expand=True, padx=22, pady=20)

        img_wrap = ctk.CTkFrame(container, height=175, corner_radius=12, fg_color="#FFFFFF", border_width=1, border_color="#E2E8F0")
        img_wrap.pack(fill="x", pady=(0, 14))
        img_wrap.pack_propagate(False)

        if product_img:
            ctk.CTkLabel(img_wrap, text="", image=product_img).pack(expand=True)
        else:
            ctk.CTkLabel(img_wrap, text="👟 Изображение модели", font=ctk.CTkFont(size=16), text_color="gray40").pack(expand=True)

        ctk.CTkLabel(
            container,
            text=item["name"],
            font=ctk.CTkFont(size=20, weight="bold"),
            anchor="w"
        ).pack(fill="x")

        badges_row = ctk.CTkFrame(container, fg_color="transparent")
        badges_row.pack(fill="x", pady=(6, 12))

        for tag_text, bg_c, fg_c in [
            (f"Арт: {item['art']}", ("#F1F5F9", "#334155"), ("#475569", "#CBD5E1")),
            (item["category"], ("#EFF6FF", "#1E3A8A"), ("#2563EB", "#93C5FD")),
            (item["brand"], ("#F0FDFA", "#134E4A"), ("#0D9488", "#5EEAD4")),
            (item["season"], ("#FFF7ED", "#7C2D12"), ("#EA580C", "#FDBA74")),
        ]:
            pill = ctk.CTkLabel(
                badges_row,
                text=f"  {tag_text}  ",
                corner_radius=8,
                fg_color=bg_c,
                text_color=fg_c,
                font=ctk.CTkFont(size=12, weight="bold")
            )
            pill.pack(side="left", padx=(0, 6))

        stock = item.get("stock", 0)
        info_txt = f"Размер: {item['size']} EU   •   Наличие на складе: {stock} шт."
        ctk.CTkLabel(
            container,
            text=info_txt,
            font=ctk.CTkFont(size=14),
            text_color=("#475569", "#94A3B8"),
            anchor="w"
        ).pack(fill="x", pady=(0, 14))

        bottom = ctk.CTkFrame(container, corner_radius=12, fg_color=("#F8FAFC", "#1E293B"))
        bottom.pack(fill="x", side="bottom")

        price_str = f"{item['price']:,} ₽".replace(",", " ")
        ctk.CTkLabel(
            bottom,
            text=price_str,
            font=ctk.CTkFont(size=22, weight="bold"),
            text_color=("#0F172A", "#FFFFFF")
        ).pack(side="left", padx=16, pady=12)

        ctk.CTkButton(
            bottom,
            text="🛒 Добавить в корзину" if stock > 0 else "Нет в наличии",
            height=40,
            width=190,
            font=ctk.CTkFont(size=14, weight="bold"),
            fg_color="#2563EB" if stock > 0 else "gray50",
            hover_color="#1D4ED8",
            state="normal" if stock > 0 else "disabled",
            command=self._add_and_close
        ).pack(side="right", padx=16, pady=12)

    def _add_and_close(self):
        if self.on_add_to_cart:
            self.on_add_to_cart(self.item)
        self.destroy()


class CatalogPage(ctk.CTkFrame):
    def __init__(self, master, search_query="", preset_filter=None, on_add_to_cart=None):
        super().__init__(master, fg_color="transparent")
        self.search_query = search_query.strip().lower()
        self.preset_filter = preset_filter
        self.on_add_to_cart = on_add_to_cart
        self.image_cache = {}
        self.shoes_data = []

        self._init_filter_vars()
        self._build_filter_bar()
        self._build_status_strip()
        self._build_products_area()
        self.reload_from_db()

    def reload_from_db(self):
        try:
            self.shoes_data = db.get_all_shoes()
        except Exception as e:
            self.shoes_data = []
            messagebox.showerror("Ошибка подключения к БД", f"Не удалось загрузить каталог из MS SQL Server:\n{e}")
        self.render_products()

    def _init_filter_vars(self):
        self.size_var = ctk.StringVar(value="Размер")
        self.price_var = ctk.StringVar(value="Стоимость")
        self.cat_var = ctk.StringVar(value="Категория")
        self.brand_var = ctk.StringVar(value="Бренд")
        self.season_var = ctk.StringVar(value="Сезон")
        self.sort_var = ctk.StringVar(value="Сортировка")

        if self.preset_filter in ["Мужская", "Женская", "Детская"]:
            self.cat_var.set(self.preset_filter)
        elif self.preset_filter in ["Лето", "Зима", "Демисезон"]:
            self.season_var.set(self.preset_filter)
        elif self.preset_filter in ["Nike", "Adidas"]:
            self.brand_var.set(self.preset_filter)

    def _build_filter_bar(self):
        """Панель фильтров, сортировки и кнопка сброса (X)"""
        filter_bar = ctk.CTkFrame(
            self,
            corner_radius=12,
            fg_color=("#FFFFFF", "#1E293B"),
            border_width=1,
            border_color=("#E2E8F0", "#334155")
        )
        filter_bar.pack(fill="x", pady=(0, 8))

        ctk.CTkLabel(
            filter_bar,
            text="Фильтры:",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color=("#0F172A", "#F8FAFC")
        ).pack(side="left", padx=(14, 8), pady=10)

        filters_config = [
            (self.size_var, ["Размер", "32", "34", "38", "39", "40", "41", "42", "43"], 105),
            (self.price_var, ["Стоимость", "До 8 000 ₽", "8 000 - 15 000 ₽", "От 15 000 ₽"], 145),
            (self.cat_var, ["Категория", "Мужская", "Женская", "Детская"], 115),
            (self.brand_var, ["Бренд", "Nike", "Adidas", "Timberland", "Vans", "Puma", "Ecco", "Geox", "Ralf Ringer"], 120),
            (self.season_var, ["Сезон", "Лето", "Зима", "Демисезон", "Осень"], 110),
            (self.sort_var, ["Сортировка", "Цена: по возрастанию", "Цена: по убыванию", "Название: А → Я", "Название: Я → А"], 175),
        ]

        for var, values, w in filters_config:
            menu = ctk.CTkOptionMenu(
                filter_bar,
                variable=var,
                values=values,
                width=w,
                corner_radius=8,
                command=lambda _: self.render_products()
            )
            menu.pack(side="left", padx=4, pady=10)

        reset_btn = ctk.CTkButton(
            filter_bar,
            text="✖",
            width=36,
            corner_radius=8,
            fg_color="#EF4444",
            hover_color="#DC2626",
            command=self.reset_filters
        )
        reset_btn.pack(side="right", padx=12, pady=10)

    def _build_status_strip(self):
        strip = ctk.CTkFrame(self, fg_color="transparent")
        strip.pack(fill="x", pady=(0, 6))

        self.count_label = ctk.CTkLabel(
            strip,
            text="Найдено моделей: 0",
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color=("#64748B", "#94A3B8")
        )
        self.count_label.pack(side="left", padx=4)

        ctk.CTkLabel(
            strip,
            text="Нажмите на карточку товара для подробного просмотра",
            font=ctk.CTkFont(size=12),
            text_color=("#94A3B8", "#64748B")
        ).pack(side="right", padx=4)

    def _build_products_area(self):
        self.products_scroll = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.products_scroll.pack(fill="both", expand=True)

        for i in range(3):
            self.products_scroll.columnconfigure(i, weight=1, uniform="prod_col")

    def reset_filters(self):
        self.search_query = ""
        self.size_var.set("Размер")
        self.price_var.set("Стоимость")
        self.cat_var.set("Категория")
        self.brand_var.set("Бренд")
        self.season_var.set("Сезон")
        self.sort_var.set("Сортировка")
        self.render_products()

    def update_search(self, new_query):
        self.search_query = new_query.strip().lower()
        self.render_products()

    def _get_product_image(self, item):
        """Загружает и масштабирует изображение товара с сохранением пропорций"""
        item_id = item["id"]
        if item_id in self.image_cache:
            return self.image_cache[item_id]

        base_dir = os.path.dirname(os.path.abspath(__file__))

        candidates = []
        if item.get("image"):
            candidates.append(item["image"])
            candidates.append(os.path.join(base_dir, item["image"]))

        for ext in ("png", "jpg", "jpeg", "webp"):
            candidates.append(os.path.join(base_dir, "images", f"{item_id}.{ext}"))

        img_path = next((p for p in candidates if os.path.exists(p)), None)
        if not img_path:
            return None

        try:
            pil_img = Image.open(img_path).convert("RGBA")
            max_w, max_h = 195, 125
            ratio = min(max_w / pil_img.width, max_h / pil_img.height)
            new_size = (max(1, int(pil_img.width * ratio)), max(1, int(pil_img.height * ratio)))

            ctk_img = ctk.CTkImage(light_image=pil_img, dark_image=pil_img, size=new_size)
            self.image_cache[item_id] = ctk_img
            return ctk_img
        except Exception as e:
            print(f"Ошибка загрузки {img_path}: {e}")
            return None

    def render_products(self):
        for widget in self.products_scroll.winfo_children():
            widget.destroy()

        sel_size = self.size_var.get()
        sel_price = self.price_var.get()
        sel_cat = self.cat_var.get()
        sel_brand = self.brand_var.get()
        sel_season = self.season_var.get()
        sel_sort = self.sort_var.get()

        filtered = []
        for item in self.shoes_data:
            if self.search_query and (
                self.search_query not in item["name"].lower()
                and self.search_query not in item["art"].lower()
            ):
                continue
            if sel_size != "Размер" and str(item["size"]) != sel_size:
                continue
            if sel_cat != "Категория" and item["category"] != sel_cat:
                continue
            if sel_brand != "Бренд" and item["brand"] != sel_brand:
                continue
            if sel_season != "Сезон" and item["season"] != sel_season:
                continue
            if sel_price == "До 8 000 ₽" and item["price"] >= 8000:
                continue
            if sel_price == "8 000 - 15 000 ₽" and not (8000 <= item["price"] <= 15000):
                continue
            if sel_price == "От 15 000 ₽" and item["price"] <= 15000:
                continue
            filtered.append(item)

        if sel_sort == "Цена: по возрастанию":
            filtered.sort(key=lambda x: x["price"])
        elif sel_sort == "Цена: по убыванию":
            filtered.sort(key=lambda x: x["price"], reverse=True)
        elif sel_sort == "Название: А → Я":
            filtered.sort(key=lambda x: x["name"].lower())
        elif sel_sort == "Название: Я → А":
            filtered.sort(key=lambda x: x["name"].lower(), reverse=True)

        self.count_label.configure(text=f"Найдено моделей: {len(filtered)}")

        if not filtered:
            empty_box = ctk.CTkFrame(
                self.products_scroll,
                corner_radius=14,
                fg_color=("#FFFFFF", "#1E293B"),
                border_width=1,
                border_color=("#E2E8F0", "#334155")
            )
            empty_box.grid(row=0, column=0, columnspan=3, pady=40, padx=60, sticky="ew")
            ctk.CTkLabel(
                empty_box,
                text="🔍 По вашему запросу товаров не найдено",
                font=ctk.CTkFont(size=17, weight="bold")
            ).pack(pady=(24, 6))
            ctk.CTkLabel(
                empty_box,
                text="Попробуйте изменить параметры фильтрации или сбросить поиск.",
                font=ctk.CTkFont(size=13),
                text_color="gray"
            ).pack(pady=(0, 14))
            ctk.CTkButton(empty_box, text="Сбросить фильтры", command=self.reset_filters).pack(pady=(0, 22))
            return

        for idx, item in enumerate(filtered):
            row, col = divmod(idx, 3)
            self._create_card(item, row, col)

    def _handle_add_click(self, item, btn):
        if self.on_add_to_cart:
            self.on_add_to_cart(item)
            btn.configure(text="✓ Добавлено", fg_color="#16A34A", hover_color="#15803D")
            self.after(900, lambda: btn.configure(text="🛒 В корзину", fg_color="#2563EB", hover_color="#1D4ED8") if btn.winfo_exists() else None)

    def _create_card(self, item, row, col):
        """Карточка товара с бейджами категории/сезона, hover-рамкой и мгновенным откликом кнопки"""
        card = ctk.CTkFrame(
            self.products_scroll,
            corner_radius=14,
            fg_color=("#FFFFFF", "#1E293B"),
            border_width=1,
            border_color=("#E2E8F0", "#334155")
        )
        card.grid(row=row, column=col, padx=9, pady=9, sticky="nsew")

        # Контейнер под фото + плавающий бейдж сезона
        img_box = ctk.CTkFrame(card, height=145, corner_radius=10, fg_color="#FFFFFF")
        img_box.pack(fill="x", padx=12, pady=(12, 8))
        img_box.pack_propagate(False)

        product_img = self._get_product_image(item)
        if product_img:
            img_lbl = ctk.CTkLabel(img_box, text="", image=product_img, cursor="hand2")
            img_lbl.pack(expand=True)
            img_lbl.bind("<Button-1>", lambda e, i=item, im=product_img: ProductDetailModal(self, i, im, self.on_add_to_cart))
        else:
            img_lbl = ctk.CTkLabel(
                img_box,
                text="👟 Нет фото",
                text_color="gray40",
                font=ctk.CTkFont(size=14),
                cursor="hand2"
            )
            img_lbl.pack(expand=True)
            img_lbl.bind("<Button-1>", lambda e, i=item: ProductDetailModal(self, i, None, self.on_add_to_cart))

        # Бейдж сезона поверх фото
        season_badge = ctk.CTkLabel(
            img_box,
            text=f" {item['season']} ",
            corner_radius=6,
            fg_color="#EFF6FF",
            text_color="#2563EB",
            font=ctk.CTkFont(size=11, weight="bold")
        )
        season_badge.place(x=8, y=8)

        # Название (кликабельное для открытия карточки)
        name_lbl = ctk.CTkLabel(
            card,
            text=item["name"],
            font=ctk.CTkFont(size=15, weight="bold"),
            text_color=("#0F172A", "#F8FAFC"),
            anchor="w",
            cursor="hand2"
        )
        name_lbl.pack(fill="x", padx=14)
        name_lbl.bind("<Button-1>", lambda e, i=item, im=product_img: ProductDetailModal(self, i, im, self.on_add_to_cart))

        # Артикул, размер и остаток
        stock = item.get("stock", 0)
        stock_txt = f"В наличии: {stock} шт." if stock > 0 else "Нет в наличии"
        stock_col = ("#16A34A", "#4ADE80") if stock > 2 else (("#D97706", "#FBBF24") if stock > 0 else ("#DC2626", "#F87171"))

        meta_row = ctk.CTkFrame(card, fg_color="transparent")
        meta_row.pack(fill="x", padx=14, pady=(2, 8))

        ctk.CTkLabel(
            meta_row,
            text=f"Арт: {item['art']}  •  Р. {item['size']}",
            font=ctk.CTkFont(size=12),
            text_color=("#64748B", "#94A3B8")
        ).pack(side="left")

        ctk.CTkLabel(
            meta_row,
            text=stock_txt,
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color=stock_col
        ).pack(side="right")

        # Цена и кнопка добавления в корзину
        bottom = ctk.CTkFrame(card, fg_color="transparent")
        bottom.pack(fill="x", padx=14, pady=(0, 14))

        ctk.CTkLabel(
            bottom,
            text=f"{item['price']:,} ₽".replace(",", " "),
            font=ctk.CTkFont(size=17, weight="bold"),
            text_color=("#0F172A", "#FFFFFF")
        ).pack(side="left")

        btn_state = "normal" if stock > 0 else "disabled"
        add_btn = ctk.CTkButton(
            bottom,
            text="🛒 В корзину" if stock > 0 else "Закончился",
            width=112,
            height=34,
            corner_radius=8,
            font=ctk.CTkFont(size=13, weight="bold"),
            fg_color="#2563EB" if stock > 0 else "gray50",
            hover_color="#1D4ED8",
            state=btn_state
        )
        add_btn.configure(command=lambda i=item, b=add_btn: self._handle_add_click(i, b))
        add_btn.pack(side="right")

        # Подсветка рамки карточки при наведении
        card.bind("<Enter>", lambda e, c=card: c.configure(border_color="#3B82F6"))
        card.bind("<Leave>", lambda e, c=card: c.configure(border_color=("#E2E8F0", "#334155")))
