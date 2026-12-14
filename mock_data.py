MOCK_SHOES = [
    {"id": 1, "name": "Кроссовки Nike Air Max", "art": "NK-1024", "size": 42, "price": 12500, "category": "Мужская", "brand": "Nike", "season": "Лето", "stock": 5, "image": "images/1.jpg"},
    {"id": 2, "name": "Кроссовки Adidas Forum", "art": "AD-3310", "size": 40, "price": 11200, "category": "Женская", "brand": "Adidas", "season": "Демисезон", "stock": 3, "image": "images/2.jpg"},
    {"id": 3, "name": "Ботинки Timberland 6-Inch", "art": "TM-8801", "size": 43, "price": 18900, "category": "Мужская", "brand": "Timberland", "season": "Зима", "stock": 2, "image": "images/3.jpg"},
    {"id": 4, "name": "Кеды Vans Old Skool", "art": "VN-4012", "size": 39, "price": 7800, "category": "Женская", "brand": "Vans", "season": "Лето", "stock": 8, "image": "images/4.jpg"},
    {"id": 5, "name": "Кроссовки Puma RS-X", "art": "PM-5521", "size": 41, "price": 9500, "category": "Мужская", "brand": "Puma", "season": "Демисезон", "stock": 4, "image": "images/5.jpg"},
    {"id": 6, "name": "Сапоги Ecco Trace", "art": "EC-9011", "size": 38, "price": 15400, "category": "Женская", "brand": "Ecco", "season": "Зима", "stock": 1, "image": "images/6.jpg"},
    {"id": 7, "name": "Кроссовки Nike Kids Star", "art": "NK-0045", "size": 32, "price": 5400, "category": "Детская", "brand": "Nike", "season": "Лето", "stock": 6, "image": "images/7.jpg"},
    {"id": 8, "name": "Ботинки Geox Junior", "art": "GX-1120", "size": 34, "price": 6900, "category": "Детская", "brand": "Geox", "season": "Осень", "stock": 4, "image": "images/8.jpg"},
    {"id": 9, "name": "Туфли Ralf Ringer Classic", "art": "RR-7741", "size": 42, "price": 8200, "category": "Мужская", "brand": "Ralf Ringer", "season": "Демисезон", "stock": 7, "image": "images/9.jpg"},
    {"id": 10, "name": "Кроссовки Adidas Ultraboost", "art": "AD-4105", "size": 42, "price": 14200, "category": "Мужская", "brand": "Adidas", "season": "Лето", "stock": 5, "image": "images/10.jpg"},
    {"id": 11, "name": "Ботинки Ecco Solice", "art": "EC-7210", "size": 39, "price": 16800, "category": "Женская", "brand": "Ecco", "season": "Зима", "stock": 3, "image": "images/11.jpg"},
    {"id": 12, "name": "Кеды Vans Sk8-Hi", "art": "VN-6033", "size": 41, "price": 8900, "category": "Мужская", "brand": "Vans", "season": "Демисезон", "stock": 6, "image": "images/12.jpg"},
    {"id": 13, "name": "Кроссовки Puma Carina", "art": "PM-2190", "size": 38, "price": 7400, "category": "Женская", "brand": "Puma", "season": "Лето", "stock": 9, "image": "images/13.jpg"},
    {"id": 14, "name": "Ботинки Timberland Field Trekker", "art": "TM-9102", "size": 43, "price": 15900, "category": "Мужская", "brand": "Timberland", "season": "Осень", "stock": 2, "image": "images/14.jpg"},
    {"id": 15, "name": "Кроссовки Geox Sprintye", "art": "GX-3340", "size": 34, "price": 6200, "category": "Детская", "brand": "Geox", "season": "Лето", "stock": 5, "image": "images/15.jpg"},
    {"id": 16, "name": "Сапоги Ralf Ringer Nordic", "art": "RR-8820", "size": 40, "price": 11500, "category": "Женская", "brand": "Ralf Ringer", "season": "Зима", "stock": 4, "image": "images/16.jpg"},
    {"id": 17, "name": "Кроссовки Nike Dunk Low", "art": "NK-5099", "size": 38, "price": 13600, "category": "Женская", "brand": "Nike", "season": "Демисезон", "stock": 3, "image": "images/17.jpg"},
    {"id": 18, "name": "Ботинки Adidas Terrex Snow", "art": "AD-7712", "size": 32, "price": 7900, "category": "Детская", "brand": "Adidas", "season": "Зима", "stock": 6, "image": "images/18.jpg"},
]



HOME_CATEGORIES = [
    ("Мужская обувь", "Мужская"),
    ("Женская обувь", "Женская"),
    ("Детская обувь", "Детская"),
    ("Летняя коллекция", "Лето"),
    ("Зимняя обувь", "Зима"),
    ("Демисезон", "Демисезон"),
    ("Nike", "Nike"),
    ("Adidas", "Adidas"),
    ("Все товары", "Все"),
]

# Тестовые пользователи для проверки разграничения прав (логин: данные)
MOCK_USERS = {
    "client": {"password": "123", "name": "Иван Петров", "role": "Клиент", "balance": 25000},
    "manager": {"password": "123", "name": "Анна Смирнова", "role": "Менеджер", "balance": 0},
    "admin": {"password": "123", "name": "А.А. Усков", "role": "Администратор", "balance": 0},
}

# Тестовые заказы (имитация таблицы Orders из MSSQL)
MOCK_ORDERS = [
    {"order_id": 1001, "client": "Иван Петров", "items": "Nike Air Max (1 шт.)", "total": 12500, "status": "Доставлен"},
    {"order_id": 1002, "client": "Иван Петров", "items": "Vans Old Skool (2 шт.)", "total": 15600, "status": "В пути"},
]
