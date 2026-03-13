import psycopg2
import os

DB_URI = "postgresql://almacen_db_y9ds_user:26eEdeIM7SD4zH3XB6KrdsG528fHjo0m@dpg-d6q95ph4tr6s73fkl200-a.oregon-postgres.render.com/almacen_db_y9ds"

def conectar():
    """Establece y retorna la conexión a la base de datos PostgreSQL."""
    return psycopg2.connect(DB_URI)

def inicializar_bd():
    """Crea la tabla si no existe y agrega productos iniciales por defecto."""
    conn = None
    try:
        conn = conectar()
        cursor = conn.cursor()
        
        # Crear tabla productos (SERIAL para auto-incremento en PostgreSQL)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS productos (
                id_producto SERIAL PRIMARY KEY,
                nombre VARCHAR(255) NOT NULL,
                categoria VARCHAR(100) NOT NULL,
                precio NUMERIC(10,2) NOT NULL,
                stock INTEGER NOT NULL,
                stock_minimo INTEGER NOT NULL
            )
        ''')
        
        # Verificar si la tabla está vacía para insertar datos iniciales
        cursor.execute("SELECT COUNT(*) FROM productos")
        count_res = cursor.fetchone()
        
        if count_res and count_res[0] == 0:
            print("Inicializando base de datos con productos por defecto...\n")
            
            # Mínimo 10 productos para cada categoría (2 categorías -> 20 productos)
            productos_iniciales = [
                # Categoría: Abarrotes (10 productos)
                ("Arroz Extra 1kg", "Abarrotes", 3.50, 100, 20),
                ("Azúcar Rubia 1kg", "Abarrotes", 2.80, 80, 15),
                ("Aceite Vegetal 1L", "Abarrotes", 7.50, 50, 10),
                ("Fideos Spaghetti 500g", "Abarrotes", 2.20, 120, 25),
                ("Atún en Aceite", "Abarrotes", 4.50, 60, 15),
                ("Leche Evaporada", "Abarrotes", 3.20, 90, 20),
                ("Sal de Mesa 1kg", "Abarrotes", 1.50, 50, 10),
                ("Avena en Hojuelas 500g", "Abarrotes", 3.00, 40, 10),
                ("Lentejas 500g", "Abarrotes", 4.00, 45, 10),
                ("Café Instantáneo 50g", "Abarrotes", 12.00, 30, 5),
                
                # Categoría: Limpieza (10 productos)
                ("Detergente Polvo 1kg", "Limpieza", 8.50, 40, 10),
                ("Lejía Clásica 1L", "Limpieza", 2.50, 60, 15),
                ("Jabón de lavar Ropa", "Limpieza", 1.80, 80, 20),
                ("Suavizante de ropa 900ml", "Limpieza", 6.00, 35, 10),
                ("Lava Vajillas Crema", "Limpieza", 3.50, 50, 10),
                ("Esponja para Platos", "Limpieza", 1.00, 100, 20),
                ("Limpiador Pisos 500ml", "Limpieza", 4.50, 40, 10),
                ("Bolsas de Basura (Paquete)", "Limpieza", 5.00, 60, 15),
                ("Ambientador Spray", "Limpieza", 7.00, 30, 5),
                ("Escoba Cepillo", "Limpieza", 10.00, 20, 5)
            ]
            
            cursor.executemany('''
                INSERT INTO productos (nombre, categoria, precio, stock, stock_minimo)
                VALUES (%s, %s, %s, %s, %s)
            ''', productos_iniciales)
            conn.commit()
            print("Datos iniciales insertados correctamente.")
        else:
            conn.commit()
            
    except psycopg2.Error as e:
        print(f"Error al inicializar la base de datos: {e}")
    finally:
        if conn:
            conn.close()

def registrar_producto():
    print("\n--- REGISTRAR NUEVO PRODUCTO ---")
    nombre = input("Nombre del producto: ")
    categoria = input("Categoría: ")
    try:
        precio = float(input("Precio: "))
        stock = int(input("Stock inicial: "))
        stock_minimo = int(input("Stock mínimo: "))
        
        conn = conectar()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO productos (nombre, categoria, precio, stock, stock_minimo)
            VALUES (%s, %s, %s, %s, %s)
        ''', (nombre, categoria, precio, stock, stock_minimo))
        conn.commit()
        print(f"Producto '{nombre}' registrado exitosamente.")
        conn.close()
    except ValueError:
        print("Error: Ingrese valores numéricos válidos para precio y stock.")
    except Exception as e:
        print(f"Error al registrar el producto: {e}")

def mostrar_productos():
    print("\n--- LISTA DE PRODUCTOS ---")
    try:
        conn = conectar()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM productos ORDER BY id_producto")
        filas = cursor.fetchall()
        
        if len(filas) == 0:
            print("No hay productos registrados en el inventario.")
        else:
            print(f"{'ID':<5} | {'Nombre':<30} | {'Categoría':<15} | {'Precio':<8} | {'Stock':<6} | {'Mínimo'}")
            print("-" * 82)
            for f in filas:
                # Al retornar un NUMERIC desde PostgreSQL, psycopg2 lo convierte a Decimal. Lo mostramos como float
                print(f"{f[0]:<5} | {f[1]:<30} | {f[2]:<15} | ${float(f[3]):<7.2f} | {f[4]:<6} | {f[5]}")
                
        conn.close()
    except Exception as e:
        print(f"Error al mostrar productos: {e}")

def buscar_producto():
    print("\n--- BUSCAR PRODUCTO ---")
    termino = input("Ingrese el nombre o ID del producto a buscar: ")
    try:
        conn = conectar()
        cursor = conn.cursor()
        
        if termino.isdigit():
            # Buscar por ID
            cursor.execute("SELECT * FROM productos WHERE id_producto = %s", (int(termino),))
        else:
            # Buscar por similitud de nombre usando ILIKE (Case-Insensitive en PostgreSQL)
            cursor.execute("SELECT * FROM productos WHERE nombre ILIKE %s", (f'%{termino}%',))
            
        filas = cursor.fetchall()
        
        if len(filas) == 0:
            print(f"No se encontraron resultados para '{termino}'.")
        else:
            print(f"{'ID':<5} | {'Nombre':<30} | {'Categoría':<15} | {'Precio':<8} | {'Stock':<6} | {'Mínimo'}")
            print("-" * 82)
            for f in filas:
                print(f"{f[0]:<5} | {f[1]:<30} | {f[2]:<15} | ${float(f[3]):<7.2f} | {f[4]:<6} | {f[5]}")
                
        conn.close()
    except Exception as e:
        print(f"Error en la búsqueda: {e}")

def ingresar_stock():
    print("\n--- REGISTRAR INGRESO DE STOCK ---")
    try:
        id_prod = int(input("ID del producto: "))
        cantidad = int(input("Cantidad a ingresar: "))
        
        if cantidad <= 0:
            print("Error: La cantidad debe ser mayor a cero.")
            return

        conn = conectar()
        cursor = conn.cursor()
        
        # Consultar stock actual
        cursor.execute("SELECT stock, nombre FROM productos WHERE id_producto = %s", (id_prod,))
        resultado = cursor.fetchone()
        
        if resultado:
            nuevo_stock = resultado[0] + cantidad
            cursor.execute("UPDATE productos SET stock = %s WHERE id_producto = %s", (nuevo_stock, id_prod))
            conn.commit()
            print(f"Ingreso exitoso. El producto '{resultado[1]}' tiene ahora {nuevo_stock} en stock.")
        else:
            print("Error: ID de producto no encontrado en el sistema.")
            
        conn.close()
    except ValueError:
        print("Error: Debe ingresar un valor numérico entero.")
    except Exception as e:
        print(f"Error al ingresar stock: {e}")

def retirar_stock():
    print("\n--- REGISTRAR SALIDA DE STOCK ---")
    try:
        id_prod = int(input("ID del producto: "))
        cantidad = int(input("Cantidad a retirar: "))
        
        if cantidad <= 0:
            print("Error: La cantidad debe ser mayor a cero.")
            return
            
        conn = conectar()
        cursor = conn.cursor()
        
        cursor.execute("SELECT stock, nombre FROM productos WHERE id_producto = %s", (id_prod,))
        resultado = cursor.fetchone()
        
        if resultado:
            stock_actual = resultado[0]
            if cantidad > stock_actual:
                print(f"Error: Movimiento Inválido. No hay suficiente stock. Stock actual: {stock_actual}")
            else:
                nuevo_stock = stock_actual - cantidad
                cursor.execute("UPDATE productos SET stock = %s WHERE id_producto = %s", (nuevo_stock, id_prod))
                conn.commit()
                print(f"Salida exitosa. El producto '{resultado[1]}' quedó con {nuevo_stock} en stock.")
        else:
            print("Error: ID de producto no encontrado en el sistema.")
            
        conn.close()
    except ValueError:
        print("Error: Debe ingresar un valor numérico entero.")
    except Exception as e:
        print(f"Error al retirar stock: {e}")

def productos_bajo_stock():
    print("\n--- PRODUCTOS CON BAJO STOCK ---")
    try:
        conn = conectar()
        cursor = conn.cursor()
        
        # Productos cuyo stock es menor o igual al stock mínimo configurado
        cursor.execute("SELECT * FROM productos WHERE stock <= stock_minimo ORDER BY id_producto")
        filas = cursor.fetchall()
        
        if len(filas) == 0:
            print("Genial! Todos los productos tienen buen stock por ahora.")
        else:
            print("ALERTA: Los siguientes productos requieren reposición pronto:")
            print(f"{'ID':<5} | {'Nombre':<30} | {'Stock':<6} | {'Mínimo':<6}")
            print("-" * 55)
            for f in filas:
                print(f"{f[0]:<5} | {f[1]:<30} | {f[4]:<6} | {f[5]:<6}")
                
        conn.close()
    except Exception as e:
        print(f"Error al consultar el stock: {e}")

def menu():
    print("Conectando a PostgreSQL y verificando la base de datos...")
    inicializar_bd()
    
    while True:
        print("\n" + "="*50)
        print("    SISTEMA DE CONTROL DE INVENTARIO - CAJA (POSTGRESQL)")
        print("="*50)
        print("1. Registrar producto")
        print("2. Mostrar productos")
        print("3. Buscar producto")
        print("4. Registrar ingreso de stock")
        print("5. Registrar salida de stock")
        print("6. Mostrar productos con bajo stock")
        print("7. Salir")
        print("="*50)
        
        opcion = input("Seleccione una opción (1-7): ")
        
        if opcion == '1':
            registrar_producto()
        elif opcion == '2':
            mostrar_productos()
        elif opcion == '3':
            buscar_producto()
        elif opcion == '4':
            ingresar_stock()
        elif opcion == '5':
            retirar_stock()
        elif opcion == '6':
            productos_bajo_stock()
        elif opcion == '7':
            print("Saliendo del sistema de Control de Inventario. ¡Hasta luego!")
            break
        else:
            print("Opción inválida. Por favor, ingrese un número del 1 al 7.")

if __name__ == "__main__":
    menu()
