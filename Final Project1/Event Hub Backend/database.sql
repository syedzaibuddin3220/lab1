-- =========================================================
-- EVENTHUB CONNECT DATABASE
-- =========================================================

CREATE DATABASE IF NOT EXISTS eventhub_connect;
USE eventhub_connect;

-- =========================================================
-- USERS TABLE
-- =========================================================

CREATE TABLE IF NOT EXISTS users (
    id VARCHAR(100) PRIMARY KEY,
    username VARCHAR(100) UNIQUE NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    password VARCHAR(100) NOT NULL,
    role ENUM('admin', 'user') NOT NULL,
    first_name VARCHAR(100),
    last_name VARCHAR(100),
    phone VARCHAR(20),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    INDEX idx_username (username),
    INDEX idx_email (email),
    INDEX idx_role (role)
);

-- =========================================================
-- EVENTS TABLE
-- =========================================================

CREATE TABLE IF NOT EXISTS events (
    id VARCHAR(100) PRIMARY KEY,
    title VARCHAR(200) NOT NULL,
    description TEXT,
    category VARCHAR(100),
    date_time DATETIME NOT NULL,
    location VARCHAR(255),
    max_attendees INT,
    price DECIMAL(10, 2) DEFAULT 0.00,
    image_url VARCHAR(500),
    status ENUM('upcoming', 'ongoing', 'completed', 'cancelled') DEFAULT 'upcoming',
    created_by VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    INDEX idx_title (title),
    INDEX idx_category (category),
    INDEX idx_date_time (date_time),
    INDEX idx_status (status),
    INDEX idx_created_by (created_by)
),

    FOREIGN KEY (created_by)
        REFERENCES users(id)
        ON DELETE SET NULL
        ON UPDATE CASCADE
);

-- =========================================================
-- STALLS TABLE
-- =========================================================

CREATE TABLE IF NOT EXISTS stalls (
    id VARCHAR(100) PRIMARY KEY,
    name VARCHAR(200) NOT NULL,
    description TEXT,
    category VARCHAR(100),
    price DECIMAL(10,2) DEFAULT 0.00,
    available BOOLEAN DEFAULT TRUE,
    owner_id VARCHAR(100),
    event_id VARCHAR(100),
    image_url VARCHAR(500),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    INDEX idx_name (name),
    INDEX idx_category (category),
    INDEX idx_available (available),
    INDEX idx_owner_id (owner_id),
    INDEX idx_event_id (event_id),

    FOREIGN KEY (owner_id)
        REFERENCES users(id)
        ON DELETE SET NULL
        ON UPDATE CASCADE,

    FOREIGN KEY (event_id)
        REFERENCES events(id)
        ON DELETE CASCADE
        ON UPDATE CASCADE
);

-- =========================================================
-- SAMPLE USERS
-- =========================================================

INSERT INTO users
(id, username, email, password, role, first_name, last_name)
VALUES
('admin-001','admin','admin@eventhub.com','admin123','admin','System','Administrator')
ON DUPLICATE KEY UPDATE username=VALUES(username);


INSERT INTO users
(id, username, email, password, role, first_name, last_name, phone)
VALUES
('user-001','john_doe','john@example.com','password123','user','John','Doe','1234567890'),
('user-002','jane_smith','jane@example.com','password123','user','Jane','Smith','9876543210'),
('user-003','mike_wilson','mike@example.com','password123','user','Mike','Wilson','1122334455')
ON DUPLICATE KEY UPDATE username=VALUES(username);


-- =========================================================
-- SAMPLE EVENTS
-- =========================================================

INSERT INTO events
(id,title,description,category,date_time,location,max_attendees,price,image_url,status,created_by)
VALUES
('event-001','Tech Conference 2024','Annual technology conference','Technology','2024-12-15 09:00:00','Convention Center',500,99.99,'https://picsum.photos/400/300','upcoming','admin-001'),

('event-002','Music Festival','Summer music festival','Music','2024-07-20 14:00:00','City Park',2000,45.00,'https://picsum.photos/400/301','upcoming','admin-001'),

('event-003','Business Summit','Networking event','Business','2024-11-10 18:00:00','Business Hub',100,25.00,'https://picsum.photos/400/302','upcoming','admin-001')

ON DUPLICATE KEY UPDATE title=VALUES(title);


-- =========================================================
-- SAMPLE STALLS
-- =========================================================

INSERT INTO stalls
(id,name,description,category,price,available,owner_id,event_id,image_url)
VALUES
('stall-001','Food Court','Various food vendors','Food',500.00,1,'admin-001','event-001','https://picsum.photos/401/300'),

('stall-002','Tech Expo','Latest technology showcase','Technology',1000.00,1,'admin-001','event-001','https://picsum.photos/402/300'),

('stall-003','Art Gallery','Local artists display','Art',300.00,1,'admin-001','event-002','https://picsum.photos/403/300')

ON DUPLICATE KEY UPDATE name=VALUES(name);


-- =========================================================
-- CHECK TABLES
-- =========================================================

SHOW TABLES;

SELECT 'users' AS table_name, COUNT(*) FROM users
UNION ALL
SELECT 'events', COUNT(*) FROM events
UNION ALL
SELECT 'stalls', COUNT(*) FROM stalls;