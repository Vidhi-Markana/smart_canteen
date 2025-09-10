CREATE TABLE IF NOT EXISTS items (
  id INT AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(255) NOT NULL,
  price DECIMAL(10,2) NOT NULL,
  stock INT NOT NULL DEFAULT 0,
  image_url VARCHAR(255),  -- NEW column for image path
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS orders (
  id INT AUTO_INCREMENT PRIMARY KEY,
  customer_name VARCHAR(255) NOT NULL,
  total DECIMAL(10,2) NOT NULL,
  status ENUM('pending','completed','canceled') DEFAULT 'pending', -- NEW column for order management
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS order_items (
  id INT AUTO_INCREMENT PRIMARY KEY,
  order_id INT NOT NULL,
  item_id INT NOT NULL,
  quantity INT NOT NULL,
  price_each DECIMAL(10,2) NOT NULL,
  FOREIGN KEY (order_id) REFERENCES orders(id) ON DELETE CASCADE,
  FOREIGN KEY (item_id) REFERENCES items(id)
);

-- Optional cleanup of old "uploads/" prefix if exists
UPDATE items
SET image_url = REPLACE(image_url, 'uploads/', '')
WHERE image_url LIKE 'uploads/%';

-- Demo Food Items
INSERT INTO items (name, price, stock, image_url) VALUES
('Coffee', 50.00, 20, 'Coffee.jpeg'),
('French Fries', 80.00, 30, 'French Fries.png'),
('Pasta', 120.00, 25, 'Pasta.png'),
('Pizza', 250.00, 15, 'Pizza.png'),
('Sandwich', 90.00, 20, 'Sandwich.jpeg');


