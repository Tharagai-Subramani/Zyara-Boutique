
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('catalog', '0002_category_department_category_parent'),
    ]

    operations = [
        migrations.SeparateDatabaseAndState(

            state_operations=[
                migrations.AddField(
                    model_name='product',
                    name='available_sizes',
                    field=models.CharField(
                        blank=True,
                        help_text='Example: S, M, L, XL',
                        max_length=200
                    ),
                ),
                migrations.AddField(
                    model_name='product',
                    name='is_bestseller',
                    field=models.BooleanField(default=False),
                ),
                migrations.AddField(
                    model_name='product',
                    name='is_featured',
                    field=models.BooleanField(default=False),
                ),
                migrations.AddField(
                    model_name='product',
                    name='rating',
                    field=models.DecimalField(
                        decimal_places=1,
                        default=0.0,
                        max_digits=2
                    ),
                ),
                migrations.AddField(
                    model_name='product',
                    name='sku',
                    field=models.CharField(
                        blank=True,
                        max_length=50,
                        null=True,
                        unique=True
                    ),
                ),
                migrations.AddField(
                    model_name='product',
                    name='specifications',
                    field=models.TextField(blank=True),
                ),
                migrations.AddField(
                    model_name='product',
                    name='updated_at',
                    field=models.DateTimeField(auto_now=True),
                ),
            ],

            database_operations=[
                migrations.AddField(
                    model_name='product',
                    name='sku',
                    field=models.CharField(
                        blank=True,
                        max_length=50,
                        null=True,
                        unique=True
                    ),
                ),
                migrations.AddField(
                    model_name='product',
                    name='specifications',
                    field=models.TextField(blank=True),
                ),
                migrations.AddField(
                    model_name='product',
                    name='updated_at',
                    field=models.DateTimeField(auto_now=True),
                ),
            ],
        ),
    ]
