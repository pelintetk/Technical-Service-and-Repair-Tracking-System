PRAGMA foreign_keys = ON;

BEGIN TRANSACTION;

-- Sample customers
INSERT INTO customers
(customer_id, full_name, email, phone)
VALUES
(1, 'Ayse Yilmaz', 'ayse@example.com', '5550000001'),
(2, 'Mehmet Kaya', 'mehmet@example.com', '5550000002'),
(3, 'Elif Demir', 'elif@example.com', '5550000003');

-- Sample service officers
INSERT INTO service_officers
(officer_id, full_name, email)
VALUES
(1, 'Can Aydin', 'can@example.com'),
(2, 'Deniz Celik', 'deniz@example.com');

-- Sample technicians
INSERT INTO technicians
(technician_id, full_name, email, specialization)
VALUES
(1, 'Ahmet Yildiz', 'ahmet@example.com', 'Computer Repair'),
(2, 'Zeynep Arslan', 'zeynep@example.com', 'Electronics Repair');
-- Sample service requests
INSERT INTO service_requests
(request_id, customer_id, device_name, fault_description)
VALUES
(1, 1, 'Laptop', 'Device does not turn on'),
(2, 2, 'Smartphone', 'Broken screen'),
(3, 3, 'Tablet', 'Battery problem'),
(4, 1, 'Monitor', 'Display flickering'),
(5, 2, 'Printer', 'Paper jam'),
(6, 3, 'Television', 'No sound');
-- Assign technicians
UPDATE service_requests
SET officer_id = 1,
    technician_id = 1,
    status = 'ASSIGNED'
WHERE request_id IN (1, 2, 5);

UPDATE service_requests
SET officer_id = 2,
    technician_id = 2,
    status = 'ASSIGNED'
WHERE request_id IN (3, 4, 6);
-- Record device inspections
UPDATE service_requests
SET inspection_notes = 'Motherboard failure',
    status = 'INSPECTED'
WHERE request_id = 1;

UPDATE service_requests
SET inspection_notes = 'Screen replacement required',
    status = 'INSPECTED'
WHERE request_id = 2;

UPDATE service_requests
SET inspection_notes = 'Battery replacement required',
    status = 'INSPECTED'
WHERE request_id = 3;

UPDATE service_requests
SET inspection_notes = 'Display cable damaged',
    status = 'INSPECTED'
WHERE request_id = 4;

UPDATE service_requests
SET inspection_notes = 'Speaker malfunction',
    status = 'INSPECTED'
WHERE request_id = 6;
-- Create price quotations
INSERT INTO quotations
(quotation_id, request_id, amount, description)
VALUES
(1, 1, 3500, 'Motherboard repair'),
(2, 2, 2200, 'Screen replacement'),
(3, 3, 1200, 'Battery replacement'),
(4, 4, 850, 'Display cable replacement'),
(5, 6, 1500, 'Speaker replacement');
-- Accept quotations
UPDATE quotations
SET decision = 'ACCEPTED',
    decided_at = CURRENT_TIMESTAMP
WHERE quotation_id IN (1, 4);

-- Reject quotation
UPDATE quotations
SET decision = 'REJECTED',
    decided_at = CURRENT_TIMESTAMP
WHERE quotation_id = 3;
-- Start approved repairs
UPDATE service_requests
SET status = 'IN_REPAIR',
    repair_started_at = CURRENT_TIMESTAMP
WHERE request_id IN (1, 4);
-- Complete repair
UPDATE service_requests
SET status = 'REPAIRED',
    repair_completed_at = CURRENT_TIMESTAMP
WHERE request_id = 4;

-- Deliver repaired device
UPDATE service_requests
SET status = 'DELIVERED',
    delivered_at = CURRENT_TIMESTAMP
WHERE request_id = 4;

COMMIT;