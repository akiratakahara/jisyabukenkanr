from django.contrib import admin
from django.utils.html import format_html
from .models import Property, Unit, Lease, Category, IncomeExpense, Task


@admin.register(Property)
class PropertyAdmin(admin.ModelAdmin):
    list_display = ['name', 'address', 'created_at']
    search_fields = ['name', 'address']


@admin.register(Unit)
class UnitAdmin(admin.ModelAdmin):
    list_display = ['property', 'unit_number', 'status', 'vacant_since', 'created_at']
    list_filter = ['status', 'property']
    search_fields = ['unit_number', 'property__name']


@admin.register(Lease)
class LeaseAdmin(admin.ModelAdmin):
    list_display = ['unit', 'tenant_name', 'start_date', 'end_date', 'is_active', 'renewal_notice_deadline']
    list_filter = ['is_active', 'start_date']
    search_fields = ['tenant_name', 'unit__unit_number', 'unit__property__name']


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'entry_type_default', 'tax_category_default']
    list_filter = ['entry_type_default', 'tax_category_default']


@admin.register(IncomeExpense)
class IncomeExpenseAdmin(admin.ModelAdmin):
    list_display = ['date', 'property', 'unit', 'category', 'colored_entry_type', 'colored_amount', 'description']
    list_filter = ['entry_type', 'category', 'date']
    search_fields = ['description', 'category__name', 'property__name', 'unit__unit_number']
    date_hierarchy = 'date'
    readonly_fields = ('entry_type', 'tax_category')  # Categoryから自動設定されるため読み取り専用

    def colored_entry_type(self, obj):
        """EntryTypeを色分けして表示"""
        if obj.entry_type == 'INCOME':
            return format_html(
                '<span style="color: #1d4ed8; font-weight: bold;">{}</span>',
                obj.get_entry_type_display()
            )
        else:
            return format_html(
                '<span style="color: #dc2626; font-weight: bold;">{}</span>',
                obj.get_entry_type_display()
            )
    colored_entry_type.short_description = '種別'

    def colored_amount(self, obj):
        """AmountをEntryTypeに応じて色分けして表示"""
        if obj.entry_type == 'INCOME':
            return format_html(
                '<span style="color: #1d4ed8; font-weight: bold;">{:,}円</span>',
                obj.amount
            )
        else:
            return format_html(
                '<span style="color: #dc2626; font-weight: bold;">{:,}円</span>',
                obj.amount
            )
    colored_amount.short_description = '金額'


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ['title', 'due_date', 'is_completed', 'created_at']
    list_filter = ['is_completed', 'due_date']
    search_fields = ['title', 'description']

