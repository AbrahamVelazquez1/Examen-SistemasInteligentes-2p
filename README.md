# Sistema de Login con Reconocimiento Facial

Proyecto para Sistemas Inteligentes.
Interfaz en Java (Swing) y logica facial/BD en Python + Supabase.

---

## Estructura del proyecto

```
examen-2/
  config.py          <- Credenciales de Supabase (editar antes de usar)
  bd.py              <- Funciones de acceso a la base de datos
  reconocimiento.py  <- Utilidades de reconocimiento facial
  api_cli.py         <- Puente CLI para que Java use Python
  pc1_registro.py    <- Version Tkinter (referencia)
  pc2_login.py       <- Version Tkinter (referencia)
  java-login/        <- Interfaz principal en Java
  README.md          <- Este archivo
```

---

## Requisitos

Python 3.11 o superior.  
Instalar dependencias con:

```
pip install face-recognition supabase bcrypt Pillow opencv-python
```

Java 17+ y Maven.

---

## Configuracion de Supabase

### 1. Crear proyecto en Supabase

1. Entra a https://supabase.com y crea una cuenta.
2. Crea un nuevo proyecto.
3. Ve a **Settings > API** y copia:
   - **Project URL** (algo como `https://xxxx.supabase.co`)
   - **service_role secret** (la clave secreta, NO la anon/public)

### 2. Crear la tabla de usuarios

En Supabase ve a **SQL Editor** y ejecuta:

```sql
CREATE TABLE usuarios (
    id           UUID        DEFAULT gen_random_uuid() PRIMARY KEY,
    nombre       TEXT        NOT NULL,
    apellido     TEXT        NOT NULL,
    usuario      TEXT        NOT NULL UNIQUE,
    contrasena   TEXT        NOT NULL,
    face_encoding TEXT       NOT NULL,
    creado_en    TIMESTAMPTZ DEFAULT now()
);

-- Opcional: deshabilitar RLS para este proyecto de prueba
ALTER TABLE usuarios DISABLE ROW LEVEL SECURITY;
```

### 3. Editar config.py

Abre `config.py` y agrega tu URL y service_role key.

```python
SUPABASE_URL = "https://tu-proyecto.supabase.co"
SUPABASE_KEY = "tu-service-role-key"
```

---

## Como usar

### Ejecutar interfaz Java

Desde `examen-2/java-login`:

```
mvn compile exec:java
```

Se abre un launcher con dos modulos:

1. PC1 Registro
2. PC2 Login

Si Java no encuentra Python, define estas variables antes de ejecutar:

```
set PYTHON_EXE=c:\ruta\a\python.exe
set API_CLI_PATH=c:\ruta\a\examen-2\api_cli.py
```

### PC1 Registro

1. Llena Nombre, Apellido, Usuario y Contrasena.
2. Presiona `Capturar y Registrar`.
3. Se toma snapshot de camara y se guarda en Supabase (encoding facial).

### PC2 Login con sesion objetivo

1. Selecciona un usuario en el combo.
2. Presiona `Guardar sesion objetivo`.
3. Presiona `Validar acceso con rostro`.

Regla de acceso:

- Si la cara detectada coincide con el usuario de sesion: `ACCESO CORRECTO`.
- Si detecta a otro usuario guardado (ejemplo sesion = paco y cara = jose):
  `ACCESO DENEGADO` y se muestra nombre/usuario detectado.
- Si no detecta rostro conocido: `ACCESO DENEGADO` con `Desconocido`.

### Login manual (alternativa)

En PC2, captura usuario + contrasena y presiona `Entrar con credenciales`.

---

## Modo Python referencia (opcional)

Si quieres usar la version anterior de prueba:

```
python pc1_registro.py
```

1. Llena los campos: Nombre, Apellido, Usuario y Contrasena.
2. Coloca tu cara frente a la camara.
3. Presiona **CAPTURAR ROSTRO** (asegurate de que el mensaje diga "correctamente").
4. Presiona **REGISTRAR USUARIO**.

El usuario quedara guardado en Supabase con su encoding facial.

---

### PC2 - Control de acceso

```
python pc2_login.py
```

**Login por reconocimiento facial:**
1. Presiona **ACTIVAR RECONOCIMIENTO**.
2. Coloca tu cara frente a la camara.
3. El sistema identifica automaticamente al usuario registrado.
   - Fondo verde + mensaje: **ACCESO CORRECTO - Bienvenido: [nombre]**
   - Fondo rojo + mensaje:  **ACCESO DENEGADO - No autorizado: [nombre]**
4. Presiona **Actualizar usuarios** si se registraron nuevos usuarios mientras PC2 esta abierta.

**Login manual (alternativa):**
1. Escribe usuario y contrasena en la seccion "LOGIN MANUAL".
2. Presiona **ENTRAR CON CREDENCIALES** o presiona Enter.
3. Se muestra el mismo indicador de acceso correcto/denegado.

---

## Notas de seguridad

- Las contrasenas se almacenan con hash bcrypt (nunca en texto plano).
- El encoding facial es un vector matematico, no una imagen.
- Se recomienda usar la clave `service_role` solo en entorno local o laboratorio.
  Para produccion, usar API propia y politicas RLS.
- La tolerancia de reconocimiento facial esta en 0.50 (en `reconocimiento.py`).
  Valores mas bajos son mas estrictos. Se puede ajustar entre 0.40 y 0.60.

---

## Diagrama de flujo

```
PC1 (Registro)                     PC2 (Login)
    |                                   |
  Formulario                      Camara en vivo
    |                                   |
  Capturar foto              [ACTIVAR RECONOCIMIENTO]
    |                                   |
  face_recognition               Detectar rostro
  genera encoding                      |
    |                         Comparar con BD
  Guardar en Supabase                  |
  (nombre + contrasena             Mostrar resultado
   hasheada + encoding)             CORRECTO / DENEGADO
```
