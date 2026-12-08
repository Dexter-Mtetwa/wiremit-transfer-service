-- Customers
INSERT INTO customers (first_name, last_name, email)
VALUES
    ('James', 'Moyo', 'james.moyo@example.com'),
    ('Sarah', 'Dube', 'sarah.dube@example.com'),
    ('Michael', 'Ncube', 'michael.ncube@example.com'),
    ('Emily', 'Ndlovu', 'emily.ndlovu@example.com');

-- Recipients
INSERT INTO recipients (
    customer_id, first_name, last_name, account_number, bank_name
)
VALUES
    (1, 'Peter', 'Smith', '0012345678', 'CBZ Bank'),
    (1, 'Mary', 'Jones', '0023456789', 'Stanbic Bank'),
    (2, 'David', 'Brown', '0034567890', 'FBC Bank'),
    (3, 'Grace', 'Wilson', '0045678901', 'NMB Bank');

-- Transfers
INSERT INTO transfers (
    customer_id, recipient_id, amount, fee, total, status, created_at
)
VALUES
    (1, 1, 100.00, 3.00, 103.00, 'PENDING', NOW() - INTERVAL '2 hours'),
    (1, 2,  50.00, 2.00,  52.00, 'PAID', NOW() - INTERVAL '3 days'),
    (1, 1, 250.00, 7.50, 257.50, 'FAILED', NOW() - INTERVAL '5 days'),
    (1, 2,  20.00, 2.00,  22.00, 'CANCELLED', NOW() - INTERVAL '10 days'),
    (2, 3, 1000.00, 30.00, 1030.00, 'PAID', NOW() - INTERVAL '1 day'),
    (2, 3,  75.00, 2.25,  77.25, 'PENDING', NOW() - INTERVAL '30 minutes'),
    (2, 3, 150.00, 4.50, 154.50, 'PAID', NOW() - INTERVAL '6 days'),
    (3, 4,  10.00, 2.00,  12.00, 'PENDING', NOW() - INTERVAL '3 hours'),
    (3, 4, 500.00, 15.00, 515.00, 'FAILED', NOW() - INTERVAL '8 days'),
    (3, 4,  80.00, 2.40,  82.40, 'PAID', NOW() - INTERVAL '2 days');