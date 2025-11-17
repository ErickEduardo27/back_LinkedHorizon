# 📝 Guía para Actualizar la Plantilla Word

## Pasos para Actualizar tu Plantilla

### 1. Abre la plantilla Word
Abre el archivo: `back_supra/supra/templates/Addenda_Chimbote_Formato_Credicoop.docx`

### 2. Reemplaza los valores estáticos con variables

Busca y reemplaza cada sección según la siguiente tabla:

#### Encabezado
| Texto Original | Reemplazar con |
|----------------|----------------|
| `ADDENDA N° 001` | `ADDENDA N° {{ numero_addenda }}` |

#### Párrafo de Introducción
| Texto Original | Reemplazar con |
|----------------|----------------|
| `CAJA MUNICIPAL DE AHORRO Y CRÉDITO CUSCO S.A.` | `{{ arrendatario_nombre }}` |
| `RUC N° 20114839176` | `RUC N° {{ arrendatario_ruc }}` |
| `Partida Electrónica N° 11000484` | `Partida Electrónica N° {{ arrendatario_partida }}` |
| `Zona Registral N° X - Sede Cusco` | `Zona Registral N° {{ arrendatario_zona_registral }}` |
| `JOHNNY ENRIQUE GASTAÑADUI VILLALVA` | `{{ arrendatario_representante1_nombre }}` |
| `DNI N° 18887464` | `DNI N° {{ arrendatario_representante1_dni }}` |
| `GUSTAVO ALONSO ESTEVES FLORES` | `{{ arrendatario_representante2_nombre }}` |
| `DNI N° 46354624` | `DNI N° {{ arrendatario_representante2_dni }}` |
| `INVERSIONES ANA FLAVIA E.I.R.L.` | `{{ arrendador_nombre }}` |
| `RUC N° 20531657617` | `RUC N° {{ arrendador_ruc }}` |
| `Calle Berlín N° 363...` | `{{ arrendador_domicilio }}` |
| `EVELYN LIDIA NORIEGA APONTE` | `{{ arrendador_representante_nombre }}` |
| `DNI N° 32981956` | `DNI N° {{ arrendador_representante_dni }}` |
| `Gerente` | `{{ arrendador_representante_cargo }}` |

#### Cláusula Primera (Antecedentes)
| Texto Original | Reemplazar con |
|----------------|----------------|
| `30 de agosto de 2025` | `{{ fecha_contrato }}` |
| `Jr. Francisco Bolognesi N° 562-566-570` | `{{ local_direccion }}` |
| `distrito de Chimbote` | `distrito de {{ local_distrito }}` |
| `provincia de Santa` | `provincia de {{ local_provincia }}` |
| `departamento de Áncash` | `departamento de {{ local_departamento }}` |
| `Partida N° 07002277` | `Partida N° {{ local_partida }}` |
| `Oficina Registral de Chimbote` | `{{ local_oficina_registral }}` |

#### Cláusula Segunda (Objeto)
| Texto Original | Reemplazar con |
|----------------|----------------|
| `enero a junio de 2026` | `{{ mes_inicio_reduccion }} a {{ mes_fin_reduccion }} de {{ ano_inicio_reduccion }}` |
| `US$ 4,000.00` | `{{ renta_mensual_propuesta }}` |
| `Cuatro mil` | `{{ renta_mensual_propuesta_letras }}` |
| `julio de 2026` | `{{ mes_fin_reduccion }} de {{ ano_fin_reduccion }}` |
| `US$ 4,720.00` | `{{ renta_mensual_original }}` |
| `Cuatro mil setecientos veinte` | `{{ renta_mensual_original_letras }}` |
| `1 de julio de 2026` | `1 de {{ mes_fin_reduccion }} de {{ ano_fin_reduccion }}` |

#### Cláusula Cuarta (Formalización)
| Texto Original | Reemplazar con |
|----------------|----------------|
| `30 de agosto de 2025` | `{{ fecha_contrato }}` |
| `Chimbote` | `{{ local_distrito }}` |
| `ocho (08)` | `{{ dia_addenda }} ({{ dia_addenda_letras }})` |
| `noviembre de 2025` | `{{ mes_addenda }} de {{ ano_addenda }}` |

### 3. Ejemplo Completo de Reemplazo

**ANTES:**
```
Durante los meses de enero a junio de 2026, la renta mensual será de US$ 4,000.00 (Cuatro mil y 00/100 dólares americanos).
```

**DESPUÉS:**
```
Durante los meses de {{ mes_inicio_reduccion }} a {{ mes_fin_reduccion }} de {{ ano_inicio_reduccion }}, la renta mensual será de {{ renta_mensual_propuesta }} ({{ renta_mensual_propuesta_letras }} y 00/100 dólares americanos).
```

### 4. Notas Importantes

⚠️ **IMPORTANTE:**
- Las variables deben estar exactamente como se muestra: `{{ variable }}`
- No agregues espacios extra dentro de las llaves
- Las variables son case-sensitive (respetan mayúsculas/minúsculas)
- Puedes usar las mismas variables múltiples veces en el documento
- Los montos ya vienen formateados con el símbolo de moneda

### 5. Verificación

Después de actualizar, verifica que:
- ✅ Todas las variables estén entre dobles llaves `{{ }}`
- ✅ No haya espacios dentro de las llaves
- ✅ Los nombres de las variables coincidan exactamente con la lista
- ✅ Guardes el archivo como `.docx`

### 6. Prueba

Una vez actualizada la plantilla, prueba el endpoint:
```
POST /api/propuestas-renta/{id}/aceptar/
```

El documento generado debería tener todos los datos correctamente llenados.

