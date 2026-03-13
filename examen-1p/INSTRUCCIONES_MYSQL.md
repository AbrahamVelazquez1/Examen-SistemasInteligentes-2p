# Configuracion de Base de Datos MySQL para Sistema de Captura de Imagenes

## Pasos para Configurar MySQL

### 1. Desde MySQL Shell:

Abre MySQL Shell y ejecuta:

```
\connect root@localhost:3306
```

Si te pide password, ingresala. Si no tienes password, dejalo en blanco.

### 2. Crear la Base de Datos Manualmente (Opcional):

Si quieres crear la base de datos antes de ejecutar el programa:

```sql
CREATE DATABASE IF NOT EXISTS imagenes_db;
USE imagenes_db;

CREATE TABLE IF NOT EXISTS imagenes (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(255),
    imagen_texto LONGTEXT,
    fecha_registro TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### 3. Verificar que la tabla se creo:

```sql
SHOW TABLES;
DESCRIBE imagenes;
```

### 4. Consultar imagenes guardadas:

```sql
SELECT id, nombre, fecha_registro FROM imagenes;
```

### 5. Ver una imagen especifica (solo metadata):

```sql
SELECT id, nombre, LENGTH(imagen_texto) as tamano_texto, fecha_registro 
FROM imagenes 
WHERE id = 1;
```

## Notas Importantes:

- La aplicacion crea automaticamente la base de datos si no existe
- Las imagenes se guardan como texto en formato Base64
- El campo imagen_texto es LONGTEXT para soportar imagenes grandes
- Cada imagen tiene un ID unico autoincremental

## Configuracion del Password en el Codigo:

Si tu MySQL tiene password, edita las lineas 90 y 108 en camara_mysql_gui.py:

```python
password=""  # Cambia esto por tu password
```

Por ejemplo:
```python
password="mi_password_123"
```

## Verificar Conexion:

Desde MySQL Shell:
```
\connect root@localhost:3306
\sql
SHOW DATABASES;
```

Deberias ver "imagenes_db" en la lista despues de ejecutar la aplicacion.
