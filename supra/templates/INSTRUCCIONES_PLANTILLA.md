# Instrucciones para la Plantilla de Addenda

## Variables Disponibles en la Plantilla

Para usar estas variables en tu plantilla Word, envuélvelas con dobles llaves: `{{ variable }}`

### Información General
- `{{ ano }}` - Año actual (ej: 2025)
- `{{ numero_addenda }}` - Número de addenda (ej: 001)
- `{{ fecha_contrato }}` - Fecha del contrato original (ej: 30 de agosto de 2025)
- `{{ fecha_addenda }}` - Fecha de la addenda (ej: 08 de noviembre de 2025)
- `{{ dia_addenda }}` - Día de la addenda (ej: 8)
- `{{ mes_addenda }}` - Mes de la addenda en texto (ej: noviembre)
- `{{ ano_addenda }}` - Año de la addenda (ej: 2025)

### Datos del Arrendatario
- `{{ arrendatario_nombre }}` - Nombre completo del arrendatario
- `{{ arrendatario_ruc }}` - RUC del arrendatario
- `{{ arrendatario_partida }}` - Partida electrónica (ej: 11000484)
- `{{ arrendatario_zona_registral }}` - Zona registral (ej: X - Sede Cusco)
- `{{ arrendatario_representante1_nombre }}` - Nombre del primer representante
- `{{ arrendatario_representante1_dni }}` - DNI del primer representante
- `{{ arrendatario_representante2_nombre }}` - Nombre del segundo representante
- `{{ arrendatario_representante2_dni }}` - DNI del segundo representante

### Datos del Arrendador
- `{{ arrendador_nombre }}` - Nombre completo del arrendador
- `{{ arrendador_ruc }}` - RUC del arrendador
- `{{ arrendador_domicilio }}` - Domicilio completo del arrendador
- `{{ arrendador_representante_nombre }}` - Nombre del representante
- `{{ arrendador_representante_dni }}` - DNI del representante
- `{{ arrendador_representante_cargo }}` - Cargo del representante (ej: Gerente)

### Datos del Local
- `{{ local_direccion }}` - Dirección del local
- `{{ local_distrito }}` - Distrito del local
- `{{ local_provincia }}` - Provincia del local
- `{{ local_departamento }}` - Departamento del local
- `{{ local_partida }}` - Partida registral del local
- `{{ local_oficina_registral }}` - Oficina registral

### Datos de Renta
- `{{ renta_mensual_original }}` - Renta mensual original formateada (ej: US$ 4,720.00)
- `{{ renta_mensual_original_numero }}` - Renta mensual original como número
- `{{ renta_mensual_original_letras }}` - Renta mensual original en letras
- `{{ renta_mensual_propuesta }}` - Renta mensual propuesta formateada (ej: US$ 4,000.00)
- `{{ renta_mensual_propuesta_numero }}` - Renta mensual propuesta como número
- `{{ renta_mensual_propuesta_letras }}` - Renta mensual propuesta en letras
- `{{ tipo_moneda }}` - Tipo de moneda (USD o PEN)

### Fechas de Reducción
- `{{ fecha_inicio_reduccion }}` - Fecha de inicio de la reducción (ej: 01 de enero de 2026)
- `{{ mes_inicio_reduccion }}` - Mes de inicio en texto (ej: enero)
- `{{ ano_inicio_reduccion }}` - Año de inicio (ej: 2026)
- `{{ fecha_fin_reduccion }}` - Fecha de fin de la reducción (ej: 30 de junio de 2026)
- `{{ mes_fin_reduccion }}` - Mes de fin en texto (ej: junio)
- `{{ ano_fin_reduccion }}` - Año de fin (ej: 2026)

## Ejemplo de Uso en la Plantilla

En tu documento Word, reemplaza el texto estático con las variables:

**Antes:**
```
AÑO DEL BUEN SERVICIO AL CIUDADANO
ADDENDA N° 001 AL CONTRATO...
```

**Después:**
```
AÑO DEL BUEN SERVICIO AL CIUDADANO
ADDENDA N° {{ numero_addenda }} AL CONTRATO...
```

**Antes:**
```
Renta mensual será de US$ 4,000.00
```

**Después:**
```
Renta mensual será de {{ renta_mensual_propuesta }}
```

## Notas Importantes

1. Las variables deben estar exactamente como se muestran, respetando mayúsculas y minúsculas
2. Puedes usar las variables en cualquier parte del documento
3. Si una variable no tiene valor, se mostrará vacía
4. Los montos ya vienen formateados con el símbolo de moneda y separadores de miles

