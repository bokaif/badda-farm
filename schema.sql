CREATE DATABASE IF NOT EXISTS badda_farm;
USE badda_farm;

DROP TABLE IF EXISTS Payment;
DROP TABLE IF EXISTS Order_Contains;
DROP TABLE IF EXISTS CustomerOrder;
DROP TABLE IF EXISTS HealthRecord;
DROP TABLE IF EXISTS WeightRecord;
DROP TABLE IF EXISTS Feeds;
DROP TABLE IF EXISTS FeedType;
DROP TABLE IF EXISTS Purchase;
DROP TABLE IF EXISTS Cattle;
DROP TABLE IF EXISTS PricingRate;
DROP TABLE IF EXISTS Worker_Shed;
DROP TABLE IF EXISTS Shed;
DROP TABLE IF EXISTS Customer;
DROP TABLE IF EXISTS Worker;
DROP TABLE IF EXISTS Admin;
DROP TABLE IF EXISTS `User`;

CREATE TABLE `User` (
    user_id INT NOT NULL AUTO_INCREMENT,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(120) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL,
    phone VARCHAR(25),
    PRIMARY KEY (user_id)
);

CREATE TABLE Admin (
    user_id INT NOT NULL,
    designation VARCHAR(80),
    PRIMARY KEY (user_id),
    FOREIGN KEY (user_id) REFERENCES `User`(user_id) ON DELETE CASCADE
);

CREATE TABLE Worker (
    user_id INT NOT NULL,
    hire_date DATE,
    salary DECIMAL(10,2),
    PRIMARY KEY (user_id),
    FOREIGN KEY (user_id) REFERENCES `User`(user_id) ON DELETE CASCADE
);

CREATE TABLE Customer (
    user_id INT NOT NULL,
    delivery_address VARCHAR(255),
    nid_number VARCHAR(30),
    PRIMARY KEY (user_id),
    FOREIGN KEY (user_id) REFERENCES `User`(user_id) ON DELETE CASCADE
);

CREATE TABLE Shed (
    shed_id INT NOT NULL AUTO_INCREMENT,
    shed_name VARCHAR(100) NOT NULL,
    location VARCHAR(100),
    capacity INT NOT NULL,
    PRIMARY KEY (shed_id),
    CHECK (capacity > 0)
);

CREATE TABLE Worker_Shed (
    worker_id INT NOT NULL,
    shed_id INT NOT NULL,
    PRIMARY KEY (worker_id, shed_id),
    FOREIGN KEY (worker_id) REFERENCES Worker(user_id) ON DELETE CASCADE,
    FOREIGN KEY (shed_id) REFERENCES Shed(shed_id) ON DELETE CASCADE
);

CREATE TABLE PricingRate (
    rate_id INT NOT NULL AUTO_INCREMENT,
    price_per_kg DECIMAL(10,2) NOT NULL,
    effective_date DATE NOT NULL,
    PRIMARY KEY (rate_id),
    CHECK (price_per_kg > 0)
);

CREATE TABLE Cattle (
    tag_number VARCHAR(50) NOT NULL,
    breed VARCHAR(100) NOT NULL,
    gender VARCHAR(20) NOT NULL,
    date_of_birth DATE NOT NULL,
    selling_price DECIMAL(10,2),
    shed_id INT NOT NULL,
    rate_id INT NOT NULL,
    PRIMARY KEY (tag_number),
    FOREIGN KEY (shed_id) REFERENCES Shed(shed_id),
    FOREIGN KEY (rate_id) REFERENCES PricingRate(rate_id)
);

CREATE TABLE Purchase (
    purchase_id INT NOT NULL AUTO_INCREMENT,
    seller_name VARCHAR(100) NOT NULL,
    purchase_date DATE NOT NULL,
    purchase_price DECIMAL(10,2) NOT NULL,
    tag_number VARCHAR(50) NOT NULL UNIQUE,
    PRIMARY KEY (purchase_id),
    FOREIGN KEY (tag_number) REFERENCES Cattle(tag_number) ON DELETE CASCADE
);

CREATE TABLE FeedType (
    feed_id INT NOT NULL AUTO_INCREMENT,
    feed_name VARCHAR(100) NOT NULL,
    stock_qty DECIMAL(10,2) NOT NULL,
    unit VARCHAR(30) NOT NULL,
    PRIMARY KEY (feed_id),
    CHECK (stock_qty >= 0)
);

CREATE TABLE Feeds (
    worker_id INT NOT NULL,
    feed_id INT NOT NULL,
    tag_number VARCHAR(50) NOT NULL,
    feeding_datetime DATETIME NOT NULL,
    quantity DECIMAL(10,2) NOT NULL,
    PRIMARY KEY (worker_id, feed_id, tag_number, feeding_datetime),
    FOREIGN KEY (worker_id) REFERENCES Worker(user_id),
    FOREIGN KEY (feed_id) REFERENCES FeedType(feed_id),
    FOREIGN KEY (tag_number) REFERENCES Cattle(tag_number) ON DELETE CASCADE
);

CREATE TABLE WeightRecord (
    weight_id INT NOT NULL AUTO_INCREMENT,
    recorded_date DATE NOT NULL,
    weight DECIMAL(10,2) NOT NULL,
    tag_number VARCHAR(50) NOT NULL,
    worker_id INT NOT NULL,
    PRIMARY KEY (weight_id),
    FOREIGN KEY (tag_number) REFERENCES Cattle(tag_number) ON DELETE CASCADE,
    FOREIGN KEY (worker_id) REFERENCES Worker(user_id)
);

CREATE TABLE HealthRecord (
    health_id INT NOT NULL AUTO_INCREMENT,
    record_type VARCHAR(50) NOT NULL,
    status VARCHAR(40) NOT NULL,
    description TEXT,
    record_date DATE NOT NULL,
    next_checkup DATE,
    tag_number VARCHAR(50) NOT NULL,
    worker_id INT NOT NULL,
    PRIMARY KEY (health_id),
    FOREIGN KEY (tag_number) REFERENCES Cattle(tag_number) ON DELETE CASCADE,
    FOREIGN KEY (worker_id) REFERENCES Worker(user_id)
);

CREATE TABLE CustomerOrder (
    order_id INT NOT NULL AUTO_INCREMENT,
    order_date DATE NOT NULL,
    order_status VARCHAR(40) NOT NULL,
    customer_id INT NOT NULL,
    PRIMARY KEY (order_id),
    FOREIGN KEY (customer_id) REFERENCES Customer(user_id)
);

CREATE TABLE Order_Contains (
    order_id INT NOT NULL,
    tag_number VARCHAR(50) NOT NULL,
    PRIMARY KEY (order_id, tag_number),
    FOREIGN KEY (order_id) REFERENCES CustomerOrder(order_id) ON DELETE CASCADE,
    FOREIGN KEY (tag_number) REFERENCES Cattle(tag_number)
);

CREATE TABLE Payment (
    payment_id INT NOT NULL AUTO_INCREMENT,
    amount DECIMAL(10,2) NOT NULL,
    payment_method VARCHAR(40) NOT NULL,
    payment_date DATE NOT NULL,
    payment_status VARCHAR(40) NOT NULL,
    order_id INT NOT NULL,
    PRIMARY KEY (payment_id),
    FOREIGN KEY (order_id) REFERENCES CustomerOrder(order_id)
);
