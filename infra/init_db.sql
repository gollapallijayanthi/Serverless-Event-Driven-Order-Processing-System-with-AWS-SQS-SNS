CREATE TABLE orders (
    id SERIAL PRIMARY KEY,
    user_id VARCHAR(100),
    product_id VARCHAR(100),
    quantity INT,
    status VARCHAR(50),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);