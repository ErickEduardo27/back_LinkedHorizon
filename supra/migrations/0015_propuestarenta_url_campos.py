# Generated migration for adding URL fields to PropuestaRenta

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('supra', '0014_auto_20251110_1155'),
    ]

    operations = [
        migrations.AddField(
            model_name='propuestarenta',
            name='url_documento_word',
            field=models.URLField(blank=True, help_text='URL del documento Word (Adenda) generado', max_length=500, null=True, verbose_name='URL Documento Word'),
        ),
        migrations.AddField(
            model_name='propuestarenta',
            name='url_documento_pdf',
            field=models.URLField(blank=True, help_text='URL del documento PDF de la propuesta', max_length=500, null=True, verbose_name='URL Documento PDF'),
        ),
        migrations.AddField(
            model_name='propuestarenta',
            name='url_cronograma_pagos',
            field=models.URLField(blank=True, help_text='URL del cronograma de pagos (Excel/PDF)', max_length=500, null=True, verbose_name='URL Cronograma de Pagos'),
        ),
    ]

