# Sistema de Captura de Imagenes con MySQL
# Guia de Uso Rapido

## Como Ejecutar el Programa:

1. Abre una terminal en esta carpeta (S204)
2. Activa el ambiente virtual:
   ```
   .\Scripts\activate
   ```
3. Ejecuta el programa:
   ```
   python camara_mysql_gui.py
   ```

## Como Usar la Aplicacion:

### Tomar y Guardar Fotos:

1. Haz clic en "Encender Camara"
2. Posicionate frente a la camara
3. Haz clic en "Tomar Foto"
4. Haz clic en "Guardar en DB" para guardarla en MySQL

### Consultar Fotos Guardadas:

1. Haz clic en "Actualizar Lista" para ver todas las fotos
2. Selecciona una foto del menu desplegable
3. Haz clic en "Ver Imagen" para mostrarla

## Requisitos:

- MySQL Server debe estar corriendo en tu computadora
- El usuario debe ser "root" (o edita el codigo)
- El password por defecto esta vacio (ajustalo si es necesario)

## Funcionalidades:

✓ Captura de fotos en tiempo real
✓ Guardado automatico en MySQL como texto plano (Base64)
✓ Consulta de todas las imagenes guardadas
✓ Visualizacion de imagenes recuperadas de la base de datos
✓ IDs automaticos para cada foto
✓ Nombres con fecha y hora

## Estructura de la Base de Datos:

- Base de datos: imagenes_db
- Tabla: imagenes
  * id: Numero unico
  * nombre: Nombre de la foto
  * imagen_texto: Imagen en formato Base64
  * fecha_registro: Fecha y hora de guardado

## Problemas Comunes:

### "No se pudo conectar a MySQL"
- Verifica que MySQL Server este corriendo
- Revisa usuario y password en el codigo (lineas 90 y 108)

### "No se pudo encender la camara"
- Verifica que tu camara este conectada
- Cierra otras aplicaciones que usen la camara

### "Error al guardar"
- Verifica la conexion a MySQL
- Asegurate de tener permisos de escritura
