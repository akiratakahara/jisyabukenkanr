# Generated migration for initial Category data

from django.db import migrations


def create_initial_categories(apps, schema_editor):
    Category = apps.get_model('management', 'Category')
    
    categories = [
        {'name': '賃料', 'entry_type_default': 'INCOME', 'tax_category_default': 'RES_NON_TAX'},
        {'name': '共益費', 'entry_type_default': 'INCOME', 'tax_category_default': 'RES_NON_TAX'},
        {'name': '礼金', 'entry_type_default': 'INCOME', 'tax_category_default': 'RES_NON_TAX'},
        {'name': '修繕費', 'entry_type_default': 'EXPENSE', 'tax_category_default': 'TAXABLE'},
        {'name': '公租公課', 'entry_type_default': 'EXPENSE', 'tax_category_default': 'OUT_OF_SCOPE'},
        {'name': '管理委託料', 'entry_type_default': 'EXPENSE', 'tax_category_default': 'TAXABLE'},
    ]
    
    for cat_data in categories:
        Category.objects.get_or_create(
            name=cat_data['name'],
            defaults=cat_data
        )


def reverse_initial_categories(apps, schema_editor):
    Category = apps.get_model('management', 'Category')
    Category.objects.filter(
        name__in=['賃料', '共益費', '礼金', '修繕費', '公租公課', '管理委託料']
    ).delete()


class Migration(migrations.Migration):

    dependencies = [
        ('management', '0001_initial'),  # スキーマ作成マイグレーションに依存
    ]

    operations = [
        migrations.RunPython(create_initial_categories, reverse_initial_categories),
    ]


