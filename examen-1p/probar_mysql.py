import mysql.connector

print("=== PRUEBA DE CONEXION MYSQL ===\n")

# Configuracion
host = "localhost"
user = "root"
password = "abraham123"

print(f"Intentando conectar a MySQL...")
print(f"Host: {host}")
print(f"Usuario: {user}")
print(f"Password: {'*' * len(password)}\n")

try:
    # Intentar conexion sin base de datos
    print("1. Probando conexion basica...")
    conexion = mysql.connector.connect(
        host=host,
        user=user,
        password=password
    )
    print("   EXITO: Conexion establecida\n")
    
    # Crear cursor
    cursor = conexion.cursor()
    
    # Verificar bases de datos
    print("2. Verificando bases de datos existentes...")
    cursor.execute("SHOW DATABASES")
    bases = cursor.fetchall()
    print(f"   Bases de datos encontradas:")
    for bd in bases:
        print(f"   - {bd[0]}")
    
    # Verificar si existe imagenes_rgb_db
    if ('imagenes_rgb_db',) in bases:
        print("\n   Base de datos 'imagenes_rgb_db' existe")
        
        # Conectar a la base de datos
        cursor.execute("USE imagenes_rgb_db")
        
        # Verificar tablas
        print("\n3. Verificando tablas...")
        cursor.execute("SHOW TABLES")
        tablas = cursor.fetchall()
        if tablas:
            print(f"   Tablas encontradas:")
            for tabla in tablas:
                print(f"   - {tabla[0]}")
        else:
            print("   No hay tablas en la base de datos")
    else:
        print("\n   Base de datos 'imagenes_rgb_db' NO existe")
        print("   Se creara al ejecutar el programa principal")
    
    # Verificar max_allowed_packet
    print("\n4. Verificando configuracion de MySQL...")
    cursor.execute("SHOW VARIABLES LIKE 'max_allowed_packet'")
    resultado = cursor.fetchone()
    if resultado:
        max_packet = int(resultado[1])
        print(f"   max_allowed_packet: {max_packet:,} bytes ({max_packet/1024/1024:.2f} MB)")
        
        if max_packet < 16777216:  # 16MB
            print("   ADVERTENCIA: max_allowed_packet es pequeño")
            print("   Puede causar problemas con imagenes grandes")
    
    cursor.close()
    conexion.close()
    
    print("\n=== RESULTADO: TODO CORRECTO ===")
    print("MySQL esta funcionando correctamente")
    print("El programa deberia poder guardar imagenes\n")
    
except mysql.connector.Error as err:
    print(f"\n=== ERROR DE MYSQL ===")
    print(f"Codigo de error: {err.errno}")
    print(f"Mensaje: {err}\n")
    
    if err.errno == 1045:
        print("ERROR: Password incorrecta")
        print("Solucion: Verifica el password de MySQL")
    elif err.errno == 2003:
        print("ERROR: No se puede conectar al servidor")
        print("Solucion: Asegurate que MySQL Server este corriendo")
    else:
        print("Consulta el error para mas detalles")
    
except Exception as e:
    print(f"\n=== ERROR GENERAL ===")
    print(f"{e}\n")

print("\nPresiona Enter para cerrar...")
input()
