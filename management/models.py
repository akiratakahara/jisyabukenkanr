from django.db import models
from django.core.validators import MinValueValidator


class Property(models.Model):
    name = models.CharField(max_length=200)
    address = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name


class Unit(models.Model):
    STATUS_CHOICES = [
        ('VACANT', '空室'),
        ('OCCUPIED', '入居中'),
        ('REPAIRING', '原状回復中'),
    ]

    property = models.ForeignKey(Property, on_delete=models.CASCADE, related_name='units')
    unit_number = models.CharField(max_length=50)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='VACANT')
    vacant_since = models.DateField(null=True, blank=True, verbose_name='空室開始日')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.property.name} - {self.unit_number}"

    class Meta:
        unique_together = ['property', 'unit_number']


class Lease(models.Model):
    unit = models.ForeignKey(Unit, on_delete=models.CASCADE, related_name='leases')
    tenant_name = models.CharField(max_length=200)
    start_date = models.DateField()
    end_date = models.DateField(null=True, blank=True)
    monthly_rent = models.DecimalField(max_digits=10, decimal_places=0, validators=[MinValueValidator(0)])
    is_active = models.BooleanField(default=True)
    renewal_notice_deadline = models.DateField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.unit} - {self.tenant_name}"


class Category(models.Model):
    ENTRY_TYPE_CHOICES = [
        ('INCOME', '収入'),
        ('EXPENSE', '支出'),
    ]

    TAX_TYPE_CHOICES = [
        ('TAXABLE', '課税'),
        ('RES_NON_TAX', '非課税（居住用）'),
        ('OUT_OF_SCOPE', '対象外'),
    ]

    name = models.CharField(max_length=100)
    entry_type_default = models.CharField(max_length=20, choices=ENTRY_TYPE_CHOICES)
    tax_category_default = models.CharField(max_length=20, choices=TAX_TYPE_CHOICES)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name

    class Meta:
        verbose_name_plural = 'Categories'


class IncomeExpense(models.Model):
    ENTRY_TYPE_CHOICES = [
        ('INCOME', '収入'),
        ('EXPENSE', '支出'),
    ]

    TAX_CATEGORY_CHOICES = [
        ('TAXABLE', '課税'),
        ('RES_NON_TAX', '非課税（居住用）'),
        ('OUT_OF_SCOPE', '対象外'),
    ]

    date = models.DateField()
    property = models.ForeignKey(Property, on_delete=models.CASCADE, related_name='income_expenses', null=True, blank=True)
    unit = models.ForeignKey(Unit, on_delete=models.CASCADE, related_name='income_expenses', null=True, blank=True)
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='income_expenses')
    entry_type = models.CharField(max_length=20, choices=ENTRY_TYPE_CHOICES)
    tax_category = models.CharField(max_length=20, choices=TAX_CATEGORY_CHOICES)
    amount = models.DecimalField(max_digits=10, decimal_places=0, validators=[MinValueValidator(0)])
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def save(self, *args, **kwargs):
        """Categoryから自動的にentry_typeとtax_categoryを設定"""
        if self.category:
            self.entry_type = self.category.entry_type_default
            self.tax_category = self.category.tax_category_default
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.date} - {self.category.name} - {self.amount}円"


class Task(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    due_date = models.DateField(null=True, blank=True)
    is_completed = models.BooleanField(default=False)
    unique_key = models.CharField(max_length=200, unique=True, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title

    class Meta:
        ordering = ['due_date', 'created_at']

