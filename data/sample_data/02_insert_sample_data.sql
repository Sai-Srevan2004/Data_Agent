
USE retail_db;

-- 1. CUSTOMERS
INSERT INTO customers
(customer_id, first_name, last_name, email, city)
VALUES
(1, 'Rahul', 'Sharma', 'rahul@gmail.com', 'Hyderabad'),
(2, 'Priya', 'Reddy', 'priya@gmail.com', 'Bangalore'),
(3, 'Arjun', 'Kumar', 'arjun@gmail.com', 'Hyderabad'),
(4, 'Sneha', 'Patel', 'sneha@gmail.com', 'Mumbai'),
(5, 'Kiran', 'Rao', 'kiran@gmail.com', 'Chennai'),
(6, 'Ananya', 'Singh', 'ananya@gmail.com', 'Delhi'),
(7, 'Vikram', 'Mehta', 'vikram@gmail.com', 'Pune'),
(8, 'Meera', 'Nair', 'meera@gmail.com', 'Kochi');


-- 2. PRODUCTS
INSERT INTO products
(product_id, product_name, category, price)
VALUES
(1, 'Laptop', 'Electronics', 65000.00),
(2, 'Smartphone', 'Electronics', 30000.00),
(3, 'Headphones', 'Accessories', 2500.00),
(4, 'Keyboard', 'Accessories', 1500.00),
(5, 'Monitor', 'Electronics', 18000.00),
(6, 'Mouse', 'Accessories', 800.00),
(7, 'Smartwatch', 'Electronics', 12000.00),
(8, 'Printer', 'Electronics', 15000.00);


-- 3. ORDERS
INSERT INTO orders
(order_id, customer_id, order_date, status, total_amount)
VALUES
(1, 1, '2026-01-10 10:00:00', 'completed', 70000.00),
(2, 1, '2026-01-20 11:00:00', 'completed', 30000.00),
(3, 2, '2026-01-25 12:00:00', 'completed', 18000.00),
(4, 3, '2026-02-05 09:30:00', 'completed', 65000.00),
(5, 1, '2026-02-15 14:00:00', 'completed', 5000.00),
(6, 4, '2026-02-20 16:00:00', 'pending', 12000.00),
(7, 2, '2026-03-03 10:30:00', 'completed', 30000.00),
(8, 1, '2026-03-12 13:00:00', 'completed', 18000.00),
(9, 5, '2026-03-18 15:00:00', 'cancelled', 65000.00),
(10, 3, '2026-04-05 11:00:00', 'completed', 2500.00),
(11, 1, '2026-04-15 12:30:00', 'completed', 12000.00),
(12, 6, '2026-04-22 14:30:00', 'completed', 18000.00),
(13, 2, '2026-05-08 10:00:00', 'completed', 30000.00),
(14, 1, '2026-05-19 16:00:00', 'completed', 65000.00),
(15, 7, '2026-05-25 09:00:00', 'pending', 15000.00),
(16, 8, '2026-06-10 13:00:00', 'completed', 30000.00);


-- 4. ORDER ITEMS
INSERT INTO order_items
(order_item_id, order_id, product_id, quantity, unit_price)
VALUES
(1, 1, 1, 1, 65000.00),
(2, 1, 6, 1, 800.00),
(3, 1, 4, 1, 1500.00),
(4, 1, 3, 1, 2700.00),

(5, 2, 2, 1, 30000.00),

(6, 3, 5, 1, 18000.00),

(7, 4, 1, 1, 65000.00),

(8, 5, 3, 2, 2500.00),

(9, 6, 7, 1, 12000.00),

(10, 7, 2, 1, 30000.00),

(11, 8, 5, 1, 18000.00),

(12, 9, 1, 1, 65000.00),

(13, 10, 3, 1, 2500.00),

(14, 11, 7, 1, 12000.00),

(15, 12, 5, 1, 18000.00),

(16, 13, 2, 1, 30000.00),

(17, 14, 1, 1, 65000.00),

(18, 15, 7, 1, 15000.00),

(19, 16, 2, 1, 30000.00),

(20, 2, 6, 1, 800.00),
(21, 3, 4, 1, 1500.00),
(22, 7, 6, 1, 800.00),
(23, 8, 4, 1, 1500.00),
(24, 13, 3, 1, 2500.00);


-- 5. PAYMENTS
INSERT INTO payments
(payment_id, order_id, payment_date, payment_method, amount, payment_status)
VALUES
(1, 1, '2026-01-10 10:05:00', 'Credit Card', 70000.00, 'paid'),
(2, 2, '2026-01-20 11:05:00', 'UPI', 30000.00, 'paid'),
(3, 3, '2026-01-25 12:05:00', 'Debit Card', 18000.00, 'paid'),
(4, 4, '2026-02-05 09:35:00', 'UPI', 65000.00, 'paid'),
(5, 5, '2026-02-15 14:05:00', 'Credit Card', 5000.00, 'paid'),
(6, 6, NULL, 'UPI', 12000.00, 'pending'),
(7, 7, '2026-03-03 10:35:00', 'Debit Card', 30000.00, 'paid'),
(8, 8, '2026-03-12 13:05:00', 'UPI', 18000.00, 'paid'),
(9, 9, NULL, 'Credit Card', 65000.00, 'failed'),
(10, 10, '2026-04-05 11:05:00', 'UPI', 2500.00, 'paid'),
(11, 11, '2026-04-15 12:35:00', 'Credit Card', 12000.00, 'paid'),
(12, 12, '2026-04-22 14:35:00', 'Debit Card', 18000.00, 'paid'),
(13, 13, '2026-05-08 10:05:00', 'UPI', 30000.00, 'paid'),
(14, 14, '2026-05-19 16:05:00', 'Credit Card', 65000.00, 'paid'),
(15, 15, NULL, 'UPI', 15000.00, 'pending'),
(16, 16, '2026-06-10 13:05:00', 'Debit Card', 30000.00, 'paid');


-- 6. INVENTORY
INSERT INTO inventory
(inventory_id, product_id, stock_quantity)
VALUES
(1, 1, 25),
(2, 2, 40),
(3, 3, 150),
(4, 4, 100),
(5, 5, 35),
(6, 6, 200),
(7, 7, 45),
(8, 8, 20);
