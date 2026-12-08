
-- Check whether the database already exists
IF DB_ID(N'badminton_booking_software') IS NULL
BEGIN
    CREATE DATABASE badminton_booking_software;
END;
GO

-- Select the database
USE badminton_booking_software;
GO

-- Verify the result
SELECT DB_NAME() AS CurrentDatabase;
GO

SELECT name
FROM sys.databases
WHERE name = 'badminton_booking_software';
GO


USE badminton_booking_software;
GO

-- =====================================
-- 1. USERS TABLE: USER MANAGEMENT
-- =====================================
CREATE TABLE users (
    id INT IDENTITY(1,1) PRIMARY KEY,
    full_name NVARCHAR(100) NOT NULL,
    email VARCHAR(150) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    phone VARCHAR(20),
    role VARCHAR(20) NOT NULL DEFAULT 'user',
    created_at DATETIME2 DEFAULT GETDATE(),

    CONSTRAINT chk_user_role
        CHECK (role IN ('user', 'admin'))
);
GO

-- =====================================
-- 2. FACILITIES TABLE: BADMINTON FACILITIES
-- =====================================
CREATE TABLE facilities (
    id INT IDENTITY(1,1) PRIMARY KEY,
    name NVARCHAR(150) NOT NULL,
    address NVARCHAR(255) NOT NULL,
    phone VARCHAR(20),
    description NVARCHAR(MAX),
    created_at DATETIME2 DEFAULT GETDATE()
);
GO

-- =====================================
-- 3. COURTS TABLE: BADMINTON COURTS
-- =====================================
CREATE TABLE courts (
    id INT IDENTITY(1,1) PRIMARY KEY,
    facility_id INT NOT NULL,
    court_name NVARCHAR(100) NOT NULL,
    price_per_hour DECIMAL(12,2) NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'available',

    CONSTRAINT chk_court_status
        CHECK (status IN ('available', 'maintenance')),

    CONSTRAINT chk_court_price
        CHECK (price_per_hour >= 0),

    CONSTRAINT fk_court_facility
        FOREIGN KEY (facility_id)
        REFERENCES facilities(id)
);
GO

-- =====================================
-- 4. BOOKINGS TABLE: COURT BOOKINGS
-- =====================================
CREATE TABLE bookings (
    id INT IDENTITY(1,1) PRIMARY KEY,
    user_id INT NOT NULL,
    court_id INT NOT NULL,
    start_time DATETIME2 NOT NULL,
    end_time DATETIME2 NOT NULL,
    total_price DECIMAL(12,2) NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'confirmed',
    created_at DATETIME2 DEFAULT GETDATE(),

    CONSTRAINT chk_booking_status
        CHECK (status IN ('confirmed', 'cancelled')),

    CONSTRAINT chk_booking_time
        CHECK (end_time > start_time),

    CONSTRAINT chk_booking_price
        CHECK (total_price >= 0),

    CONSTRAINT fk_booking_user
        FOREIGN KEY (user_id)
        REFERENCES users(id),

    CONSTRAINT fk_booking_court
        FOREIGN KEY (court_id)
        REFERENCES courts(id)
);
GO

-- =====================================
-- 5. REVIEWS TABLE: COURT REVIEWS
-- =====================================
CREATE TABLE reviews (
    id INT IDENTITY(1,1) PRIMARY KEY,
    user_id INT NOT NULL,
    facility_id INT NOT NULL,
    rating TINYINT NOT NULL,
    comment NVARCHAR(MAX),
    created_at DATETIME2 DEFAULT GETDATE(),

    CONSTRAINT chk_rating
        CHECK (rating BETWEEN 1 AND 5),

    CONSTRAINT fk_review_user
        FOREIGN KEY (user_id)
        REFERENCES users(id),

    CONSTRAINT fk_review_facility
        FOREIGN KEY (facility_id)
        REFERENCES facilities(id)
);
GO

USE badminton_booking_software;
GO

SELECT
    TABLE_NAME
FROM INFORMATION_SCHEMA.TABLES
WHERE TABLE_TYPE = 'BASE TABLE'
ORDER BY TABLE_NAME;
GO

EXEC sp_help 'users';
EXEC sp_help 'facilities';
EXEC sp_help 'courts';
EXEC sp_help 'bookings';
EXEC sp_help 'reviews';

SELECT * FROM users;
SELECT * FROM facilities;
SELECT * FROM courts;
SELECT * FROM bookings;
SELECT * FROM reviews;


USE badminton_booking_software;
GO

-- Add the facility if it does not already exist
IF NOT EXISTS (
    SELECT 1 FROM facilities
    WHERE name = N'Thanh Do Badminton Court'
)
BEGIN
    INSERT INTO facilities
        (name, address, phone, description)
    VALUES
        (
            N'Thanh Do Badminton Court',
            N'Hanoi',
            '0901234567',
            N'Badminton facility serving players'
        );
END;
GO

-- Get the facility ID
DECLARE @FacilityID INT;

SELECT @FacilityID = id
FROM facilities
WHERE name = N'Thanh Do Badminton Court';

-- Add five courts if they do not already exist
IF NOT EXISTS (
    SELECT 1 FROM courts
    WHERE facility_id = @FacilityID
)
BEGIN
    INSERT INTO courts
        (facility_id, court_name, price_per_hour)
    VALUES
        (@FacilityID, N'Court No. 1', 50000),
        (@FacilityID, N'Court No. 2', 50000),
        (@FacilityID, N'Court No. 3', 60000),
        (@FacilityID, N'Court No. 4', 60000),
        (@FacilityID, N'Court No. 5', 70000);
END;
GO

USE badminton_booking_software;
GO

SELECT * FROM facilities;

SELECT * FROM courts;
GO

USE badminton_booking_software;
GO

SELECT * FROM users;
GO

USE badminton_booking_software;
GO

SELECT
    id,
    full_name,
    email,
    password_hash,
    phone,
    role,
    created_at
FROM users;
GO


USE badminton_booking_software;
GO

SELECT
    b.id AS BookingID,
    u.full_name AS Customer,
    c.court_name AS CourtName,
    f.name AS FacilityName,
    b.start_time,
    b.end_time,
    b.total_price,
    b.status
FROM bookings b
INNER JOIN users u
    ON b.user_id = u.id
INNER JOIN courts c
    ON b.court_id = c.id
INNER JOIN facilities f
    ON c.facility_id = f.id
ORDER BY b.id DESC;
GO

--- Account ID not known yet ---
SELECT id, full_name, email
FROM users;

--- Check SQL data ---
USE badminton_booking_software;
GO

-- Check user accounts
SELECT * FROM users;

-- Check facilities
SELECT * FROM facilities;

-- Check courts
SELECT * FROM courts;

-- Check bookings
SELECT * FROM bookings;

-- Check reviews
SELECT * FROM reviews;
GO

--- Create an admin account ---
UPDATE users
SET role = 'admin'
WHERE email = 'admin@gmail.com';

SELECT id, full_name, email, role
FROM users;

USE badminton_booking_software;
GO

SELECT
    b.id AS BookingID,
    u.full_name AS Customer,
    c.court_name AS Court,
    b.start_time,
    b.end_time,
    b.total_price,
    b.status
FROM bookings b
JOIN users u ON b.user_id = u.id
JOIN courts c ON b.court_id = c.id
ORDER BY b.id DESC;

USE badminton_booking_software;
GO

UPDATE users
SET role = 'admin'
WHERE email = 'tannguyentrong8386@gmail.com';

SELECT id, full_name, email, role
FROM users;

USE badminton_booking_software;
GO

SELECT COLUMN_NAME, DATA_TYPE
FROM INFORMATION_SCHEMA.COLUMNS
WHERE TABLE_NAME = 'facilities'
ORDER BY ORDINAL_POSITION;

ALTER TABLE facilities
ALTER COLUMN description NVARCHAR(500) NULL;

USE badminton_booking_software;
GO

SELECT
    COLUMN_NAME,
    DATA_TYPE,
    CHARACTER_MAXIMUM_LENGTH
FROM INFORMATION_SCHEMA.COLUMNS
WHERE TABLE_NAME = 'facilities';

SELECT *
FROM facilities;




USE badminton_booking_software;
GO

SELECT
    c.id AS MaSan,
    c.court_name AS TenSan,
    f.name AS CoSo,
    c.price_per_hour AS GiaTheoGio,

    CASE
        WHEN c.status = 'maintenance'
            THEN N'Under Maintenance'

        WHEN EXISTS (
            SELECT 1
            FROM bookings b
            WHERE b.court_id = c.id
              AND b.status = 'pending_deposit'
              AND b.start_time > GETDATE()
        )
            THEN N'Awaiting Deposit'

        WHEN EXISTS (
            SELECT 1
            FROM bookings b
            WHERE b.court_id = c.id
              AND b.status = 'confirmed'
              AND b.end_time > GETDATE()
        )
            THEN N'Booked'

        ELSE N'Available'
    END AS TrangThai

FROM courts c
INNER JOIN facilities f
    ON c.facility_id = f.id
ORDER BY c.id;
GO

USE badminton_booking_software;
GO

IF COL_LENGTH('dbo.bookings', 'deposit_amount') IS NULL
BEGIN
    ALTER TABLE dbo.bookings
    ADD deposit_amount DECIMAL(12,2) NOT NULL
        CONSTRAINT DF_bookings_deposit_amount DEFAULT 0;
END
GO

IF COL_LENGTH('dbo.bookings', 'deposit_status') IS NULL
BEGIN
    ALTER TABLE dbo.bookings
    ADD deposit_status VARCHAR(20) NOT NULL
        CONSTRAINT DF_bookings_deposit_status DEFAULT 'not_required';
END
GO
USE badminton_booking_software;
GO

SELECT COLUMN_NAME
FROM INFORMATION_SCHEMA.COLUMNS
WHERE TABLE_NAME = 'bookings';

/*
Run this script once on the badminton_booking_software database
To allow the pending_deposit booking status and the reported deposit status.
*/
USE badminton_booking_software;
GO

IF EXISTS (
    SELECT 1 FROM sys.check_constraints
    WHERE name = 'chk_booking_status'
      AND parent_object_id = OBJECT_ID('dbo.bookings')
)
    ALTER TABLE dbo.bookings DROP CONSTRAINT chk_booking_status;
GO

IF NOT EXISTS (
    SELECT 1 FROM sys.check_constraints
    WHERE name = 'chk_booking_status'
      AND parent_object_id = OBJECT_ID('dbo.bookings')
)
BEGIN
    ALTER TABLE dbo.bookings
    ADD CONSTRAINT chk_booking_status
    CHECK (status IN ('pending_deposit', 'confirmed', 'cancelled'));
END
GO

IF COL_LENGTH('dbo.bookings', 'deposit_amount') IS NULL
BEGIN
    ALTER TABLE dbo.bookings
    ADD deposit_amount DECIMAL(12,2) NOT NULL
        CONSTRAINT DF_bookings_deposit_amount DEFAULT 0;
END
GO

IF COL_LENGTH('dbo.bookings', 'deposit_status') IS NULL
BEGIN
    ALTER TABLE dbo.bookings
    ADD deposit_status VARCHAR(20) NOT NULL
        CONSTRAINT DF_bookings_deposit_status DEFAULT 'not_required';
END
GO

-- Ensure the deposit_status column can store pending/reported/paid values
IF EXISTS (
    SELECT 1 FROM sys.check_constraints
    WHERE parent_object_id = OBJECT_ID('dbo.bookings')
      AND definition LIKE '%deposit_status%'
)
BEGIN
    DECLARE @sql NVARCHAR(MAX) = N'';
    SELECT @sql = @sql + N'ALTER TABLE dbo.bookings DROP CONSTRAINT '
        + QUOTENAME(name) + N';'
    FROM sys.check_constraints
    WHERE parent_object_id = OBJECT_ID('dbo.bookings')
      AND definition LIKE '%deposit_status%';
    EXEC sp_executesql @sql;
END
GO

SELECT
    id,
    status,
    deposit_status,
    created_at,
    DATEDIFF(
        SECOND,
        created_at,
        GETDATE()
    ) AS elapsed_seconds
FROM bookings
WHERE id = 15;

EXEC sp_help 'courts';
EXEC sp_help 'facilities';

SELECT id, name
FROM facilities
ORDER BY id

USE badminton_booking_software;
GO

SELECT DB_NAME() AS CurrentDatabase;
GO
SELECT TABLE_SCHEMA, TABLE_NAME
FROM INFORMATION_SCHEMA.TABLES
WHERE TABLE_NAME = 'facilities';
GO

SELECT *
FROM dbo.facilities;
GO

SELECT id
FROM dbo.facilities
WHERE name = 'Thuan Thien Badminton Court';