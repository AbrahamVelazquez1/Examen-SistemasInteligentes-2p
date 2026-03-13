# Proyecto Examen Primera Parcial
# Sistema de Captura y Almacenamiento RGB en MySQL

## Contenido de la Carpeta

### Archivos Principales:
- **camara_mysql_rgb.py** - Programa principal
- **probar_mysql.py** - Script para probar conexion MySQL

### Documentacion:
- **DOCUMENTACION_RGB.md** - Documentacion tecnica completa
- **CAMBIOS_TEXTO_RGB.md** - Explicacion de cambios realizados
- **COMO_USAR.md** - Guia de uso rapido
- **INSTRUCCIONES_MYSQL.md** - Instrucciones para configurar MySQL

### Carpetas:
- **imagenes_capturadas/** - Donde se guardan las fotos en PNG

---

## Como Ejecutar

```powershell
cd "C:\Users\anton\Desktop\8vo cuatrimestre\sistemas_inteligentes\S204\examen-1p"
python camara_mysql_rgb.py
```

---

## Funcionalidades

1. **Captura de fotos** con webcam
2. **Guardado en MySQL** como texto RGB
3. **Consulta y visualizacion** de imagenes guardadas
4. **Reconstruccion** desde valores RGB
5. **Interfaces separadas** (captura y consulta)

---

## Requisitos

- Python 3.x
- MySQL Server
- Librerias: opencv-python, mysql-connector-python, pillow, numpy

---

## Estructura del Proyecto

```
examen-1p/
├── camara_mysql_rgb.py          (Programa principal)
├── probar_mysql.py              (Prueba de MySQL)
├── DOCUMENTACION_RGB.md         (Documentacion)
├── CAMBIOS_TEXTO_RGB.md         (Cambios)
├── COMO_USAR.md                 (Guia de uso)
├── INSTRUCCIONES_MYSQL.md       (Setup MySQL)
└── imagenes_capturadas/         (Fotos guardadas)
```

---

## Base de Datos

**Nombre:** imagenes_rgb_db
**Tabla:** imagenes_rgb

Guarda:
- ID de imagen
- Nombre
- Ruta del archivo
- Dimensiones (ancho x alto)
- Texto RGB completo
- Fecha de registro

---

## Autor

Antonio
Sistema de Captura RGB - POO
Febrero 2026
