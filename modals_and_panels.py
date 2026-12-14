import csv
import customtkinter as ctk
from tkinter import messagebox, filedialog
import db


class ProfileDrawer(ctk.CTkFrame):
    def __init__(self, master, current_user, on_login_success, on_logout, on_open_staff_panel, on_close):
        super().__init__(master, width=320, corner_radius=0, border_width=1, border_color=("gray75", "gray30"))
        self.pack_propagate(False)

        self.current_user = current_user
        self.on_login_success = on_login_success
        self.on_logout = on_logout
        self.on_open_staff_panel = on_open_staff_panel
        self.on_close = on_close
        self.auth_mode = "login"  # "login" или "register"

        self._build_ui()

    def _build_ui(self):
        for w in self.winfo_children():
            w.destroy()

        top_bar = ctk.CTkFrame(self, fg_color="transparent")
        top_bar.pack(fill="x", padx=15, pady=(12, 0))
        ctk.CTkLabel(top_bar, text="Меню профиля", font=ctk.CTkFont(size=15, weight="bold")).pack(side="left")
        ctk.CTkButton(top_bar, text="✖", width=32, fg_color="transparent", text_color=("black", "white"), command=self.on_close).pack(side="right")

        header = ctk.CTkFrame(self, corner_radius=10)
        header.pack(fill="x", padx=15, pady=12)

        role = self.current_user.get("role", "Гость")
        name = self.current_user.get("name", "Гость (Не авторизован)")

        ctk.CTkLabel(header, text=f"👤 {name}", font=ctk.CTkFont(size=16, weight="bold")).pack(anchor="w", padx=12, pady=(10, 2))
        ctk.CTkLabel(header, text=f"Роль: {role}", font=ctk.CTkFont(size=13), text_color="#3B8ED0").pack(anchor="w", padx=12, pady=(0, 10))

        theme_frame = ctk.CTkFrame(self, fg_color="transparent")
        theme_frame.pack(fill="x", padx=15, pady=5)
        ctk.CTkLabel(theme_frame, text="Тема:", font=ctk.CTkFont(size=14)).pack(side="left")

        theme_switch = ctk.CTkSegmentedButton(
            theme_frame,
            values=["Light", "Dark"],
            command=lambda val: ctk.set_appearance_mode(val)
        )
        theme_switch.set(ctk.get_appearance_mode())
        theme_switch.pack(side="right")

        if role == "Гость":
            mode_switch = ctk.CTkSegmentedButton(
                self,
                values=["Вход", "Регистрация"],
                command=self._switch_auth_mode
            )
            mode_switch.set("Вход" if self.auth_mode == "login" else "Регистрация")
            mode_switch.pack(fill="x", padx=15, pady=(10, 5))

            login_box = ctk.CTkFrame(self, corner_radius=10)
            login_box.pack(fill="x", padx=15, pady=8)

            if self.auth_mode == "login":
                ctk.CTkLabel(login_box, text="Авторизация в системе", font=ctk.CTkFont(size=15, weight="bold")).pack(pady=(12, 8))

                self.login_entry = ctk.CTkEntry(login_box, placeholder_text="Логин (client / manager / admin)")
                self.login_entry.pack(fill="x", padx=15, pady=5)

                self.pass_entry = ctk.CTkEntry(login_box, placeholder_text="Пароль (123)", show="*")
                self.pass_entry.pack(fill="x", padx=15, pady=5)

                ctk.CTkButton(login_box, text="Войти", command=self._handle_login).pack(fill="x", padx=15, pady=(10, 15))
                ctk.CTkLabel(
                    self,
                    text="Тестовые аккаунты (БД):\nclient / 123 — Покупатель\nmanager / 123 — Менеджер\nadmin / 123 — Администратор",
                    font=ctk.CTkFont(size=12),
                    text_color="gray"
                ).pack(pady=5)
            else:
                ctk.CTkLabel(login_box, text="Регистрация покупателя", font=ctk.CTkFont(size=15, weight="bold")).pack(pady=(12, 8))

                self.reg_name_entry = ctk.CTkEntry(login_box, placeholder_text="Имя и Фамилия *")
                self.reg_name_entry.pack(fill="x", padx=15, pady=4)

                self.reg_phone_entry = ctk.CTkEntry(login_box, placeholder_text="Телефон (+7 ...)")
                self.reg_phone_entry.pack(fill="x", padx=15, pady=4)

                self.reg_login_entry = ctk.CTkEntry(login_box, placeholder_text="Придумайте логин *")
                self.reg_login_entry.pack(fill="x", padx=15, pady=4)

                self.reg_pass_entry = ctk.CTkEntry(login_box, placeholder_text="Придумайте пароль *", show="*")
                self.reg_pass_entry.pack(fill="x", padx=15, pady=4)

                ctk.CTkButton(
                    login_box,
                    text="Зарегистрироваться",
                    fg_color="#27AE60",
                    hover_color="#1E8449",
                    command=self._handle_register
                ).pack(fill="x", padx=15, pady=(10, 15))
            return

        if role == "Клиент":
            wallet_frame = ctk.CTkFrame(self, corner_radius=10)
            wallet_frame.pack(fill="x", padx=15, pady=8)
            balance_str = f"{self.current_user['balance']:,}".replace(",", " ")
            ctk.CTkLabel(
                wallet_frame,
                text=f"💳 Кошелёк: {balance_str} ₽",
                font=ctk.CTkFont(size=14, weight="bold")
            ).pack(side="left", padx=12, pady=12)
            ctk.CTkButton(wallet_frame, text="+ 5 000 ₽", width=80, command=self._top_up_wallet).pack(side="right", padx=12)

            ctk.CTkButton(
                self,
                text="📦 Мои заказы и статусы",
                height=38,
                command=self._show_my_orders
            ).pack(fill="x", padx=15, pady=6)

        if role in ["Менеджер", "Администратор"]:
            btn_text = "🛠 Панель заказов" if role == "Менеджер" else "⚙ Панель администратора"
            ctk.CTkButton(
                self,
                text=btn_text,
                height=40,
                fg_color="#D35400",
                hover_color="#A04000",
                command=lambda: [self.on_close(), self.on_open_staff_panel()]
            ).pack(fill="x", padx=15, pady=10)

        bottom_frame = ctk.CTkFrame(self, fg_color="transparent")
        bottom_frame.pack(side="bottom", fill="x", padx=15, pady=15)

        ctk.CTkButton(
            bottom_frame,
            text="Удалить аккаунт",
            fg_color="#C0392B",
            hover_color="#922B21",
            width=135,
            command=self._delete_account
        ).pack(side="left")

        ctk.CTkButton(
            bottom_frame,
            text="Выход",
            width=135,
            command=self._handle_logout
        ).pack(side="right")

    def _switch_auth_mode(self, label):
        self.auth_mode = "login" if label == "Вход" else "register"
        self._build_ui()

    def _handle_login(self):
        login = self.login_entry.get().strip()
        pwd = self.pass_entry.get().strip()
        if not login or not pwd:
            messagebox.showwarning("Внимание", "Введите логин и пароль!")
            return

        try:
            user_info = db.authenticate_user(login, pwd)
            if user_info:
                self.on_login_success(user_info)
                self.on_close()
            else:
                messagebox.showerror("Ошибка входа", "Неверный логин или пароль!")
        except Exception as e:
            messagebox.showerror("Ошибка БД", f"Сбой при проверке учётных данных:\n{e}")

    def _handle_register(self):
        full_name = self.reg_name_entry.get().strip()
        phone = self.reg_phone_entry.get().strip()
        login = self.reg_login_entry.get().strip()
        pwd = self.reg_pass_entry.get().strip()

        if not full_name or not login or not pwd:
            messagebox.showwarning("Внимание", "Заполните обязательные поля: Имя, Логин и Пароль!")
            return
        if len(pwd) < 3:
            messagebox.showwarning("Внимание", "Пароль должен содержать минимум 3 символа!")
            return

        try:
            user_info = db.register_user(login=login, password=pwd, full_name=full_name, phone=phone)
            messagebox.showinfo("Успех", f"Аккаунт «{login}» успешно зарегистрирован!")
            self.on_login_success(user_info)
            self.on_close()
        except ValueError as ve:
            messagebox.showerror("Ошибка регистрации", str(ve))
        except Exception as e:
            messagebox.showerror("Ошибка БД", f"Не удалось зарегистрировать пользователя:\n{e}")

    def _top_up_wallet(self):
        try:
            new_bal = db.top_up_balance(self.current_user["id"], 5000)
            self.current_user["balance"] = new_bal
            self._build_ui()
        except Exception as e:
            messagebox.showerror("Ошибка БД", f"Не удалось пополнить баланс:\n{e}")

    def _show_my_orders(self):
        try:
            user_orders = db.get_orders(user_id=self.current_user["id"])
        except Exception as e:
            messagebox.showerror("Ошибка БД", f"Не удалось загрузить историю заказов:\n{e}")
            return

        if not user_orders:
            messagebox.showinfo("Мои заказы", "У вас пока нет оформленных заказов.")
            return
        lines = []
        for o in user_orders:
            lines.append(f"Заказ №{o['order_id']} ({o['created_at']}): {o['items']} — {o['total']} ₽ [{o['status']}]")
        messagebox.showinfo("История заказов", "\n".join(lines))

    def _delete_account(self):
        if messagebox.askyesno("Подтверждение", "Вы уверены, что хотите удалить аккаунт из базы данных?"):
            try:
                db.delete_user_account(self.current_user["id"])
                self.on_logout()
                self.on_close()
            except Exception as e:
                messagebox.showerror("Ошибка БД", f"Не удалось удалить аккаунт:\n{e}")

    def _handle_logout(self):
        self.on_logout()
        self.on_close()


class CartPage(ctk.CTkFrame):
    def __init__(self, master, cart, current_user, on_cart_updated, on_back):
        super().__init__(master, fg_color="transparent")
        self.cart = cart
        self.current_user = current_user
        self.on_cart_updated = on_cart_updated
        self.on_back = on_back
        self._build_ui()

    def _build_ui(self):
        for w in self.winfo_children():
            w.destroy()

        top = ctk.CTkFrame(self, fg_color="transparent")
        top.pack(fill="x", pady=(5, 10))
        ctk.CTkLabel(top, text="🛒 Корзина покупателя", font=ctk.CTkFont(size=20, weight="bold")).pack(side="left")
        ctk.CTkButton(top, text="← Вернуться в каталог", width=160, command=self.on_back).pack(side="right")

        scroll = ctk.CTkScrollableFrame(self)
        scroll.pack(fill="both", expand=True, pady=5)

        if not self.cart:
            ctk.CTkLabel(scroll, text="Корзина пуста. Добавьте обувь из каталога.", font=ctk.CTkFont(size=15)).pack(pady=50)
            return

        total_sum = 0
        for item_id, entry in list(self.cart.items()):
            item = entry["item"]
            qty = entry["qty"]
            subtotal = item["price"] * qty
            total_sum += subtotal

            row = ctk.CTkFrame(scroll)
            row.pack(fill="x", pady=5, padx=5)

            ctk.CTkLabel(row, text=f"{item['name']} (р. {item['size']})", font=ctk.CTkFont(size=15, weight="bold")).pack(side="left", padx=15, pady=12)
            sub_str = f"{subtotal:,}".replace(",", " ")
            ctk.CTkLabel(row, text=f"{sub_str} ₽", font=ctk.CTkFont(size=15)).pack(side="right", padx=15)

            ctk.CTkButton(row, text="+", width=30, command=lambda i=item_id: self._change_qty(i, 1)).pack(side="right", padx=2)
            ctk.CTkLabel(row, text=f"{qty} шт.", width=50).pack(side="right", padx=4)
            ctk.CTkButton(row, text="-", width=30, command=lambda i=item_id: self._change_qty(i, -1)).pack(side="right", padx=2)

        footer = ctk.CTkFrame(self, corner_radius=10)
        footer.pack(fill="x", pady=(10, 0))

        tot_str = f"{total_sum:,}".replace(",", " ")
        ctk.CTkLabel(footer, text=f"Итого к оплате: {tot_str} ₽", font=ctk.CTkFont(size=18, weight="bold")).pack(side="left", padx=20, pady=15)

        ctk.CTkButton(
            footer,
            text="✅ Оформить заказ",
            height=40,
            fg_color="#27AE60",
            hover_color="#1E8449",
            command=lambda: self._checkout(total_sum)
        ).pack(side="right", padx=20, pady=15)

    def _change_qty(self, item_id, delta):
        entry = self.cart[item_id]
        max_stock = entry["item"].get("stock", 99)
        if delta > 0 and entry["qty"] + delta > max_stock:
            messagebox.showwarning("Ограничение склада", f"На складе доступно только {max_stock} шт.")
            return

        entry["qty"] += delta
        if entry["qty"] <= 0:
            del self.cart[item_id]

        if self.current_user.get("role") == "Клиент" and "id" in self.current_user:
            try:
                db.sync_user_cart(self.current_user["id"], self.cart)
            except Exception as e:
                print("Ошибка синхронизации корзины:", e)

        self.on_cart_updated()
        self._build_ui()

    def _checkout(self, total_sum):
        role = self.current_user.get("role", "Гость")
        if role == "Гость":
            messagebox.showwarning("Доступ ограничен", "Для оформления заказа необходимо авторизоваться в профиле!")
            return
        if role != "Клиент":
            messagebox.showwarning("Доступ ограничен", "Оформление покупок доступно только с учетной записи Клиента.")
            return
        if self.current_user["balance"] < total_sum:
            messagebox.showerror("Недостаточно средств", "Пополните кошелёк в боковой панели профиля.")
            return

        try:
            new_id = db.checkout_order(self.current_user["id"], self.cart)
            self.current_user["balance"] -= total_sum
            self.cart.clear()
            self.on_cart_updated()
            messagebox.showinfo("Заказ оформлен", f"Заказ №{new_id} успешно создан и сохранён в БД!")
            self.on_back()
        except Exception as e:
            messagebox.showerror("Ошибка оформления заказа", f"Транзакция отменена:\n{e}")


class StaffPanelPage(ctk.CTkFrame):
    def __init__(self, master, role, on_back):
        super().__init__(master, fg_color="transparent")
        self.role = role
        self.on_back = on_back
        self.editing_shoe_id = None
        self._build_ui()

    def _build_ui(self):
        top = ctk.CTkFrame(self, fg_color="transparent")
        top.pack(fill="x", pady=(5, 5))
        ctk.CTkLabel(top, text=f"Панель управления — {self.role}", font=ctk.CTkFont(size=20, weight="bold")).pack(side="left")
        ctk.CTkButton(top, text="← На главную", width=130, command=self.on_back).pack(side="right")

        tabview = ctk.CTkTabview(self)
        tabview.pack(fill="both", expand=True)

        tab_orders = tabview.add("Управление заказами")
        self._build_orders_tab(tab_orders)

        if self.role == "Администратор":
            tab_products = tabview.add("Каталог товаров (Админ)")
            self._build_products_tab(tab_products)

    def _build_orders_tab(self, parent):
        toolbar = ctk.CTkFrame(parent, fg_color="transparent")
        toolbar.pack(fill="x", padx=5, pady=(2, 5))

        ctk.CTkButton(
            toolbar,
            text="🔄 Обновить список",
            width=150,
            command=self._render_orders_list
        ).pack(side="left")

        ctk.CTkButton(
            toolbar,
            text="📄 Экспорт отчёта (CSV)",
            width=180,
            fg_color="#2B7A78",
            hover_color="#205C5A",
            command=self._export_orders_csv
        ).pack(side="right")

        self.orders_scroll = ctk.CTkScrollableFrame(parent)
        self.orders_scroll.pack(fill="both", expand=True, padx=5, pady=5)
        self._render_orders_list()

    def _render_orders_list(self):
        for w in self.orders_scroll.winfo_children():
            w.destroy()

        try:
            orders = db.get_orders()
        except Exception as e:
            messagebox.showerror("Ошибка БД", f"Не удалось загрузить заказы:\n{e}")
            return

        statuses = ["Принят", "Оплачен", "В пути", "Доставлен", "Отменён"]
        for order in orders:
            row = ctk.CTkFrame(self.orders_scroll)
            row.pack(fill="x", pady=5, padx=5)

            info = f"№{order['order_id']} ({order['created_at']}) | {order['client']} | {order['items']} | {order['total']} ₽"
            ctk.CTkLabel(row, text=info, font=ctk.CTkFont(size=13)).pack(side="left", padx=10, pady=10)

            status_var = ctk.StringVar(value=order["status"])
            menu = ctk.CTkOptionMenu(
                row,
                variable=status_var,
                values=statuses,
                width=130,
                command=lambda val, oid=order["order_id"]: self._change_order_status(oid, val)
            )
            menu.pack(side="right", padx=10)

    def _change_order_status(self, order_id: int, new_status: str):
        try:
            db.update_order_status(order_id, new_status)
        except Exception as e:
            messagebox.showerror("Ошибка БД", f"Не удалось обновить статус заказа:\n{e}")

    def _export_orders_csv(self):
        try:
            orders = db.get_orders()
        except Exception as e:
            messagebox.showerror("Ошибка БД", f"Не удалось получить данные для экспорта:\n{e}")
            return

        filepath = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV файлы", "*.csv")],
            initialfile="otchet_zakazy_shag_vpered.csv",
            title="Сохранить отчёт по заказам"
        )
        if not filepath:
            return

        try:
            with open(filepath, "w", newline="", encoding="utf-8-sig") as f:
                writer = csv.writer(f, delimiter=";")
                writer.writerow(["ID заказа", "Дата создания", "Клиент", "Состав заказа", "Сумма (₽)", "Статус"])
                for o in orders:
                    writer.writerow([o["order_id"], o["created_at"], o["client"], o["items"], o["total"], o["status"]])
            messagebox.showinfo("Экспорт завершён", f"Отчёт успешно сохранён:\n{filepath}")
        except Exception as e:
            messagebox.showerror("Ошибка сохранения", f"Не удалось записать файл:\n{e}")

    def _build_products_tab(self, parent):
        form_top = ctk.CTkFrame(parent)
        form_top.pack(fill="x", padx=5, pady=(5, 2))

        self.name_in = ctk.CTkEntry(form_top, placeholder_text="Название модели", width=210)
        self.name_in.pack(side="left", padx=4, pady=8)

        self.art_in = ctk.CTkEntry(form_top, placeholder_text="Артикул", width=105)
        self.art_in.pack(side="left", padx=4)

        self.cat_in = ctk.CTkOptionMenu(form_top, values=["Мужская", "Женская", "Детская"], width=110)
        self.cat_in.pack(side="left", padx=4)

        self.brand_in = ctk.CTkOptionMenu(
            form_top,
            values=["Nike", "Adidas", "Timberland", "Vans", "Puma", "Ecco", "Geox", "Ralf Ringer"],
            width=115
        )
        self.brand_in.pack(side="left", padx=4)

        self.season_in = ctk.CTkOptionMenu(form_top, values=["Лето", "Зима", "Демисезон", "Осень"], width=115)
        self.season_in.pack(side="left", padx=4)

        form_bot = ctk.CTkFrame(parent)
        form_bot.pack(fill="x", padx=5, pady=(2, 5))

        self.size_in = ctk.CTkEntry(form_bot, placeholder_text="Размер (42)", width=105)
        self.size_in.pack(side="left", padx=4, pady=8)

        self.price_in = ctk.CTkEntry(form_bot, placeholder_text="Цена ₽", width=110)
        self.price_in.pack(side="left", padx=4)

        self.stock_in = ctk.CTkEntry(form_bot, placeholder_text="Остаток (шт.)", width=110)
        self.stock_in.pack(side="left", padx=4)

        self.save_shoe_btn = ctk.CTkButton(form_bot, text="+ Добавить товар", command=self._save_shoe)
        self.save_shoe_btn.pack(side="right", padx=8)

        self.cancel_edit_btn = ctk.CTkButton(
            form_bot,
            text="Отмена",
            width=80,
            fg_color="gray50",
            command=self._reset_shoe_form
        )

        self.prod_scroll = ctk.CTkScrollableFrame(parent)
        self.prod_scroll.pack(fill="both", expand=True, padx=5, pady=5)
        self._render_admin_shoes()

    def _render_admin_shoes(self):
        for w in self.prod_scroll.winfo_children():
            w.destroy()

        try:
            shoes = db.get_all_shoes()
        except Exception as e:
            messagebox.showerror("Ошибка БД", f"Не удалось загрузить каталог:\n{e}")
            return

        for shoe in shoes:
            row = ctk.CTkFrame(self.prod_scroll)
            row.pack(fill="x", pady=3)
            txt = f"[{shoe['art']}] {shoe['name']} ({shoe['category']}, {shoe['brand']}, {shoe['season']}) — р.{shoe['size']} — {shoe['price']} ₽ (ост: {shoe['stock']})"
            ctk.CTkLabel(row, text=txt).pack(side="left", padx=10, pady=6)

            ctk.CTkButton(
                row,
                text="Удалить",
                width=75,
                fg_color="#C0392B",
                command=lambda s=shoe: self._delete_shoe(s)
            ).pack(side="right", padx=(4, 10))

            ctk.CTkButton(
                row,
                text="Изменить",
                width=85,
                fg_color="#2980B9",
                command=lambda s=shoe: self._start_edit_shoe(s)
            ).pack(side="right", padx=4)

    def _start_edit_shoe(self, shoe):
        self.editing_shoe_id = shoe["id"]
        self.name_in.delete(0, "end")
        self.name_in.insert(0, shoe["name"])
        self.art_in.delete(0, "end")
        self.art_in.insert(0, shoe["art"])
        self.cat_in.set(shoe["category"])
        self.brand_in.set(shoe["brand"])
        self.season_in.set(shoe["season"])
        self.size_in.delete(0, "end")
        self.size_in.insert(0, str(shoe["size"]))
        self.price_in.delete(0, "end")
        self.price_in.insert(0, str(shoe["price"]))
        self.stock_in.delete(0, "end")
        self.stock_in.insert(0, str(shoe["stock"]))

        self.save_shoe_btn.configure(text="💾 Сохранить изменения", fg_color="#27AE60")
        self.cancel_edit_btn.pack(side="right", padx=4)

    def _reset_shoe_form(self):
        self.editing_shoe_id = None
        for entry in (self.name_in, self.art_in, self.size_in, self.price_in, self.stock_in):
            entry.delete(0, "end")
        self.save_shoe_btn.configure(text="+ Добавить товар", fg_color=["#3B8ED0", "#1F6AA5"])
        self.cancel_edit_btn.pack_forget()

    def _save_shoe(self):
        try:
            name = self.name_in.get().strip()
            art = self.art_in.get().strip()
            if not name or not art:
                messagebox.showwarning("Внимание", "Укажите название модели и артикул!")
                return

            size = int(self.size_in.get())
            price = int(self.price_in.get())
            stock = int(self.stock_in.get() or "10")
            if size <= 0 or price <= 0 or stock < 0:
                raise ValueError

            if self.editing_shoe_id is None:
                db.add_shoe(
                    name=name,
                    article=art,
                    category=self.cat_in.get(),
                    brand=self.brand_in.get(),
                    season=self.season_in.get(),
                    size=size,
                    price=price,
                    stock_qty=stock,
                )
            else:
                db.update_shoe(
                    shoe_id=self.editing_shoe_id,
                    name=name,
                    article=art,
                    category=self.cat_in.get(),
                    brand=self.brand_in.get(),
                    season=self.season_in.get(),
                    size=size,
                    price=price,
                    stock_qty=stock,
                )

            self._reset_shoe_form()
            self._render_admin_shoes()
        except ValueError:
            messagebox.showerror("Ошибка", "Размер, цена и остаток должны быть корректными целыми числами!")
        except Exception as e:
            messagebox.showerror("Ошибка БД", f"Не удалось сохранить товар:\n{e}")

    def _delete_shoe(self, shoe):
        if not messagebox.askyesno("Подтверждение", f"Удалить «{shoe['name']}» из базы данных?"):
            return
        try:
            db.delete_shoe(shoe["id"])
            if self.editing_shoe_id == shoe["id"]:
                self._reset_shoe_form()
            self._render_admin_shoes()
        except Exception as e:
            messagebox.showerror("Ошибка БД", f"Невозможно удалить товар (возможно, он есть в заказах):\n{e}")
