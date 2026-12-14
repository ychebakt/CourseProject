-- ============================================================================
-- Скрипт создания и начального заполнения базы данных (Microsoft SQL Server)
-- Курсовой проект: Разработка подсистемы оформления заказов для магазина «Шаг вперёд»
-- ============================================================================

USE master;
GO

IF DB_ID(N'StepForwardDB') IS NOT NULL
BEGIN
    ALTER DATABASE StepForwardDB SET SINGLE_USER WITH ROLLBACK IMMEDIATE;
    DROP DATABASE StepForwardDB;
END
GO

CREATE DATABASE StepForwardDB;
GO

USE StepForwardDB;
GO

-- ============================================================================
-- 1. СОЗДАНИЕ ТАБЛИЦ (3НФ, соответствует физической модели из ПЗ)
-- ============================================================================

-- Справочник ролей пользователей
CREATE TABLE roles (
    id INT IDENTITY(1,1) PRIMARY KEY,
    name NVARCHAR(50) NOT NULL UNIQUE
);
GO

-- Пользователи системы
CREATE TABLE users (
    id INT IDENTITY(1,1) PRIMARY KEY,
    role_id INT NOT NULL,
    login NVARCHAR(64) NOT NULL UNIQUE,
    password_hash NVARCHAR(255) NOT NULL,
    full_name NVARCHAR(120) NOT NULL,
    phone NVARCHAR(20) NULL,
    balance DECIMAL(10, 2) NOT NULL DEFAULT 0.00,
    CONSTRAINT FK_users_roles FOREIGN KEY (role_id) REFERENCES roles(id),
    CONSTRAINT CHK_users_balance CHECK (balance >= 0)
);
GO

-- Каталог обуви
CREATE TABLE shoes (
    id INT IDENTITY(1,1) PRIMARY KEY,
    article NVARCHAR(32) NOT NULL UNIQUE,
    name NVARCHAR(150) NOT NULL,
    category NVARCHAR(50) NOT NULL,
    brand NVARCHAR(50) NOT NULL,
    season NVARCHAR(30) NOT NULL,
    size INT NOT NULL,
    price DECIMAL(10, 2) NOT NULL,
    stock_qty INT NOT NULL DEFAULT 0,
    image_path NVARCHAR(255) NULL,
    CONSTRAINT CHK_shoes_size CHECK (size BETWEEN 20 AND 55),
    CONSTRAINT CHK_shoes_price CHECK (price > 0),
    CONSTRAINT CHK_shoes_stock CHECK (stock_qty >= 0)
);
GO

-- Корзина покупателя (для авторизованных клиентов)
CREATE TABLE cart_items (
    id INT IDENTITY(1,1) PRIMARY KEY,
    user_id INT NOT NULL,
    shoe_id INT NOT NULL,
    quantity INT NOT NULL DEFAULT 1,
    CONSTRAINT FK_cart_users FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    CONSTRAINT FK_cart_shoes FOREIGN KEY (shoe_id) REFERENCES shoes(id) ON DELETE CASCADE,
    CONSTRAINT UQ_cart_user_shoe UNIQUE (user_id, shoe_id),
    CONSTRAINT CHK_cart_qty CHECK (quantity > 0)
);
GO

-- Заказы
CREATE TABLE orders (
    id INT IDENTITY(1,1) PRIMARY KEY,
    user_id INT NOT NULL,
    created_at DATETIME2 NOT NULL DEFAULT SYSDATETIME(),
    status NVARCHAR(32) NOT NULL DEFAULT N'Принят',
    total_amount DECIMAL(10, 2) NOT NULL,
    CONSTRAINT FK_orders_users FOREIGN KEY (user_id) REFERENCES users(id),
    CONSTRAINT CHK_orders_total CHECK (total_amount >= 0),
    CONSTRAINT CHK_orders_status CHECK (status IN (N'Принят', N'Оплачен', N'В пути', N'Доставлен', N'Отменён'))
);
GO

-- Позиции заказа (связь многие-ко-многим между orders и shoes)
CREATE TABLE order_items (
    id INT IDENTITY(1,1) PRIMARY KEY,
    order_id INT NOT NULL,
    shoe_id INT NOT NULL,
    quantity INT NOT NULL,
    price_at_order DECIMAL(10, 2) NOT NULL,
    CONSTRAINT FK_order_items_orders FOREIGN KEY (order_id) REFERENCES orders(id) ON DELETE CASCADE,
    CONSTRAINT FK_order_items_shoes FOREIGN KEY (shoe_id) REFERENCES shoes(id),
    CONSTRAINT CHK_order_items_qty CHECK (quantity > 0),
    CONSTRAINT CHK_order_items_price CHECK (price_at_order > 0)
);
GO

-- ============================================================================
-- 2. ИНДЕКСЫ ДЛЯ УСКОРЕНИЯ ПОИСКА И ФИЛЬТРАЦИИ
-- ============================================================================

CREATE INDEX IX_shoes_filters ON shoes (category, brand, season, size, price);
CREATE INDEX IX_orders_user_id ON orders (user_id);
CREATE INDEX IX_order_items_order_id ON order_items (order_id);
GO

-- ============================================================================
-- 3. ХРАНИМАЯ ПРОЦЕДУРА ОФОРМЛЕНИЯ ЗАКАЗА (ACID-ТРАНЗАКЦИЯ)
-- ============================================================================

CREATE PROCEDURE sp_CreateOrderFromCart
    @UserId INT,
    @NewOrderId INT OUTPUT
AS
BEGIN
    SET NOCOUNT ON;
    BEGIN TRY
        BEGIN TRANSACTION;

        DECLARE @TotalAmount DECIMAL(10, 2);
        DECLARE @UserBalance DECIMAL(10, 2);

        -- Считаем сумму корзины
        SELECT @TotalAmount = SUM(c.quantity * s.price)
        FROM cart_items c
        INNER JOIN shoes s ON c.shoe_id = s.id
        WHERE c.user_id = @UserId;

        IF @TotalAmount IS NULL OR @TotalAmount <= 0
            THROW 50001, N'Корзина пуста.', 1;

        -- Проверяем остатки на складе (с блокировкой строк)
        IF EXISTS (
            SELECT 1
            FROM cart_items c
            INNER JOIN shoes s WITH (UPDLOCK, ROWLOCK) ON c.shoe_id = s.id
            WHERE c.user_id = @UserId AND s.stock_qty < c.quantity
        )
            THROW 50002, N'Недостаточно товара на складе для одной или нескольких позиций.', 1;

        -- Проверяем баланс пользователя
        SELECT @UserBalance = balance
        FROM users WITH (UPDLOCK, ROWLOCK)
        WHERE id = @UserId;

        IF @UserBalance < @TotalAmount
            THROW 50003, N'Недостаточно средств на балансе кошелька.', 1;

        -- Списываем средства с кошелька
        UPDATE users
        SET balance = balance - @TotalAmount
        WHERE id = @UserId;

        -- Создаём заголовок заказа
        INSERT INTO orders (user_id, created_at, status, total_amount)
        VALUES (@UserId, SYSDATETIME(), N'Принят', @TotalAmount);

        SET @NewOrderId = SCOPE_IDENTITY();

        -- Переносим позиции из корзины в order_items с фиксацией цены на момент покупки
        INSERT INTO order_items (order_id, shoe_id, quantity, price_at_order)
        SELECT @NewOrderId, c.shoe_id, c.quantity, s.price
        FROM cart_items c
        INNER JOIN shoes s ON c.shoe_id = s.id
        WHERE c.user_id = @UserId;

        -- Уменьшаем складские остатки
        UPDATE s
        SET s.stock_qty = s.stock_qty - c.quantity
        FROM shoes s
        INNER JOIN cart_items c ON s.id = c.shoe_id
        WHERE c.user_id = @UserId;

        -- Очищаем корзину пользователя
        DELETE FROM cart_items WHERE user_id = @UserId;

        COMMIT TRANSACTION;
    END TRY
    BEGIN CATCH
        IF @@TRANCOUNT > 0
            ROLLBACK TRANSACTION;
        THROW;
    END CATCH
END;
GO

-- ============================================================================
-- 4. НАЧАЛЬНОЕ ЗАПОЛНЕНИЕ ДАННЫМИ (ИЗ mock_data.py)
-- ============================================================================

-- 4.1 Роли
SET IDENTITY_INSERT roles ON;
INSERT INTO roles (id, name) VALUES
    (1, N'Гость'),
    (2, N'Клиент'),
    (3, N'Менеджер'),
    (4, N'Администратор');
SET IDENTITY_INSERT roles OFF;
GO

-- 4.2 Пользователи (логин/пароль: client/123, manager/123, admin/123)
-- Примечание: в поле password_hash можно хранить SHA-256 хэш или открытый тестовый пароль на этапе отладки;
-- здесь записан SHA-256 от '123': a665a45920422f9d417e4867efdc4fb8a04a1f3fff1fa07e998e86f7f7a27ae3
SET IDENTITY_INSERT users ON;
INSERT INTO users (id, role_id, login, password_hash, full_name, phone, balance) VALUES
    (1, 2, N'client',  N'a665a45920422f9d417e4867efdc4fb8a04a1f3fff1fa07e998e86f7f7a27ae3', N'Иван Петров',   N'+7 (911) 555-01-01', 25000.00),
    (2, 3, N'manager', N'a665a45920422f9d417e4867efdc4fb8a04a1f3fff1fa07e998e86f7f7a27ae3', N'Анна Смирнова', N'+7 (911) 555-01-02', 0.00),
    (3, 4, N'admin',   N'a665a45920422f9d417e4867efdc4fb8a04a1f3fff1fa07e998e86f7f7a27ae3', N'А.А. Усков',    N'+7 (911) 555-01-03', 0.00);
SET IDENTITY_INSERT users OFF;
GO

-- 4.3 Каталог обуви (18 моделей из MOCK_SHOES)
SET IDENTITY_INSERT shoes ON;
INSERT INTO shoes (id, article, name, category, brand, season, size, price, stock_qty, image_path) VALUES
    (1,  N'NK-1024', N'Кроссовки Nike Air Max',           N'Мужская', N'Nike',        N'Лето',      42, 12500.00, 5, N'images/1.jpg'),
    (2,  N'AD-3310', N'Кроссовки Adidas Forum',           N'Женская', N'Adidas',      N'Демисезон', 40, 11200.00, 3, N'images/2.jpg'),
    (3,  N'TM-8801', N'Ботинки Timberland 6-Inch',        N'Мужская', N'Timberland',  N'Зима',      43, 18900.00, 2, N'images/3.jpg'),
    (4,  N'VN-4012', N'Кеды Vans Old Skool',              N'Женская', N'Vans',        N'Лето',      39,  7800.00, 8, N'images/4.jpg'),
    (5,  N'PM-5521', N'Кроссовки Puma RS-X',              N'Мужская', N'Puma',        N'Демисезон', 41,  9500.00, 4, N'images/5.jpg'),
    (6,  N'EC-9011', N'Сапоги Ecco Trace',                N'Женская', N'Ecco',        N'Зима',      38, 15400.00, 1, N'images/6.jpg'),
    (7,  N'NK-0045', N'Кроссовки Nike Kids Star',         N'Детская', N'Nike',        N'Лето',      32,  5400.00, 6, N'images/7.jpg'),
    (8,  N'GX-1120', N'Ботинки Geox Junior',              N'Детская', N'Geox',        N'Осень',     34,  6900.00, 4, N'images/8.jpg'),
    (9,  N'RR-7741', N'Туфли Ralf Ringer Classic',        N'Мужская', N'Ralf Ringer', N'Демисезон', 42,  8200.00, 7, N'images/9.jpg'),
    (10, N'AD-4105', N'Кроссовки Adidas Ultraboost',      N'Мужская', N'Adidas',      N'Лето',      42, 14200.00, 5, N'images/10.jpg'),
    (11, N'EC-7210', N'Ботинки Ecco Solice',              N'Женская', N'Ecco',        N'Зима',      39, 16800.00, 3, N'images/11.jpg'),
    (12, N'VN-6033', N'Кеды Vans Sk8-Hi',                 N'Мужская', N'Vans',        N'Демисезон', 41,  8900.00, 6, N'images/12.jpg'),
    (13, N'PM-2190', N'Кроссовки Puma Carina',            N'Женская', N'Puma',        N'Лето',      38,  7400.00, 9, N'images/13.jpg'),
    (14, N'TM-9102', N'Ботинки Timberland Field Trekker', N'Мужская', N'Timberland',  N'Осень',     43, 15900.00, 2, N'images/14.jpg'),
    (15, N'GX-3340', N'Кроссовки Geox Sprintye',          N'Детская', N'Geox',        N'Лето',      34,  6200.00, 5, N'images/15.jpg'),
    (16, N'RR-8820', N'Сапоги Ralf Ringer Nordic',        N'Женская', N'Ralf Ringer', N'Зима',      40, 11500.00, 4, N'images/16.jpg'),
    (17, N'NK-5099', N'Кроссовки Nike Dunk Low',          N'Женская', N'Nike',        N'Демисезон', 38, 13600.00, 3, N'images/17.jpg'),
    (18, N'AD-7712', N'Ботинки Adidas Terrex Snow',       N'Детская', N'Adidas',      N'Зима',      32,  7900.00, 6, N'images/18.jpg');
SET IDENTITY_INSERT shoes OFF;
GO

-- 4.4 Тестовые заказы (из MOCK_ORDERS: №1001 и №1002)
SET IDENTITY_INSERT orders ON;
INSERT INTO orders (id, user_id, created_at, status, total_amount) VALUES
    (1001, 1, '2026-11-20T14:30:00', N'Доставлен', 12500.00),
    (1002, 1, '2026-12-02T11:15:00', N'В пути',    15600.00);
SET IDENTITY_INSERT orders OFF;
GO

-- 4.5 Позиции тестовых заказов
INSERT INTO order_items (order_id, shoe_id, quantity, price_at_order) VALUES
    (1001, 1, 1, 12500.00), -- Кроссовки Nike Air Max (1 шт.)
    (1002, 4, 2,  7800.00); -- Кеды Vans Old Skool (2 шт.)
GO

-- Проверка созданных данных
SELECT 'roles' AS table_name, COUNT(*) AS rows_count FROM roles
UNION ALL SELECT 'users', COUNT(*) FROM users
UNION ALL SELECT 'shoes', COUNT(*) FROM shoes
UNION ALL SELECT 'orders', COUNT(*) FROM orders
UNION ALL SELECT 'order_items', COUNT(*) FROM order_items;
GO
