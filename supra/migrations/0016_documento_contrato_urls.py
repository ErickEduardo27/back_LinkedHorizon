# Generated migration for adding URL fields to DocumentoContrato

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('supra', '0015_propuestarenta_url_campos'),
    ]

    operations = [
        migrations.AddField(
            model_name='documentocontrato',
            name='url_contrato',
            field=models.URLField(blank=True, help_text='URL pública para descargar el contrato/adenda', max_length=500, null=True, verbose_name='URL del Contrato'),
        ),
        migrations.AddField(
            model_name='documentocontrato',
            name='url_cronograma',
            field=models.URLField(blank=True, help_text='URL pública para descargar el cronograma de pagos', max_length=500, null=True, verbose_name='URL del Cronograma'),
        ),
    ]

