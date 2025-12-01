#Trabajo final informática 1 G2
#INTEGRANTES
#Meilin Almanza Moreno
#Natalia Vergara Álvarez
#Nicolás Villegas Restrepo

import mysql.connector as sql
import pymongo
import csv
import os
import datetime
import json
import random 


try:
    import msvcrt
except ImportError:
    pass



DB_HOST = 'localhost'
DB_NAME = 'FP_Info12025_2'
DB_USER = 'informatica1'
DB_PASS = 'info2025_2'

MONGO_URI = "mongodb://localhost:27017/"
MONGO_DB_NAME = "FP_Info12025_2"

CSV_FILE = 'passwords.csv'

USER_ID_ACTIVO = None
ROL_ACTIVO = None 
NOMBRE_USUARIO_ACTIVO = None
EJECUTANDO = True


conexion_sql = None
cursor_sql = None
cliente_mongo = None
db_mongo = None

print(" REGILITE: INICIANDO SISTEMA")


if not os.path.exists(CSV_FILE):
    try:
        with open(CSV_FILE, mode='w', newline='', encoding='utf-8') as file:
            writer = csv.writer(file)
            writer.writerow(['user_id', 'password', 'rol']) 
            writer.writerow(['admin', 'admin123', 'Administrador']) 

            writer.writerow(['usr_123', 'user123', 'Usuario'])
        print(f" Archivo {CSV_FILE} creado con usuarios por defecto.")
    except Exception as e:
        print(f"No se pudo crear CSV: {e}")

try:

    print(f"Conectando a MySQL ({DB_NAME})...")

    try:
        con_temp = sql.connect(host=DB_HOST, user=DB_USER, password=DB_PASS)
        cur_temp = con_temp.cursor()
        cur_temp.execute(f"CREATE DATABASE IF NOT EXISTS {DB_NAME}")
        con_temp.close()
    except Exception as e:
        print(f" No se pudo verificar la creación de la BD (puede que ya exista): {e}")


    conexion_sql = sql.connect(
        host=DB_HOST,
        user=DB_USER,
        password=DB_PASS,
        database=DB_NAME
    )
    cursor_sql = conexion_sql.cursor()


    cursor_sql.execute("""
    CREATE TABLE IF NOT EXISTS administradores (
        id VARCHAR(50) PRIMARY KEY,
        nombre VARCHAR(100)
    )
    """)
   
    cursor_sql.execute("""
    CREATE TABLE IF NOT EXISTS usuarios (
        id VARCHAR(50) PRIMARY KEY,
        nombre VARCHAR(100),
        edad INT,
        correo VARCHAR(100)
    )
    """)

    cursor_sql.execute("""
    CREATE TABLE IF NOT EXISTS registros_diarios (
        id_registro INT AUTO_INCREMENT PRIMARY KEY,
        id_usuario VARCHAR(50),
        fecha DATE,
        estado_animo INT, -- Escala 1-10
        horas_sueno FLOAT,
        actividad_fisica VARCHAR(255), -- Tipo y duración
        alimentacion_desc TEXT,
        sintomas VARCHAR(255),
        presion_arterial VARCHAR(20), -- Ej: 120/80
        glucosa FLOAT,
        peso FLOAT,
        bpm INT,
        FOREIGN KEY (id_usuario) REFERENCES usuarios(id) ON DELETE CASCADE
    )
    """)
    print(" MySQL conectado y tablas verificadas.")


    cursor_sql.execute("SELECT * FROM administradores WHERE id='admin'")
    if not cursor_sql.fetchone():
        cursor_sql.execute("INSERT INTO administradores VALUES ('admin', 'Super Admin')")
        conexion_sql.commit()

    cursor_sql.execute("SELECT * FROM usuarios WHERE id='usr_123'")
    if not cursor_sql.fetchone():
        cursor_sql.execute("INSERT INTO usuarios VALUES ('usr_123', 'Usuario Prueba', 25, 'test@udea.edu.co')")
        

        fechas_demo = ['2025-11-14', '2025-11-15', '2025-11-16']
        for f in fechas_demo:
            cursor_sql.execute("""
                INSERT INTO registros_diarios (id_usuario, fecha, estado_animo, horas_sueno, presion_arterial, peso)
                VALUES ('usr_123', %s, 4, 5.5, '140/90', 70.5)
            """, (f,))
        conexion_sql.commit()
        print(" Datos de prueba SQL precargados")


    print("Conectando a MongoDB...")
    cliente_mongo = pymongo.MongoClient(MONGO_URI)
    db_mongo = cliente_mongo[MONGO_DB_NAME]
    col_notas = db_mongo["notas_personales"]
    col_archivos = db_mongo["archivos_adjuntos"]
    print(" MongoDB conectado.")


    if col_notas.count_documents({'id_usuario': 'usr_123'}) == 0:
        nota_demo = {
            "id_usuario": "usr_123",
            "fecha": "2025-11-16",
            "texto": "Hoy me sentí con poca energía. Dormí mal.",
            "etiquetas": ["dolor", "sueño", "ánimo bajo"],
            "estado_animo": 4,
            "ubicacion": "Rionegro, Santander",
            "clima": {"temperatura": 18, "condicion": "lluvioso"},
            "actividad_destacada": "Caminata ligera"
        }
        col_notas.insert_one(nota_demo)
        print(" Datos de prueba Mongo precargados")

except sql.Error as err:
    print(f"error {err}")
    EJECUTANDO = False
except Exception as e:
    print(f"error {e}")
    EJECUTANDO = False


if os.name == 'nt':
    try:
        while msvcrt.kbhit(): msvcrt.getch()
    except: pass



while EJECUTANDO:
    
    if USER_ID_ACTIVO is None:

        print("\n" + "-"*40)
        print("       BIENVENIDO A REGILITE")
        print("-"*40)
        print("1. Iniciar Sesión")
        print("2. Salir")
        

        op_login = input("Seleccione una opción (1 o 2): ")

        if op_login == '2':
            EJECUTANDO = False
            continue
        
        elif op_login == '1':

            if os.name == 'nt':
                try:
                    while msvcrt.kbhit(): msvcrt.getch()
                except: pass


            in_user = input("Usuario: ").strip()
            in_pass = input("Contraseña: ").strip()
            

            autenticado_csv = False
            rol_detectado = None
            
            try:
                with open(CSV_FILE, mode='r', encoding='utf-8') as f:
                    reader = csv.reader(f)
                    next(reader, None)
                    for row in reader:
                        if row and row[0] == in_user and row[1] == in_pass:
                            autenticado_csv = True
                            rol_detectado = row[2].strip() 
                            break
            except FileNotFoundError:
                print(" Archivo de contraseñas no encontrado.")

            if autenticado_csv:

                nombre_encontrado = None
                
                if rol_detectado == 'Administrador':
                    cursor_sql.execute("SELECT nombre FROM administradores WHERE id = %s", (in_user,))
                    res = cursor_sql.fetchone()
                    if res: nombre_encontrado = res[0]
                
                elif rol_detectado == 'Usuario':
                    cursor_sql.execute("SELECT nombre FROM usuarios WHERE id = %s", (in_user,))
                    res = cursor_sql.fetchone()
                    if res: nombre_encontrado = res[0]

                if nombre_encontrado:
                    USER_ID_ACTIVO = in_user
                    ROL_ACTIVO = rol_detectado
                    NOMBRE_USUARIO_ACTIVO = nombre_encontrado
                    print(f"\n Bienvenido {ROL_ACTIVO}: {NOMBRE_USUARIO_ACTIVO}")
                else:
                    print(f"\n El usuario '{in_user}' con rol '{rol_detectado}' está en el CSV pero NO en la tabla SQL correspondiente.")
                    print("Sugerencia: Inicia como 'admin' y crea el usuario en la opción de Gestión.")
            else:
                print("\n Usuario o contraseña incorrectos.")
        
        else:
            print("\n Opción no válida. Por favor ingrese 1 o 2.")

    else:

        if ROL_ACTIVO == 'Administrador':

            print(f"\n MENÚ ADMINISTRADOR ({NOMBRE_USUARIO_ACTIVO})")
            print("1. Gestión de Administradores")
            print("2. Gestión de Usuarios") 
            print("3. Cerrar Sesión")

            op_admin = input(" Ingrese el número de su opción: ")

            if op_admin == '3':
                USER_ID_ACTIVO = None
                ROL_ACTIVO = None
                continue

 
            elif op_admin == '1':
                print("\n[ADMINISTRADORES] a) Crear  b) Ver  c) Eliminar")
                sub = input(" Seleccione letra: ").lower()
                
                if sub == 'a':
                    nid = input("Nuevo ID Admin: ")
                    nnom = input("Nombre: ")
                    npass = input("Contraseña (CSV): ")
                    try:
            
                        cursor_sql.execute("INSERT INTO administradores (id, nombre) VALUES (%s, %s)", (nid, nnom))
                        conexion_sql.commit()
                        
                        with open(CSV_FILE, 'a', newline='', encoding='utf-8') as f:
                            csv.writer(f).writerow([nid, npass, 'Administrador'])
                        print(" Administrador creado.")
                    except sql.Error as e: print(f"error {e}")

                elif sub == 'b':
                    cursor_sql.execute("SELECT * FROM administradores")
                    print("\n LISTA ADMINISTRADORES ")
                    for r in cursor_sql.fetchall(): print(r)

                elif sub == 'c':
                    did = input("ID a eliminar: ")
                    if did == 'admin': print("[ERROR] No se puede borrar al super admin.")
                    else:
                        cursor_sql.execute("DELETE FROM administradores WHERE id=%s", (did,))
                        conexion_sql.commit()
                        print(" Eliminado de SQL")
                else:
                    print(" Opción no válida.")

            elif op_admin == '2':
                print("\n GESTIÓN DE USUARIOS ")
                print("a) Gestión de Cuentas (CRUD Usuarios)")
                print("b) Gestión de Registros de Salud (Ver/Eliminar)")
                print("c) Gestión de Archivos Personales (Ver/Eliminar)")
                
                sub_u = input(" Seleccione una opción (a, b, c): ").lower()

                if sub_u == 'a':
                    print("\n[USUARIO] 1.Crear 2.Ver 3.Modificar 4.Eliminar")
                    sub2 = input(">> Seleccione número: ")
                    
                    if sub2 == '1': 
                        uid = input("ID Usuario: ")
                        unom = input("Nombre: ")
                        uedad = 0
                        while True:
                            try:
                                uedad = int(input("Edad: "))
                                break
                            except: print("Error: Ingrese un número.")
                        umail = input("Correo: ")
                        upass = input("Contraseña (CSV): ")
                        try:
                            cursor_sql.execute("INSERT INTO usuarios VALUES (%s, %s, %s, %s)", (uid, unom, uedad, umail))
                            conexion_sql.commit()
                            with open(CSV_FILE, 'a', newline='', encoding='utf-8') as f:
                                csv.writer(f).writerow([uid, upass, 'Usuario'])
                            print("[OK] Usuario creado.")
                        except sql.Error as e: print(f" Error {e}")
                    
                    elif sub2 == '2':
                        cursor_sql.execute("SELECT * FROM usuarios")
                        print("\nID | Nombre | Edad | Correo")
                        for r in cursor_sql.fetchall(): print(r)

                    elif sub2 == '3': 
                        uid = input("ID usuario a modificar: ")
                        nn = input("Nuevo nombre (Enter para omitir): ")
                        if nn:
                            cursor_sql.execute("UPDATE usuarios SET nombre=%s WHERE id=%s", (nn, uid))
                            conexion_sql.commit()
                            print(" Actualizado")

                    elif sub2 == '4': 
                        uid = input("ID usuario a eliminar: ")
                        cursor_sql.execute("DELETE FROM usuarios WHERE id=%s", (uid,))
                        conexion_sql.commit()
                        print("Usuario eliminado")
                    
                    else:
                        print(" Opción no válida")

              
                elif sub_u == 'b':
                    print("\n[REGISTROS SALUD] 1.Ver Todos 2.Eliminar Registro")
                    sub2 = input("Seleccione número: ")
                    if sub2 == '1':
                        cursor_sql.execute("SELECT * FROM registros_diarios ORDER BY fecha DESC LIMIT 20")
                        print("\n--- ÚLTIMOS 20 REGISTROS (GLOBAL) ---")
                        for r in cursor_sql.fetchall(): print(r)
                    elif sub2 == '2':
                        rid = input("ID Registro a borrar: ")
                        cursor_sql.execute("DELETE FROM registros_diarios WHERE id_registro=%s", (rid,))
                        conexion_sql.commit()
                        print("Registro eliminado.")
                    else:
                        print("Opción no válida.")

                elif sub_u == 'c':
                    print("\n[ARCHIVOS Y NOTAS] 1.Ver Notas 2.Ver Archivos 3.Eliminar Nota")
                    sub2 = input(">> Seleccione número: ")
                    if sub2 == '1':
                        for n in col_notas.find(): print(f"User: {n.get('id_usuario')} | {n.get('texto')}")
                    elif sub2 == '2':
                        for a in col_archivos.find(): print(f"User: {a.get('id_usuario')} | {a.get('ruta_archivo')}")
                    elif sub2 == '3':
                        txt = input("Texto contenido en la nota a borrar: ")
                        res = col_notas.delete_one({"texto": {"$regex": txt}})
                        print(f"Eliminados: {res.deleted_count}")
                    else:
                        print("Opción no válida.")
                else:
                    print("Sub-opción no válida.")
            
            else:
                print("Opción no válida. Intente de nuevo.")

       
        elif ROL_ACTIVO == 'Usuario':
            print(f"\n--- BITÁCORA PERSONAL DE {NOMBRE_USUARIO_ACTIVO} ---")
            print("1. Registrar Día (SQL + Mongo + Foto)")
            print("2. Ver Análisis (Tendencias/Alertas)")
            print("3. Mis Archivos y Notas (Mongo)")
            print("4. Búsqueda y Filtros")
            print("5. Generar Reporte (Semanal/Mensual)")
            print("6. Cerrar Sesión")
            
       
            op_user = input(" Ingrese el número de su opción: ")

            if op_user == '6':
                USER_ID_ACTIVO = None
                ROL_ACTIVO = None
                continue

         
            elif op_user == '1':
                print("\n NUEVA ENTRADA ")
                try:
                    fecha_hoy = datetime.datetime.now().strftime("%Y-%m-%d")
                    
                    print("Datos Fisiológicos (SQL)")
                    
                
                    animo = 0
                    while True:
                        try:
                            animo = int(input("Estado de ánimo (1-10): "))
                            if 1 <= animo <= 10: break
                        except: pass
                        print("Por favor, un número entre 1 y 10.")

                    sueno = float(input("Horas de sueño: "))
                    actividad = input("Actividad física (Ej: Correr 30min): ")
                    ali_desc = input("Alimentación (Descripción): ")
                    sintomas = input("Síntomas (Ej: dolor, fatiga): ")
                    presion = input("Presión Arterial (Ej: 120/80): ")
                    
                    peso = 0
                    while True:
                        try:
                            peso = float(input("Peso (kg): "))
                            break
                        except: print("Peso inválido.")
                    
                    glucosa = float(input("Glucosa (mg/dL) o 0 si no aplica: "))
                    bpm = int(input("Ritmo cardíaco (BPM) o 0: "))

                   
                    sql_in = """INSERT INTO registros_diarios 
                    (id_usuario, fecha, estado_animo, horas_sueno, actividad_fisica, alimentacion_desc, sintomas, presion_arterial, glucosa, peso, bpm)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)"""
                    val = (USER_ID_ACTIVO, fecha_hoy, animo, sueno, actividad, ali_desc, sintomas, presion, glucosa, peso, bpm)
                    cursor_sql.execute(sql_in, val)
                    conexion_sql.commit()
                    print("Datos de salud guardados.")

                    print("\n Datos Cualitativos (MongoDB)")
                    texto_nota = input("Nota del día (sensaciones, eventos): ")
                    tags = input("Etiquetas (sep por comas): ").split(',')
                
                    doc_nota = {
                        "id_usuario": USER_ID_ACTIVO,
                        "fecha": fecha_hoy,
                        "texto": texto_nota,
                        "etiquetas": [t.strip() for t in tags],
                        "estado_animo": animo,
                        "ubicacion": "Medellín, CO", 
                        "clima": {
                            "temperatura": random.randint(15, 30),
                            "condicion": random.choice(["soleado", "lluvioso", "nublado"])
                        },
                        "actividad_destacada": actividad
                    }
                    col_notas.insert_one(doc_nota)
                
                    if input("¿Adjuntar 'foto' de comida? (s/n): ").lower() == 's':
                        ruta = input("Ruta archivo (simulada): ")
                        desc_file = input("Descripción foto: ")
                        doc_file = {
                            "id_usuario": USER_ID_ACTIVO,
                            "fecha": fecha_hoy,
                            "ruta_archivo": ruta,
                            "tipo": "imagen",
                            "descripcion": desc_file,
                            "categoria": "alimentacion",
                            "metadatos": {
                                "calorias_estimadas": random.randint(200, 800), 
                                "fuente": "app_usuario"
                            }
                        }
                        col_archivos.insert_one(doc_file)
                        print(" Archivo adjuntado.")

                    print("\n Día registrado correctamente.")

                except ValueError: print(" Tipo de dato inválido.")
                except Exception as e: print(f"error: {e}")

            elif op_user == '2':
                print("\nANÁLISIS INTELIGENTE ")
                cursor_sql.execute("""
                    SELECT fecha, estado_animo, horas_sueno, presion_arterial, peso 
                    FROM registros_diarios WHERE id_usuario=%s ORDER BY fecha DESC LIMIT 10
                """, (USER_ID_ACTIVO,))
                registros = cursor_sql.fetchall()
                
                if not registros:
                    print("No hay suficientes datos.")
                else:
             
                    prom_animo = sum([r[1] for r in registros]) / len(registros)
                    prom_sueno = sum([r[2] for r in registros]) / len(registros)
                    
                    print(f"\n[TENDENCIAS (Últimos {len(registros)} días)]")
                    print(f"Estado de Ánimo Promedio: {prom_animo:.1f}/10")
                    print(f"Horas de Sueño Promedio: {prom_sueno:.1f} h")
                    
        
                    if prom_sueno < 7 and prom_animo <= 5:
                        print(" Tu falta de sueño (<7h) coincide con un bajo estado de ánimo.")
                    elif prom_sueno >= 7 and prom_animo >= 7:
                        print("El buen descanso está correlacionado con tu buen ánimo.")

                   
                    if len(registros) >= 3:
                        dias_presion_alta = 0
                        for i in range(3):
                            pres = registros[i][3]
                            try:
                                sistolica = int(pres.split('/')[0])
                                if sistolica > 130: dias_presion_alta += 1
                            except: pass
                        
                        if dias_presion_alta == 3:
                            print("Has tenido presión alta (>130) en tus últimos 3 registros.")
                        else:
                            print("Salud Cardiovascular: Estable en los últimos 3 días.")

           
            elif op_user == '3':
                print("\n[MIS NOTAS]")
                for n in col_notas.find({"id_usuario": USER_ID_ACTIVO}):
                    print(f"- {n.get('fecha')}: {n.get('texto')} (Clima: {n.get('clima', {}).get('condicion')})")
                
                print("\n[MIS ARCHIVOS]")
                for a in col_archivos.find({"id_usuario": USER_ID_ACTIVO}):
                    print(f"- {a.get('tipo')}: {a.get('descripcion')} ({a.get('ruta_archivo')})")
                
                if input("\n¿Borrar algún archivo? (s/n): ").lower() == 's':
                    ruta_borrar = input("Escriba la ruta exacta a borrar: ")
                    res = col_archivos.delete_one({"id_usuario": USER_ID_ACTIVO, "ruta_archivo": ruta_borrar})
                    if res.deleted_count > 0: print("Archivo eliminado.")
                    else: print("No encontrado.")

      
            elif op_user == '4':
                criterio = input("Buscar por fecha o palabra clave en notas: (f / p) ").lower()
                
                if criterio == 'f':
                    f_busq = input("Fecha (YYYY-MM-DD): ")
                    cursor_sql.execute("SELECT * FROM registros_diarios WHERE id_usuario=%s AND fecha=%s", (USER_ID_ACTIVO, f_busq))
                    res_sql = cursor_sql.fetchall()
                    res_mongo = list(col_notas.find({"id_usuario": USER_ID_ACTIVO, "fecha": f_busq}))
                    
                    print(f"\nResultados del {f_busq}:")
                    if res_sql: print(f"SQL: Ánimo {res_sql[0][3]}, Sueño {res_sql[0][4]}")
                    for rm in res_mongo: print(f"Mongo: {rm.get('texto')}")
                    
                elif criterio == 'p':
                    kw = input("Palabra clave: ")
                    resultados = col_notas.find({"id_usuario": USER_ID_ACTIVO, "texto": {"$regex": kw, "$options": "i"}})
                    print("\nNotas encontradas:")
                    for r in resultados:
                        print(f"[{r.get('fecha')}] {r.get('texto')}")

           
            elif op_user == '5':
                fmt = input("Formato (json/txt): ").lower()
                fname = f"reporte_{USER_ID_ACTIVO}_{datetime.date.today()}.{fmt}"
                
                
                cursor_sql.execute("SELECT * FROM registros_diarios WHERE id_usuario=%s", (USER_ID_ACTIVO,))
                datos_sql = cursor_sql.fetchall()
                datos_mongo = list(col_notas.find({"id_usuario": USER_ID_ACTIVO}, {"_id": 0}))
                
                try:
                    if fmt == 'json':
                        export_data = {
                            "usuario": USER_ID_ACTIVO,
                            "generado": str(datetime.datetime.now()),
                            "registros_salud": str(datos_sql), 
                            "notas": datos_mongo
                        }
                        with open(fname, 'w', encoding='utf-8') as f:
                            json.dump(export_data, f, indent=4)
                            
                    else: 
                        with open(fname, 'w', encoding='utf-8') as f:
                            f.write(f"REPORTE DE SALUD - USUARIO {USER_ID_ACTIVO}\n")
                            f.write("="*40 + "\n\n")
                            f.write("HISTORIAL CLÍNICO (SQL):\n")
                            for row in datos_sql: f.write(str(row) + "\n")
                            f.write("\nDIARIO PERSONAL (MONGO):\n")
                            for row in datos_mongo: 
                                f.write(f"[{row.get('fecha')}] {row.get('texto')} (Tags: {row.get('etiquetas')})\n")
                    
                    print(f" Reporte guardado como {fname}")
                except Exception as e:
                    print(f"error al exportar {e}")
            
            else:
                print("Opción no válida, intenta de nuevo")

        
        else:
            print(f"\n Rol desconocido: '{ROL_ACTIVO}'.")
            print("Posible error en el archivo CSV (espacios o nombres incorrectos).")
            USER_ID_ACTIVO = None
            ROL_ACTIVO = None
            if input("Presione ENTER para reintentar..."): pass


if conexion_sql: 
    cursor_sql.close()
    conexion_sql.close()
if cliente_mongo:
    cliente_mongo.close()
print("Gracias por usar RegiLite.")