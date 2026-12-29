from django.db import models


class Customers(models.Model):
    customer_id = models.AutoField(primary_key=True)
    full_name = models.TextField()
    email = models.TextField(unique=True)
    phone = models.TextField()

    def __str__(self):
        return self.full_name

    class Meta:
        managed = False
        db_table = 'customers'


class ServiceOfficers(models.Model):
    officer_id = models.AutoField(primary_key=True)
    full_name = models.TextField()
    email = models.TextField(unique=True)

    def __str__(self):
        return self.full_name

    class Meta:
        managed = False
        db_table = 'service_officers'


class Technicians(models.Model):
    technician_id = models.AutoField(primary_key=True)
    full_name = models.TextField()
    email = models.TextField(unique=True)
    specialization = models.TextField()

    def __str__(self):
        return self.full_name

    class Meta:
        managed = False
        db_table = 'technicians'


class ServiceRequests(models.Model):

    STATUS_CHOICES = [
        ('CREATED', 'Created'),
        ('ASSIGNED', 'Assigned'),
        ('INSPECTED', 'Inspected'),
        ('AWAITING_APPROVAL', 'Awaiting Approval'),
        ('APPROVED', 'Approved'),
        ('IN_REPAIR', 'In Repair'),
        ('REPAIRED', 'Repaired'),
        ('DELIVERED', 'Delivered'),
        ('CLOSED_REJECTED', 'Closed - Rejected'),
    ]

    request_id = models.AutoField(primary_key=True)

    customer = models.ForeignKey(
        Customers, models.DO_NOTHING
    )

    officer = models.ForeignKey(
        ServiceOfficers, models.DO_NOTHING,
        blank=True, null=True
    )

    technician = models.ForeignKey(
        Technicians, models.DO_NOTHING,
        blank=True, null=True
    )

    device_name = models.TextField()
    fault_description = models.TextField()
    inspection_notes = models.TextField(
        blank=True, null=True
    )

    status = models.TextField(
        choices=STATUS_CHOICES,
        default='CREATED'
    )

    created_at = models.TextField(
        db_default=models.Func(
            function='CURRENT_TIMESTAMP',
            template='CURRENT_TIMESTAMP'
        )
    )

    repair_started_at = models.TextField(
        blank=True, null=True
    )

    repair_completed_at = models.TextField(
        blank=True, null=True
    )

    delivered_at = models.TextField(
        blank=True, null=True
    )

    def __str__(self):
        return f"#{self.request_id} - {self.device_name}"

    class Meta:
        managed = False
        db_table = 'service_requests'


class Quotations(models.Model):

    DECISION_CHOICES = [
        ('PENDING', 'Pending'),
        ('ACCEPTED', 'Accepted'),
        ('REJECTED', 'Rejected'),
    ]

    quotation_id = models.AutoField(primary_key=True)

    request = models.OneToOneField(
        ServiceRequests, models.DO_NOTHING
    )

    amount = models.DecimalField(
        max_digits=12,
        decimal_places=2
    )

    description = models.TextField()

    decision = models.TextField(
        choices=DECISION_CHOICES,
        default='PENDING'
    )

    created_at = models.TextField(
        db_default=models.Func(
            function='CURRENT_TIMESTAMP',
            template='CURRENT_TIMESTAMP'
        )
    )

    decided_at = models.TextField(
        blank=True, null=True
    )

    def __str__(self):
        return f"Quotation #{self.quotation_id}"

    class Meta:
        managed = False
        db_table = 'quotations'
class UserProfile(models.Model):

    ROLE_CHOICES = [
        ('CUSTOMER', 'Customer'),
        ('OFFICER', 'Service Officer'),
        ('TECHNICIAN', 'Technician'),
    ]

    user = models.OneToOneField(
        'auth.User',
        on_delete=models.CASCADE
    )

    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES
    )

    customer = models.OneToOneField(
        Customers,
        on_delete=models.PROTECT,
        null=True,
        blank=True
    )

    officer = models.OneToOneField(
        ServiceOfficers,
        on_delete=models.PROTECT,
        null=True,
        blank=True
    )

    technician = models.OneToOneField(
        Technicians,
        on_delete=models.PROTECT,
        null=True,
        blank=True
    )

    def __str__(self):
        return f"{self.user.username} - {self.role}"