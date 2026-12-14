-- Sample e-commerce database for the Text-to-SQL agent.
-- Column comments matter: the agent reads them, so it knows the real values
-- stored in coded columns (status, category, payment_method, ...).

CREATE DATABASE IF NOT EXISTS shop CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE shop;

DROP TABLE IF EXISTS payments;
DROP TABLE IF EXISTS order_items;
DROP TABLE IF EXISTS orders;
DROP TABLE IF EXISTS inventory;
DROP TABLE IF EXISTS products;
DROP TABLE IF EXISTS customers;

CREATE TABLE customers (
    customer_id INT AUTO_INCREMENT PRIMARY KEY,
    first_name  VARCHAR(50)  NOT NULL,
    last_name   VARCHAR(50)  NOT NULL,
    email       VARCHAR(100) NOT NULL,
    city        VARCHAR(100) NULL COMMENT 'City where the customer lives',
    created_at  DATETIME     NULL COMMENT 'When the customer account was created'
);

CREATE TABLE products (
    product_id   INT AUTO_INCREMENT PRIMARY KEY,
    product_name VARCHAR(150) NOT NULL,
    category     VARCHAR(100) NULL COMMENT 'One of: Electronics, Clothing, Home & Kitchen, Books, Sports',
    price        DECIMAL(10, 2) NOT NULL COMMENT 'Current selling price per unit',
    created_at   DATETIME NULL
);

CREATE TABLE inventory (
    inventory_id   INT AUTO_INCREMENT PRIMARY KEY,
    product_id     INT NOT NULL,
    stock_quantity INT NOT NULL COMMENT 'Units currently in stock; 0 means out of stock',
    last_updated   DATETIME NULL,
    FOREIGN KEY (product_id) REFERENCES products (product_id)
);

CREATE TABLE orders (
    order_id     INT AUTO_INCREMENT PRIMARY KEY,
    customer_id  INT NOT NULL,
    order_date   DATETIME NOT NULL,
    status       VARCHAR(30) NOT NULL COMMENT 'One of: Pending, Shipped, Delivered, Cancelled',
    total_amount DECIMAL(12, 2) NOT NULL COMMENT 'Order total: sum of quantity * unit_price of its items',
    FOREIGN KEY (customer_id) REFERENCES customers (customer_id)
);

CREATE TABLE order_items (
    order_item_id INT AUTO_INCREMENT PRIMARY KEY,
    order_id      INT NOT NULL,
    product_id    INT NOT NULL,
    quantity      INT NOT NULL,
    unit_price    DECIMAL(10, 2) NOT NULL COMMENT 'Price per unit at the time of the order',
    FOREIGN KEY (order_id)   REFERENCES orders (order_id),
    FOREIGN KEY (product_id) REFERENCES products (product_id)
);

CREATE TABLE payments (
    payment_id     INT AUTO_INCREMENT PRIMARY KEY,
    order_id       INT NOT NULL,
    payment_date   DATETIME NULL COMMENT 'NULL while the payment is still pending',
    payment_method VARCHAR(50) NULL COMMENT 'One of: Credit Card, UPI, Net Banking, Cash on Delivery',
    amount         DECIMAL(12, 2) NOT NULL,
    payment_status VARCHAR(30) NOT NULL COMMENT 'One of: Paid, Pending, Failed, Refunded',
    FOREIGN KEY (order_id) REFERENCES orders (order_id)
);



-- Least-privilege account for the agent. The agent should never connect as root.
-- Change the password before using this anywhere except a local demo.
CREATE USER IF NOT EXISTS 'sql_agent_ro'@'%' IDENTIFIED BY 'read_only_12345';
GRANT SELECT ON shop.* TO 'sql_agent_ro'@'%';
FLUSH PRIVILEGES;
