-- FR-08: List open service requests
-- assigned to a selected technician

SELECT
    sr.request_id,
    t.full_name AS technician_name,
    c.full_name AS customer_name,
    sr.device_name,
    sr.fault_description,
    sr.status
FROM service_requests sr
JOIN technicians t
    ON sr.technician_id = t.technician_id
JOIN customers c
    ON sr.customer_id = c.customer_id
WHERE t.technician_id = 1
    AND sr.status NOT IN (
        'DELIVERED',
        'CLOSED_REJECTED'
    )
ORDER BY sr.request_id;

-- FR-08: List quotations awaiting
-- customer decision

SELECT
    q.quotation_id,
    sr.request_id,
    c.full_name AS customer_name,
    sr.device_name,
    q.amount,
    q.description,
    q.decision,
    q.created_at
FROM quotations q
JOIN service_requests sr
    ON q.request_id = sr.request_id
JOIN customers c
    ON sr.customer_id = c.customer_id
WHERE q.decision = 'PENDING'
    AND sr.status = 'AWAITING_APPROVAL'
ORDER BY q.quotation_id;