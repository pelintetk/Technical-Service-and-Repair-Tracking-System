PRAGMA foreign_keys = ON;

-- Customer table
CREATE TABLE customers (
    customer_id INTEGER PRIMARY KEY,
    full_name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    phone TEXT NOT NULL
);

-- Service officer table
CREATE TABLE service_officers (
    officer_id INTEGER PRIMARY KEY,
    full_name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE
);

-- Technician table
CREATE TABLE technicians (
    technician_id INTEGER PRIMARY KEY,
    full_name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    specialization TEXT NOT NULL
);
-- Service request table
CREATE TABLE service_requests (
    request_id INTEGER PRIMARY KEY,
    customer_id INTEGER NOT NULL,
    officer_id INTEGER,
    technician_id INTEGER,
    device_name TEXT NOT NULL,
    fault_description TEXT NOT NULL,
    inspection_notes TEXT,

    status TEXT NOT NULL DEFAULT 'CREATED'
        CHECK (status IN (
            'CREATED',
            'ASSIGNED',
            'INSPECTED',
            'AWAITING_APPROVAL',
            'APPROVED',
            'IN_REPAIR',
            'REPAIRED',
            'DELIVERED',
            'CLOSED_REJECTED'
        )),

    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    repair_started_at TEXT,
    repair_completed_at TEXT,
    delivered_at TEXT,

    FOREIGN KEY (customer_id)
        REFERENCES customers(customer_id),

    FOREIGN KEY (officer_id)
        REFERENCES service_officers(officer_id),

    FOREIGN KEY (technician_id)
        REFERENCES technicians(technician_id),

    CHECK (
        status = 'CREATED'
        OR (officer_id IS NOT NULL AND technician_id IS NOT NULL)
    ),

    CHECK (
        status IN ('CREATED', 'ASSIGNED')
        OR inspection_notes IS NOT NULL
    )
);
-- Price quotation table
CREATE TABLE quotations (
    quotation_id INTEGER PRIMARY KEY,
    request_id INTEGER NOT NULL UNIQUE,

    amount NUMERIC NOT NULL
        CHECK (
            typeof(amount) IN ('integer', 'real')
            AND amount > 0
        ),

    description TEXT NOT NULL,

    decision TEXT NOT NULL DEFAULT 'PENDING'
        CHECK (decision IN (
            'PENDING',
            'ACCEPTED',
            'REJECTED'
        )),

    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    decided_at TEXT,

    FOREIGN KEY (request_id)
        REFERENCES service_requests(request_id),

    CHECK (
        (decision = 'PENDING' AND decided_at IS NULL)
        OR
        (decision IN ('ACCEPTED', 'REJECTED')
         AND decided_at IS NOT NULL)
    )
);
CREATE TRIGGER check_inspection_before_quotation
BEFORE INSERT ON quotations
FOR EACH ROW
WHEN NOT EXISTS (
    SELECT 1
    FROM service_requests
    WHERE request_id = NEW.request_id
      AND status = 'INSPECTED'
)
BEGIN
    SELECT RAISE(ABORT,
        'Device inspection must be completed first.');
END;
CREATE TRIGGER update_status_after_quotation
AFTER INSERT ON quotations
FOR EACH ROW
BEGIN
    UPDATE service_requests
    SET status = 'AWAITING_APPROVAL'
    WHERE request_id = NEW.request_id;
END;
CREATE TRIGGER update_status_after_decision
AFTER UPDATE OF decision ON quotations
FOR EACH ROW
WHEN OLD.decision = 'PENDING'
BEGIN
    UPDATE service_requests
    SET status = CASE
        WHEN NEW.decision = 'ACCEPTED'
            THEN 'APPROVED'
        WHEN NEW.decision = 'REJECTED'
            THEN 'CLOSED_REJECTED'
        ELSE 'AWAITING_APPROVAL'
    END
    WHERE request_id = NEW.request_id;
END;
CREATE TRIGGER prevent_unapproved_repair
BEFORE UPDATE ON service_requests
FOR EACH ROW
WHEN (
    NEW.status IN (
        'APPROVED',
        'IN_REPAIR',
        'REPAIRED',
        'DELIVERED'
    )
    OR NEW.repair_started_at IS NOT NULL
    OR NEW.repair_completed_at IS NOT NULL
    OR NEW.delivered_at IS NOT NULL
)
AND NOT EXISTS (
    SELECT 1
    FROM quotations
    WHERE request_id = NEW.request_id
      AND decision = 'ACCEPTED'
)
BEGIN
    SELECT RAISE(ABORT,
        'Repair requires an accepted quotation.');
END;
CREATE TRIGGER prevent_decision_change
BEFORE UPDATE OF decision ON quotations
FOR EACH ROW
WHEN OLD.decision IN ('ACCEPTED', 'REJECTED')
AND NEW.decision <> OLD.decision
BEGIN
    SELECT RAISE(ABORT,
        'Customer decision is final.');
END;
CREATE TRIGGER validate_status_transition
BEFORE UPDATE OF status ON service_requests
FOR EACH ROW
WHEN OLD.status <> NEW.status
AND NOT (
    (OLD.status = 'CREATED'
        AND NEW.status = 'ASSIGNED')
    OR
    (OLD.status = 'ASSIGNED'
        AND NEW.status = 'INSPECTED')
    OR
    (OLD.status = 'INSPECTED'
        AND NEW.status = 'AWAITING_APPROVAL')
    OR
    (OLD.status = 'AWAITING_APPROVAL'
        AND NEW.status IN (
            'APPROVED', 'CLOSED_REJECTED'
        ))
    OR
    (OLD.status = 'APPROVED'
        AND NEW.status = 'IN_REPAIR')
    OR
    (OLD.status = 'IN_REPAIR'
        AND NEW.status = 'REPAIRED')
    OR
    (OLD.status = 'REPAIRED'
        AND NEW.status = 'DELIVERED')
)
BEGIN
    SELECT RAISE(ABORT,
        'Invalid service request status transition.');
END;
CREATE TRIGGER validate_initial_request
BEFORE INSERT ON service_requests
FOR EACH ROW
WHEN NEW.status <> 'CREATED'
OR NEW.repair_started_at IS NOT NULL
OR NEW.repair_completed_at IS NOT NULL
OR NEW.delivered_at IS NOT NULL
BEGIN
    SELECT RAISE(ABORT,
        'New requests must start in CREATED status.');
END;

CREATE TRIGGER validate_initial_quotation
BEFORE INSERT ON quotations
FOR EACH ROW
WHEN NEW.decision <> 'PENDING'
BEGIN
    SELECT RAISE(ABORT,
        'New quotations must start as PENDING.');
END;
CREATE TRIGGER prevent_quotation_reassignment
BEFORE UPDATE OF request_id ON quotations
FOR EACH ROW
WHEN OLD.request_id <> NEW.request_id
BEGIN
    SELECT RAISE(ABORT,
        'Quotation cannot be moved to another request.');
END;
CREATE TRIGGER prevent_quotation_deletion
BEFORE DELETE ON quotations
FOR EACH ROW
BEGIN
    SELECT RAISE(ABORT,
        'Quotation cannot be deleted.');
END;
CREATE TRIGGER validate_quotation_status
BEFORE UPDATE ON service_requests
FOR EACH ROW
WHEN (
    NEW.status = 'AWAITING_APPROVAL'
    AND NOT EXISTS (
        SELECT 1 FROM quotations
        WHERE request_id = NEW.request_id
        AND decision = 'PENDING'
    )
)
OR (
    NEW.status = 'CLOSED_REJECTED'
    AND NOT EXISTS (
        SELECT 1 FROM quotations
        WHERE request_id = NEW.request_id
        AND decision = 'REJECTED'
    )
)
BEGIN
    SELECT RAISE(ABORT,
        'Request status must match quotation decision.');
END;
CREATE TRIGGER validate_repair_dates
BEFORE UPDATE ON service_requests
FOR EACH ROW
WHEN NOT (
    CASE
        WHEN NEW.status = 'IN_REPAIR' THEN
            NEW.repair_started_at IS NOT NULL
            AND NEW.repair_completed_at IS NULL
            AND NEW.delivered_at IS NULL

        WHEN NEW.status = 'REPAIRED' THEN
            NEW.repair_started_at IS NOT NULL
            AND NEW.repair_completed_at IS NOT NULL
            AND NEW.delivered_at IS NULL

        WHEN NEW.status = 'DELIVERED' THEN
            NEW.repair_started_at IS NOT NULL
            AND NEW.repair_completed_at IS NOT NULL
            AND NEW.delivered_at IS NOT NULL

        ELSE
            NEW.repair_started_at IS NULL
            AND NEW.repair_completed_at IS NULL
            AND NEW.delivered_at IS NULL
    END
)
BEGIN
    SELECT RAISE(ABORT,
        'Repair dates must match request status.');
END;