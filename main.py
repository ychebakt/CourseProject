import ctypes
from ctypes import wintypes
import customtkinter as ctk
from tkinter import messagebox
from home_page import HomePage
from catalog_page import CatalogPage
from modals_and_panels import ProfileDrawer, CartPage, StaffPanelPage
import db

ctk.set_appearance_mode("Light")
ctk.set_default_color_theme("blue")


class StepForwardApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Шаг вперёд — Магазин обуви")
        self.geometry("1180x750")
        self.minsize(1000, 640)
        self.configure(fg_color=("#F1F5F9", "#0F172A"))

        self.cart = {}
        self.current_user = {"name": "Гость (Не авторизован)", "role": "Гость"}
        self.drawer = None
        self.toast_label = None
        self._scroll_accum = 0.0

        self._build_header()

        self.body_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.body_frame.pack(fill="both", expand=True)

        self.main_container = ctk.CTkFrame(self.body_frame, fg_color="transparent")
        self.main_container.pack(side="left", fill="both", expand=True, padx=22, pady=(12, 18))

        self.show_home_page()
        self.after(150, self._install_win32_touchpad_hook)

    def _find_scrollable_canvas_under_cursor(self):
        """Находит CTkScrollableFrame под курсором мыши и возвращает его внутренний Canvas."""
        try:
            x, y = self.winfo_pointerxy()
            widget = self.winfo_containing(x, y)
        except Exception:
            widget = None

        curr = widget
        while curr is not None:
            if isinstance(curr, ctk.CTkScrollableFrame) and hasattr(curr, "_parent_canvas"):
                return curr._parent_canvas
            curr = getattr(curr, "master", None)

        def _search_children(parent):
            for child in parent.winfo_children():
                if isinstance(child, ctk.CTkScrollableFrame) and child.winfo_ismapped():
                    return child._parent_canvas
                found = _search_children(child)
                if found is not None:
                    return found
            return None

        return _search_children(self.main_container)

    def _scroll_canvas_by_delta(self, delta: int):
        canvas = self._find_scrollable_canvas_under_cursor()
        if canvas is None:
            return

        # Настраиваем плавный и быстрый пиксельный шаг (yscrollincrement=1)
        try:
            if str(canvas.cget("yscrollincrement")) != "4":
                canvas.configure(yscrollincrement=4)
        except Exception:
            pass

        # Сбрасываем остаток при смене направления свайпа
        if (delta > 0 and self._scroll_accum < 0) or (delta < 0 and self._scroll_accum > 0):
            self._scroll_accum = 0.0

        # Множитель 1.4 делает прокрутку тачпадом быстрой и отзывчивой (1 стандартный щелчок 120 = ~168 пикселей)
        self._scroll_accum += delta * 1.4
        pixels = int(self._scroll_accum)
        if pixels != 0:
            self._scroll_accum -= pixels
            canvas.yview_scroll(-pixels, "units")

    def _install_win32_touchpad_hook(self):
        """Перехват нативного сообщения Windows WM_MOUSEWHEEL (0x020A) для Precision Touchpad."""
        self.bind_all("<MouseWheel>", lambda e: self._scroll_canvas_by_delta(e.delta), add="+")

        if not hasattr(ctypes, "windll"):
            return

        try:
            user32 = ctypes.windll.user32
            GWL_WNDPROC = -4
            WM_MOUSEWHEEL = 0x020A

            frame_id = self.wm_frame()
            hwnd = int(frame_id, 16) if isinstance(frame_id, str) and frame_id.startswith("0x") else user32.GetParent(self.winfo_id())
            if not hwnd:
                hwnd = self.winfo_id()

            if ctypes.sizeof(ctypes.c_void_p) == 8:
                LONG_PTR = ctypes.c_longlong
                set_wnd_proc = user32.SetWindowLongPtrW
            else:
                LONG_PTR = ctypes.c_long
                set_wnd_proc = user32.SetWindowLongW

            WNDPROC = ctypes.WINFUNCTYPE(LONG_PTR, wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM)
            set_wnd_proc.restype = LONG_PTR
            set_wnd_proc.argtypes = [wintypes.HWND, ctypes.c_int, LONG_PTR]
            user32.CallWindowProcW.restype = LONG_PTR
            user32.CallWindowProcW.argtypes = [LONG_PTR, wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM]

            old_proc = [0]

            def wnd_proc(h, msg, wparam, lparam):
                if msg == WM_MOUSEWHEEL:
                    raw_delta = (wparam >> 16) & 0xFFFF
                    if raw_delta >= 0x8000:
                        raw_delta -= 0x10000
                    if raw_delta != 0:
                        self._scroll_canvas_by_delta(raw_delta)
                        return 0
                return user32.CallWindowProcW(old_proc[0], h, msg, wparam, lparam)

            self._wnd_proc_ref = WNDPROC(wnd_proc)
            old_proc[0] = set_wnd_proc(hwnd, GWL_WNDPROC, ctypes.cast(self._wnd_proc_ref, ctypes.c_void_p).value)
        except Exception as e:
            print("Примечание: не удалось установить Win32-хук тачпада:", e)

    def _build_header(self):
        self.header = ctk.CTkFrame(
            self,
            height=72,
            corner_radius=0,
            fg_color=("#FFFFFF", "#1E293B"),
            border_width=1,
            border_color=("#E2E8F0", "#334155")
        )
        self.header.pack(fill="x", side="top")
        self.header.pack_propagate(False)

        self.logo_btn = ctk.CTkButton(
            self.header,
            text="👟 Шаг вперёд",
            font=ctk.CTkFont(size=18, weight="bold"),
            fg_color=("#EFF6FF", "#0F172A"),
            text_color=("#2563EB", "#60A5FA"),
            hover_color=("#DBEAFE", "#334155"),
            corner_radius=10,
            height=42,
            width=155,
            command=self.show_home_page
        )
        self.logo_btn.pack(side="left", padx=(22, 10))

        search_frame = ctk.CTkFrame(self.header, fg_color="transparent")
        search_frame.pack(side="left", expand=True, fill="x", padx=25)

        self.search_entry = ctk.CTkEntry(
            search_frame,
            placeholder_text="Поиск обуви по названию или артикулу (например, NK-1024)...",
            height=40,
            corner_radius=10,
            font=ctk.CTkFont(size=14)
        )
        self.search_entry.pack(side="left", fill="x", expand=True, padx=(0, 8))
        self.search_entry.bind("<Return>", lambda event: self.on_search_click())

        self.search_btn = ctk.CTkButton(
            search_frame,
            text="🔍 Найти",
            width=96,
            height=40,
            corner_radius=10,
            font=ctk.CTkFont(size=14, weight="bold"),
            fg_color="#2563EB",
            hover_color="#1D4ED8",
            command=self.on_search_click
        )
        self.search_btn.pack(side="left")

        self.cart_btn = ctk.CTkButton(
            self.header,
            text="🛒 Корзина (0)",
            width=140,
            height=40,
            corner_radius=10,
            font=ctk.CTkFont(size=14, weight="bold"),
            fg_color="#0D9488",
            hover_color="#0F766E",
            command=self.show_cart_page
        )
        self.cart_btn.pack(side="right", padx=(8, 22))

        self.profile_btn = ctk.CTkButton(
            self.header,
            text="👤 Гость",
            width=140,
            height=40,
            corner_radius=10,
            font=ctk.CTkFont(size=14, weight="bold"),
            fg_color=("#3B82F6", "#2563EB"),
            hover_color="#1D4ED8",
            command=self.toggle_profile_drawer
        )
        self.profile_btn.pack(side="right", padx=6)

    def show_toast(self, message: str):
        """Всплывающее уведомление внизу экрана без блокирующих окон"""
        if self.toast_label and self.toast_label.winfo_exists():
            self.toast_label.destroy()

        self.toast_label = ctk.CTkLabel(
            self,
            text=f"  {message}  ",
            corner_radius=10,
            fg_color="#0F172A",
            text_color="#FFFFFF",
            font=ctk.CTkFont(size=13, weight="bold"),
            height=36
        )
        self.toast_label.place(relx=0.5, rely=0.94, anchor="center")
        self.after(2200, lambda: self.toast_label.destroy() if self.toast_label and self.toast_label.winfo_exists() else None)

    def clear_container(self):
        for widget in self.main_container.winfo_children():
            widget.destroy()

    def show_home_page(self):
        self.search_entry.delete(0, "end")
        self.clear_container()
        page = HomePage(self.main_container, on_category_select=self.on_category_selected)
        page.pack(fill="both", expand=True)

    def show_catalog_page(self, search_query="", preset_filter=None):
        self.clear_container()
        page = CatalogPage(
            self.main_container,
            search_query=search_query,
            preset_filter=preset_filter,
            on_add_to_cart=self.add_to_cart
        )
        page.pack(fill="both", expand=True)

    def show_cart_page(self):
        self.clear_container()
        page = CartPage(
            self.main_container,
            cart=self.cart,
            current_user=self.current_user,
            on_cart_updated=self._update_cart_badge,
            on_back=self.show_catalog_page
        )
        page.pack(fill="both", expand=True)

    def show_staff_page(self):
        self.clear_container()
        page = StaffPanelPage(
            self.main_container,
            role=self.current_user["role"],
            on_back=self.show_home_page
        )
        page.pack(fill="both", expand=True)

    def on_category_selected(self, category_filter):
        self.search_entry.delete(0, "end")
        self.show_catalog_page(preset_filter=category_filter)

    def on_search_click(self):
        query = self.search_entry.get()
        self.show_catalog_page(search_query=query)

    def add_to_cart(self, item):
        item_id = item["id"]
        max_stock = item.get("stock", 99)
        current_qty = self.cart[item_id]["qty"] if item_id in self.cart else 0

        if current_qty + 1 > max_stock:
            messagebox.showwarning("Ограничение склада", f"На складе доступно только {max_stock} шт.")
            return

        if item_id in self.cart:
            self.cart[item_id]["qty"] += 1
        else:
            self.cart[item_id] = {"item": item, "qty": 1}

        if self.current_user.get("role") == "Клиент" and "id" in self.current_user:
            try:
                db.sync_user_cart(self.current_user["id"], self.cart)
            except Exception as e:
                print("Ошибка сохранения корзины в БД:", e)

        self._update_cart_badge()
        self.show_toast(f"✓ «{item['name']}» добавлен в корзину")

    def _update_cart_badge(self):
        total_items = sum(entry["qty"] for entry in self.cart.values())
        self.cart_btn.configure(text=f"🛒 Корзина ({total_items})")

    def toggle_profile_drawer(self):
        if self.drawer is not None:
            self.close_drawer()
            return
        self.drawer = ProfileDrawer(
            self.body_frame,
            current_user=self.current_user,
            on_login_success=self._set_user,
            on_logout=self._reset_user,
            on_open_staff_panel=self.show_staff_page,
            on_close=self.close_drawer
        )
        self.drawer.pack(side="right", fill="y")

    def close_drawer(self):
        if self.drawer is not None:
            self.drawer.destroy()
            self.drawer = None

    def _set_user(self, user_info):
        self.current_user = user_info
        self.profile_btn.configure(text=f"👤 {user_info['role']}")
        self.show_toast(f"Вы вошли как {user_info['name']} ({user_info['role']})")

        if user_info.get("role") == "Клиент" and "id" in user_info:
            try:
                db_cart = db.get_user_cart(user_info["id"])
                for shoe_id, entry in self.cart.items():
                    if shoe_id in db_cart:
                        db_cart[shoe_id]["qty"] = min(
                            entry["item"].get("stock", 99),
                            db_cart[shoe_id]["qty"] + entry["qty"]
                        )
                    else:
                        db_cart[shoe_id] = entry
                self.cart = db_cart
                db.sync_user_cart(user_info["id"], self.cart)
                self._update_cart_badge()
            except Exception as e:
                print("Ошибка синхронизации корзины при входе:", e)

    def _reset_user(self):
        self.current_user = {"name": "Гость (Не авторизован)", "role": "Гость"}
        self.profile_btn.configure(text="👤 Гость")
        self.cart.clear()
        self._update_cart_badge()
        self.show_toast("Вы вышли из учётной записи")
        self.show_home_page()


if __name__ == "__main__":
    app = StepForwardApp()
    app.mainloop()
