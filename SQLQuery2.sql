USE badminton_booking_software;
GO

SELECT
    c.id,
    c.court_name,
    c.status AS CourtOperationalStatus,
    b.status AS BookingStatus,
    b.deposit_status AS DepositStatus
FROM courts c
LEFT JOIN bookings b ON b.court_id = c.id
ORDER BY c.id;