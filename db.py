import hashlib
import pyodbc

SERVER_NAME = r"DESKTOP-EIEDBGA\SQLEXPRESS"
DATABASE_NAME = "StepForwardDB"


def get_connection():
    """Создаёт подключение к MS SQL Server с автоподбором доступного ODBC-драйвера."""
    drivers = [
        "ODBC Driver 18 for SQL Server",
        "ODBC Driver 17 for SQL Server",
        "SQL Server",
    ]
    installed = set(pyodbc.drivers())
    selected_driver = next((d for d in drivers if d in installed), drivers[0])

    conn_str = (
        f"DRIVER={{{selected_driver}}};"
        f"SERVER={SERVER_NAME};"
        f"DATABASE={DATABASE_NAME};"
        "Trusted_Connection=yes;"
        "TrustServerCertificate=yes;"
    )
    return pyodbc.connect(conn_str, timeout=5)


def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


# =====================================================================
# КАТАЛОГ ОБУВИ (SHOES)
# =====================================================================

def get_all_shoes():
    query = """
        SELECT id, article, name, category, brand, season, size,
               CAST(price AS FLOAT) AS price, stock_qty, image_path
        FROM shoes
        ORDER BY id ASC
    """
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(query)
        rows = cursor.fetchall()
        result = []
        for r in rows:
            result.append({
                "id": r.id,
                "art": r.article,
                "name": r.name,
                "category": r.category,
                "brand": r.brand,
                "season": r.season,
                "size": r.size,
                "price": int(round(r.price)),
                "stock": r.stock_qty,
                "image": r.image_path or f"images/{r.id}.jpg",
            })
        return result


def add_shoe(name: str, article: str, category: str, brand: str, season: str, size: int, price: int, stock_qty: int = 10):
    query = """
        INSERT INTO shoes (article, name, category, brand, season, size, price, stock_qty, image_path)
        OUTPUT INSERTED.id
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(query, (article, name, category, brand, season, size, price, stock_qty, None))
        new_id = cursor.fetchone()[0]
        cursor.execute("UPDATE shoes SET image_path = ? WHERE id = ?", (f"images/{new_id}.jpg", new_id))
        conn.commit()
        return new_id


def update_shoe(shoe_id: int, name: str, article: str, category: str, brand: str, season: str, size: int, price: int, stock_qty: int):
    query = """
        UPDATE shoes
        SET name = ?, article = ?, category = ?, brand = ?, season = ?, size = ?, price = ?, stock_qty = ?
        WHERE id = ?
    """
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(query, (name, article, category, brand, season, size, price, stock_qty, shoe_id))
        conn.commit()


def delete_shoe(shoe_id: int):
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM shoes WHERE id = ?", (shoe_id,))
        conn.commit()


# =====================================================================
# ПОЛЬЗОВАТЕЛИ, АВТОРИЗАЦИЯ И РЕГИСТРАЦИЯ
# =====================================================================

def authenticate_user(login: str, password: str):
    pwd_hash = hash_password(password)
    query = """
        SELECT u.id, u.login, u.full_name, u.phone,
               CAST(u.balance AS FLOAT) AS balance, r.name AS role_name
        FROM users u
        INNER JOIN roles r ON u.role_id = r.id
        WHERE u.login = ? AND (u.password_hash = ? OR u.password_hash = ?)
    """
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(query, (login, pwd_hash, password))
        row = cursor.fetchone()
        if not row:
            return None
        return {
            "id": row.id,
            "login": row.login,
            "name": row.full_name,
            "phone": row.phone or "",
            "role": row.role_name,
            "balance": int(round(row.balance)),
        }


def register_user(login: str, password: str, full_name: str, phone: str = ""):
    pwd_hash = hash_password(password)
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT id FROM users WHERE login = ?", (login,))
        if cursor.fetchone():
            raise ValueError("Пользователь с таким логином уже существует.")

        cursor.execute("SELECT id FROM roles WHERE name = N'Клиент'")
        role_row = cursor.fetchone()
        role_id = role_row[0] if role_row else 2

        cursor.execute(
            """
            INSERT INTO users (role_id, login, password_hash, full_name, phone, balance)
            OUTPUT INSERTED.id
            VALUES (?, ?, ?, ?, ?, 0.00)
            """,
            (role_id, login, pwd_hash, full_name, phone or None),
        )
        new_id = cursor.fetchone()[0]
        conn.commit()
        return {
            "id": new_id,
            "login": login,
            "name": full_name,
            "phone": phone,
            "role": "Клиент",
            "balance": 0,
        }


def top_up_balance(user_id: int, amount: int) -> int:
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            UPDATE users
            SET balance = balance + ?
            OUTPUT CAST(INSERTED.balance AS FLOAT)
            WHERE id = ?
            """,
            (amount, user_id),
        )
        new_balance = cursor.fetchone()[0]
        conn.commit()
        return int(round(new_balance))


def delete_user_account(user_id: int):
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM orders WHERE user_id = ?", (user_id,))
        cursor.execute("DELETE FROM users WHERE id = ?", (user_id,))
        conn.commit()


# =====================================================================
# КОРЗИНА ПОКУПАТЕЛЯ (CART_ITEMS)
# =====================================================================

def get_user_cart(user_id: int):
    query = """
        SELECT c.shoe_id, c.quantity,
               s.article, s.name, s.category, s.brand, s.season, s.size,
               CAST(s.price AS FLOAT) AS price, s.stock_qty, s.image_path
        FROM cart_items c
        INNER JOIN shoes s ON c.shoe_id = s.id
        WHERE c.user_id = ?
    """
    cart = {}
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(query, (user_id,))
        for r in cursor.fetchall():
            cart[r.shoe_id] = {
                "item": {
                    "id": r.shoe_id,
                    "art": r.article,
                    "name": r.name,
                    "category": r.category,
                    "brand": r.brand,
                    "season": r.season,
                    "size": r.size,
                    "price": int(round(r.price)),
                    "stock": r.stock_qty,
                    "image": r.image_path or f"images/{r.shoe_id}.jpg",
                },
                "qty": r.quantity,
            }
    return cart


def sync_user_cart(user_id: int, cart: dict):
    """Сохраняет актуальное состояние корзины авторизованного клиента в БД."""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM cart_items WHERE user_id = ?", (user_id,))
        for shoe_id, entry in cart.items():
            if entry["qty"] > 0:
                cursor.execute(
                    "INSERT INTO cart_items (user_id, shoe_id, quantity) VALUES (?, ?, ?)",
                    (user_id, shoe_id, entry["qty"]),
                )
        conn.commit()


# =====================================================================
# ЗАКАЗЫ (ORDERS / ORDER_ITEMS)
# =====================================================================

def checkout_order(user_id: int, cart: dict) -> int:
    """Синхронизирует корзину с БД и вызывает хранимую процедуру sp_CreateOrderFromCart."""
    sync_user_cart(user_id, cart)
    with get_connection() as conn:
        cursor = conn.cursor()
        sql = """
            DECLARE @OrderId INT;
            EXEC sp_CreateOrderFromCart @UserId = ?, @NewOrderId = @OrderId OUTPUT;
            SELECT @OrderId;
        """
        cursor.execute(sql, (user_id,))
        row = cursor.fetchone()
        while row is None and cursor.nextset():
            row = cursor.fetchone()
        conn.commit()
        return int(row[0]) if row and row[0] is not None else 0


def get_orders(user_id: int = None):
    """Возвращает список заказов (для конкретного клиента или всех пользователей)."""
    base_query = """
        SELECT o.id, o.created_at, o.status, CAST(o.total_amount AS FLOAT) AS total_amount,
               u.full_name AS client_name
        FROM orders o
        INNER JOIN users u ON o.user_id = u.id
    """
    params = ()
    if user_id is not None:
        base_query += " WHERE o.user_id = ?"
        params = (user_id,)
    base_query += " ORDER BY o.id DESC"

    orders = []
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(base_query, params)
        order_rows = cursor.fetchall()

        for o in order_rows:
            cursor.execute(
                """
                SELECT s.name, oi.quantity
                FROM order_items oi
                INNER JOIN shoes s ON oi.shoe_id = s.id
                WHERE oi.order_id = ?
                """,
                (o.id,),
            )
            items_rows = cursor.fetchall()
            items_desc = ", ".join(f"{ir.name} ({ir.quantity} шт.)" for ir in items_rows)
            created_str = o.created_at.strftime("%d.%m.%Y %H:%M") if o.created_at else ""
            orders.append({
                "order_id": o.id,
                "client": o.client_name,
                "created_at": created_str,
                "items": items_desc,
                "total": int(round(o.total_amount)),
                "status": o.status,
            })
    return orders


def update_order_status(order_id: int, new_status: str):
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("UPDATE orders SET status = ? WHERE id = ?", (new_status, order_id))
        conn.commit()
