USE badda_farm;

-- Demo logins:
-- admin@farm.com / admin123
-- worker@farm.com / worker123
-- customer@farm.com / customer123

INSERT INTO `User` (user_id, name, email, password, phone) VALUES
(1, 'Kaif Ahmed',     'admin@farm.com',    'pbkdf2_sha256$bfadmin01$f4a51c43fd6b6f2ba2fad36c1054226ffab3c1444df7716b08ad7be78633ab46', '01711-000001'),
(2, 'Fahim Hasan',    'worker@farm.com',   'pbkdf2_sha256$bfworker1$1fa233626e914f040dae4f830ee8e32162e1d4122cbdbffacb26fe638df51338', '01711-000002'),
(3, 'Rahim Uddin',    'customer@farm.com', 'pbkdf2_sha256$bfcust001$7556670d40f6e4977ab5acb2a93cfb7f26cda25d778dc6f69c76fd1810f46f2d', '01711-000003'),
(4, 'Riaz Uddin',     'riaz@farm.com',     'pbkdf2_sha256$bfworker1$1fa233626e914f040dae4f830ee8e32162e1d4122cbdbffacb26fe638df51338', '01711-000004'),
(5, 'Karim Mia',      'karim@farm.com',    'pbkdf2_sha256$bfworker1$1fa233626e914f040dae4f830ee8e32162e1d4122cbdbffacb26fe638df51338', '01711-000005'),
(6, 'Tariqul Islam',  'tariq@mail.com',    'pbkdf2_sha256$bfcust001$7556670d40f6e4977ab5acb2a93cfb7f26cda25d778dc6f69c76fd1810f46f2d', '01712-448811'),
(7, 'Nusrat Jahan',   'nusrat@mail.com',   'pbkdf2_sha256$bfcust001$7556670d40f6e4977ab5acb2a93cfb7f26cda25d778dc6f69c76fd1810f46f2d', '01819-221190'),
(8, 'Sajjad Hossain', 'sajjad@mail.com',   'pbkdf2_sha256$bfcust001$7556670d40f6e4977ab5acb2a93cfb7f26cda25d778dc6f69c76fd1810f46f2d', '01911-334455');

INSERT INTO Admin (user_id, designation) VALUES
(1, 'Farm Owner');

INSERT INTO Worker (user_id, hire_date, salary) VALUES
(2, '2024-03-10', 18000.00),
(4, '2024-07-01', 16500.00),
(5, '2025-01-15', 15500.00);

INSERT INTO Customer (user_id, delivery_address, nid_number) VALUES
(3, 'House 14, Road 6, Badda, Dhaka', '1992261045821'),
(6, 'Flat 4B, Banani, Dhaka',         '1989261098342'),
(7, 'House 22, Gulshan 1, Dhaka',     '1995261077419'),
(8, 'Sector 7, Uttara, Dhaka',        '1990261066510');

INSERT INTO Shed (shed_id, shed_name, location, capacity) VALUES
(1, 'Shed 01 - North Barn', 'North Block', 12),
(2, 'Shed 02 - Premium',    'East Block',  10),
(3, 'Shed 03 - West Care',  'West Block',   8);

INSERT INTO Worker_Shed (worker_id, shed_id) VALUES
(2, 1),
(2, 2),
(4, 2),
(5, 3);

INSERT INTO PricingRate (rate_id, price_per_kg, effective_date) VALUES
(1, 480.00, '2026-08-01'),
(2, 500.00, '2026-10-15'),
(3, 520.00, '2026-12-01');

INSERT INTO Cattle (tag_number, breed, gender, date_of_birth, selling_price, shed_id, rate_id) VALUES
('T-004', 'Sahiwal',        'Bull', '2024-06-10', 270400.00, 1, 3),
('R-012', 'Brahman',        'Bull', '2024-08-02', 255000.00, 2, 3),
('M-009', 'Friesian Cross', 'Bull', '2024-03-15', 291200.00, 2, 3),
('D-015', 'Deshi Golden',   'Bull', '2024-11-01', 205000.00, 1, 3),
('B-021', 'Black Angus',    'Bull', '2024-02-14', 290000.00, 2, 3),
('S-018', 'Sahiwal',        'Bull', '2024-09-05', 231920.00, 1, 3),
('G-024', 'Deshi Golden',   'Bull', '2024-10-12', 205920.00, 3, 3),
('A-031', 'Black Angus',    'Bull', '2024-04-10', 285000.00, 2, 3);

-- A-031 is farm-born so it has no Purchase row
INSERT INTO Purchase (seller_name, purchase_date, purchase_price, tag_number) VALUES
('Sirajganj Haat',     '2026-01-18', 195000.00, 'T-004'),
('Pabna Agro',         '2026-02-04', 182000.00, 'R-012'),
('Kushtia Trader',     '2026-02-20', 210000.00, 'M-009'),
('Bogura Farm',        '2026-01-25', 148000.00, 'D-015'),
('Rajshahi Livestock', '2026-01-12', 209000.00, 'B-021'),
('Tangail Farm',       '2026-03-02', 164000.00, 'S-018'),
('Natore Farm',        '2026-02-14', 152000.00, 'G-024');

INSERT INTO FeedType (feed_id, feed_name, stock_qty, unit) VALUES
(1, 'Napier Grass',     1200.00, 'kg'),
(2, 'Wheat Bran Mix',    540.00, 'kg'),
(3, 'Corn Silage',       820.00, 'kg'),
(4, 'Mustard Oil Cake',  115.00, 'kg');

INSERT INTO Feeds (worker_id, feed_id, tag_number, feeding_datetime, quantity) VALUES
(2, 1, 'T-004', '2026-12-17 08:15:00', 14.00),
(2, 2, 'R-012', '2026-12-17 08:40:00', 10.50),
(4, 3, 'M-009', '2026-12-17 09:05:00', 15.00),
(2, 1, 'S-018', '2026-12-18 07:50:00', 12.00),
(5, 4, 'G-024', '2026-12-18 08:30:00',  4.50);

INSERT INTO WeightRecord (recorded_date, weight, tag_number, worker_id) VALUES
('2026-09-01', 504.00, 'T-004', 2),
('2026-10-15', 512.00, 'T-004', 2),
('2026-12-01', 520.00, 'T-004', 2),
('2026-09-01', 473.00, 'R-012', 4),
('2026-12-01', 485.00, 'R-012', 4),
('2026-09-01', 541.00, 'M-009', 4),
('2026-12-01', 560.00, 'M-009', 4),
('2026-09-01', 381.00, 'D-015', 2),
('2026-12-01', 390.00, 'D-015', 2),
('2026-09-01', 518.00, 'B-021', 4),
('2026-12-01', 540.00, 'B-021', 4),
('2026-09-01', 432.00, 'S-018', 2),
('2026-12-01', 446.00, 'S-018', 2),
('2026-10-01', 384.00, 'G-024', 5),
('2026-12-01', 396.00, 'G-024', 5),
('2026-10-01', 524.00, 'A-031', 4),
('2026-12-01', 538.00, 'A-031', 4);

INSERT INTO HealthRecord (record_type, status, description, record_date, next_checkup, tag_number, worker_id) VALUES
('Intake Check', 'Healthy',         'Initial intake exam passed',                '2026-01-18', '2026-04-18', 'T-004', 2),
('Vaccination',  'Healthy',         'FMD and Anthrax seasonal booster',          '2026-10-12', '2027-01-12', 'T-004', 2),
('Intake Check', 'Healthy',         'Initial intake exam passed',                '2026-02-04', '2026-05-04', 'R-012', 4),
('Vet Checkup',  'Healthy',         'Routine pre-season physical cleared',       '2026-11-22', '2027-02-22', 'R-012', 4),
('Intake Check', 'Healthy',         'Initial intake exam passed',                '2026-02-20', '2026-05-20', 'M-009', 4),
('Treatment',    'Needs Attention', 'Mild hoof tenderness, follow-up scheduled', '2026-12-02', '2026-12-22', 'M-009', 4),
('Intake Check', 'Healthy',         'Initial intake exam passed',                '2026-01-25', '2026-04-25', 'D-015', 2),
('Vaccination',  'Healthy',         'Cleared for Qurbani delivery',              '2026-11-10', NULL,         'D-015', 2),
('Intake Check', 'Healthy',         'Initial intake exam passed',                '2026-01-12', '2026-04-12', 'B-021', 4),
('Vet Checkup',  'Healthy',         'Good coat and steady weight gain',          '2026-11-18', NULL,         'B-021', 4),
('Intake Check', 'Healthy',         'Initial intake exam passed',                '2026-03-02', '2026-06-02', 'S-018', 2),
('Vaccination',  'Healthy',         'BQ and HS vaccine given',                   '2026-10-28', '2027-01-28', 'S-018', 2),
('Intake Check', 'Healthy',         'Initial intake exam passed',                '2026-02-14', '2026-05-14', 'G-024', 5),
('Treatment',    'Under Treatment', 'Deworming course in progress',              '2026-12-05', '2026-12-20', 'G-024', 5),
('Intake Check', 'Healthy',         'Farm-born calf admitted to shed',           '2026-04-10', '2026-07-10', 'A-031', 4),
('Vet Checkup',  'Healthy',         'Healthy and ready for sale',                '2026-11-26', '2027-02-26', 'A-031', 4);

INSERT INTO CustomerOrder (order_id, order_date, order_status, customer_id) VALUES
(101, '2026-11-24', 'Confirmed', 8),
(102, '2026-11-29', 'Confirmed', 3),
(103, '2026-12-04', 'Reserved',  7),
(104, '2026-11-18', 'Cancelled', 3);

INSERT INTO Order_Contains (order_id, tag_number) VALUES
(101, 'D-015'),
(102, 'B-021'),
(103, 'T-004'),
(104, 'S-018');

INSERT INTO Payment (amount, payment_method, payment_date, payment_status, order_id) VALUES
(205000.00, 'Nagad',         '2026-11-24', 'Verified', 101),
(290000.00, 'Bank Transfer', '2026-11-29', 'Verified', 102),
(270400.00, 'Bank Transfer', '2026-12-04', 'Pending',  103),
(231920.00, 'bKash',         '2026-11-18', 'Rejected', 104);
