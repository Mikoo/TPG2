import requests
from datetime import datetime

# URL base del servidor y token
URL_BASE = "http://127.0.0.1:8000"
HEADERS = {"Authorization": "Bearer token-secreto-estudiante"}

# Registrar log de auditoria
def registrar_log(operacion):
    ahora = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open("logs.txt", "a", encoding="utf-8") as f:
        f.write(f"{ahora} | estudiante | {operacion}\n")

# Pedir y validar la fecha de ingreso en formato DD-MM-AAAA o DDMM
def pedir_fecha_ingreso(prompt_msg):
    while True:
        fecha_in = input(prompt_msg)
        fecha_limpia = fecha_in.replace("-", "").strip()
        if not fecha_limpia.isdigit():
            print("Error: La fecha debe contener solo numeros (y guiones opcionales).")
            continue
            
        anio_actual = datetime.now().year
        
        if len(fecha_limpia) == 4:
            dia = int(fecha_limpia[0:2])
            mes = int(fecha_limpia[2:4])
            anio = anio_actual
        elif len(fecha_limpia) == 8:
            dia = int(fecha_limpia[0:2])
            mes = int(fecha_limpia[2:4])
            anio = int(fecha_limpia[4:8])
        else:
            print("Error: Formato de fecha invalido. Debe tener 4 u 8 digitos (ej: 2506 o 25-06-2026).")
            continue
            
        # Validar anio actual
        if anio != anio_actual:
            print(f"Error: El año debe ser el actual ({anio_actual}). No se permiten años anteriores o futuros.")
            continue
            
        # Validar mes
        if mes < 1 or mes > 12:
            print("Error: El mes debe estar entre 1 y 12.")
            continue
            
        # Validar dias por mes
        dias_por_mes = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
        if anio % 4 == 0 and (anio % 100 != 0 or anio % 400 == 0):
            dias_por_mes[1] = 29
            
        if dia < 1 or dia > dias_por_mes[mes - 1]:
            print(f"Error: El dia {dia} no es valido para el mes {mes}.")
            continue
            
        return f"{dia:02d}-{mes:02d}-{anio}"

# Modulo de gestion de pacientes
def gestionar_pacientes():
    while True:
        print("\n--- GESTION DE PACIENTES ---")
        print("1. Alta de Paciente")
        print("2. Buscar Paciente por ID")
        print("3. Modificar Paciente")
        print("4. Eliminar Paciente")
        print("5. Listar Pacientes")
        print("6. Volver al Menu Principal")
        opcion = input("Seleccione una opcion: ")

        if opcion == "1":
            # Alta de paciente
            try:
                # Obtener pacientes actuales para calcular el siguiente ID
                r_todos = requests.get(f"{URL_BASE}/pacientes", headers=HEADERS)
                if r_todos.status_code == 200:
                    pacientes = r_todos.json()
                    proximo_id = 1
                    if pacientes:
                        proximo_id = max(p["id"] for p in pacientes) + 1
                else:
                    proximo_id = 1

                id_str = f"{proximo_id:03d}"
                print(f"ID auto-generado para el alta: {id_str}")

                # Validacion del DNI de 8 numeros
                while True:
                    dni = input(f"ID: {id_str}>>> Ingrese DNI: ")
                    if len(dni) == 8 and dni.isdigit():
                        break
                    print("Error: El DNI debe contener exactamente 8 números.")

                nombre = input("Ingrese Nombre: ")
                apellido = input("Ingrese Apellido: ")
                enfermedad = input("Ingrese Enfermedad: ")
                
                payload = {"id": proximo_id, "dni": dni, "nombre": nombre, "apellido": apellido, "enfermedad": enfermedad}
                # Peticion HTTP POST
                r = requests.post(f"{URL_BASE}/pacientes", json=payload, headers=HEADERS)
                if r.status_code == 200:
                    print("Paciente creado exitosamente.")
                    registrar_log(f"Alta de paciente ID {proximo_id}")
                elif r.status_code == 400:
                    try:
                        error_detalle = r.json().get("detail", "ID ya existe o datos invalidos.")
                        print(f"Error: {error_detalle}")
                    except Exception:
                        print("Error: El ID ya existe o datos invalidos.")
                else:
                    print(f"Error en la operacion: {r.status_code}")
            except ValueError:
                print("Error: Datos invalidos.")
            except requests.exceptions.RequestException:
                print("Error: No se pudo conectar con el servidor hospitalario")

        elif opcion == "2":
            # Buscar paciente por ID
            try:
                pid = int(input("Ingrese ID a buscar (ej: 1 o 001): "))
                # Peticion HTTP GET por ID
                r = requests.get(f"{URL_BASE}/pacientes/{pid}", headers=HEADERS)
                if r.status_code == 200:
                    p = r.json()
                    print(f"ID: {p['id']:03d} | DNI: {p['dni']} | Nombre: {p['nombre']} {p['apellido']} | Enfermedad: {p['enfermedad']}")
                elif r.status_code == 404:
                    print("Error: Paciente no encontrado.")
                else:
                    print(f"Error: {r.status_code}")
            except ValueError:
                print("Error: El ID debe ser un numero entero.")
            except requests.exceptions.RequestException:
                print("Error: No se pudo conectar con el servidor hospitalario")

        elif opcion == "3":
            # Modificar paciente
            try:
                pid = int(input("Ingrese ID del paciente a modificar (ej: 1 o 001): "))
                # Validar si existe primero
                r_verificar = requests.get(f"{URL_BASE}/pacientes/{pid}", headers=HEADERS)
                if r_verificar.status_code == 404:
                    print("Error: Paciente no encontrado.")
                    continue
                elif r_verificar.status_code != 200:
                    print(f"Error: {r_verificar.status_code}")
                    continue
                
                # Validacion del DNI de 8 numeros
                while True:
                    dni = input("Ingrese nuevo DNI: ")
                    if len(dni) == 8 and dni.isdigit():
                        break
                    print("Error: El DNI debe contener exactamente 8 números.")

                nombre = input("Ingrese nuevo Nombre: ")
                apellido = input("Ingrese nuevo Apellido: ")
                enfermedad = input("Ingrese nueva Enfermedad: ")
                
                payload = {"id": pid, "dni": dni, "nombre": nombre, "apellido": apellido, "enfermedad": enfermedad}
                # Peticion HTTP PUT
                r = requests.put(f"{URL_BASE}/pacientes/{pid}", json=payload, headers=HEADERS)
                if r.status_code == 200:
                    print("Paciente modificado exitosamente.")
                    registrar_log(f"Modificacion de paciente ID {pid}")
                elif r.status_code == 400:
                    try:
                        error_detalle = r.json().get("detail", "Datos invalidos.")
                        print(f"Error: {error_detalle}")
                    except Exception:
                        print("Error: Datos invalidos.")
                else:
                    print(f"Error: {r.status_code}")
            except ValueError:
                print("Error: El ID debe ser un numero entero.")
            except requests.exceptions.RequestException:
                print("Error: No se pudo conectar con el servidor hospitalario")

        elif opcion == "4":
            # Eliminar paciente
            try:
                pid = int(input("Ingrese ID del paciente a eliminar (ej: 1 o 001): "))
                # Peticion HTTP DELETE
                r = requests.delete(f"{URL_BASE}/pacientes/{pid}", headers=HEADERS)
                if r.status_code == 200:
                    print("Paciente eliminado exitosamente.")
                    registrar_log(f"Eliminacion de paciente ID {pid}")
                elif r.status_code == 404:
                    print("Error: Paciente no encontrado.")
                else:
                    print(f"Error: {r.status_code}")
            except ValueError:
                print("Error: El ID debe ser un numero entero.")
            except requests.exceptions.RequestException:
                print("Error: No se pudo conectar con el servidor hospitalario")

        elif opcion == "5":
            # Listar pacientes
            try:
                # Peticion HTTP GET
                r = requests.get(f"{URL_BASE}/pacientes", headers=HEADERS)
                if r.status_code == 200:
                    pacientes = r.json()
                    if not pacientes:
                        print("No hay pacientes registrados.")
                    for p in pacientes:
                        print(f"ID: {p['id']:03d} | DNI: {p['dni']} | Nombre: {p['nombre']} {p['apellido']} | Enfermedad: {p['enfermedad']}")
                else:
                    print(f"Error: {r.status_code}")
            except requests.exceptions.RequestException:
                print("Error: No se pudo conectar con el servidor hospitalario")

        elif opcion == "6":
            break
        else:
            print("Opcion invalida.")

# Modulo de gestion de medicos
def gestionar_medicos():
    while True:
        print("\n--- GESTION DE MEDICOS ---")
        print("1. Alta de Medico")
        print("2. Buscar Medico por ID")
        print("3. Modificar Medico")
        print("4. Eliminar Medico")
        print("5. Listar Medicos")
        print("6. Volver al Menu Principal")
        opcion = input("Seleccione una opcion: ")

        if opcion == "1":
            # Alta de medico
            try:
                # Obtener medicos actuales para calcular el siguiente ID
                r_todos = requests.get(f"{URL_BASE}/medicos", headers=HEADERS)
                if r_todos.status_code == 200:
                    medicos = r_todos.json()
                    proximo_id = 1
                    if medicos:
                        proximo_id = max(m["id"] for m in medicos) + 1
                else:
                    proximo_id = 1

                id_str = f"{proximo_id:03d}"
                print(f"ID auto-generado para el alta: {id_str}")

                # Validacion del DNI de 8 numeros
                while True:
                    dni = input(f"ID: {id_str}>>> Ingrese DNI: ")
                    if len(dni) == 8 and dni.isdigit():
                        break
                    print("Error: El DNI debe contener exactamente 8 números.")

                nombre = input("Ingrese Nombre: ")
                especialidad = input("Ingrese Especialidad: ")
                
                payload = {"id": proximo_id, "dni": dni, "nombre": nombre, "especialidad": especialidad}
                # Peticion HTTP POST
                r = requests.post(f"{URL_BASE}/medicos", json=payload, headers=HEADERS)
                if r.status_code == 200:
                    print("Medico creado exitosamente.")
                    registrar_log(f"Alta de medico ID {proximo_id}")
                elif r.status_code == 400:
                    try:
                        error_detalle = r.json().get("detail", "ID ya existe o datos invalidos.")
                        print(f"Error: {error_detalle}")
                    except Exception:
                        print("Error: El ID ya existe o datos invalidos.")
                else:
                    print(f"Error: {r.status_code}")
            except ValueError:
                print("Error: Datos invalidos.")
            except requests.exceptions.RequestException:
                print("Error: No se pudo conectar con el servidor hospitalario")

        elif opcion == "2":
            # Buscar medico por ID
            try:
                mid = int(input("Ingrese ID a buscar (ej: 1 o 001): "))
                # Peticion HTTP GET por ID
                r = requests.get(f"{URL_BASE}/medicos/{mid}", headers=HEADERS)
                if r.status_code == 200:
                    m = r.json()
                    print(f"ID: {m['id']:03d} | DNI: {m['dni']} | Nombre: {m['nombre']} | Especialidad: {m['especialidad']}")
                elif r.status_code == 404:
                    print("Error: Medico no encontrado.")
                else:
                    print(f"Error: {r.status_code}")
            except ValueError:
                print("Error: El ID debe ser un numero entero.")
            except requests.exceptions.RequestException:
                print("Error: No se pudo conectar con el servidor hospitalario")

        elif opcion == "3":
            # Modificar medico
            try:
                mid = int(input("Ingrese ID del medico a modificar (ej: 1 o 001): "))
                # Validar si existe primero
                r_verificar = requests.get(f"{URL_BASE}/medicos/{mid}", headers=HEADERS)
                if r_verificar.status_code == 404:
                    print("Error: Medico no encontrado.")
                    continue
                elif r_verificar.status_code != 200:
                    print(f"Error: {r_verificar.status_code}")
                    continue
                
                # Validacion del DNI de 8 numeros
                while True:
                    dni = input("Ingrese nuevo DNI: ")
                    if len(dni) == 8 and dni.isdigit():
                        break
                    print("Error: El DNI debe contener exactamente 8 números.")

                nombre = input("Ingrese nuevo Nombre: ")
                especialidad = input("Ingrese nueva Especialidad: ")
                
                payload = {"id": mid, "dni": dni, "nombre": nombre, "especialidad": especialidad}
                # Peticion HTTP PUT
                r = requests.put(f"{URL_BASE}/medicos/{mid}", json=payload, headers=HEADERS)
                if r.status_code == 200:
                    print("Medico modificado exitosamente.")
                    registrar_log(f"Modificacion de medico ID {mid}")
                elif r.status_code == 400:
                    try:
                        error_detalle = r.json().get("detail", "Datos invalidos.")
                        print(f"Error: {error_detalle}")
                    except Exception:
                        print("Error: Datos invalidos.")
                else:
                    print(f"Error: {r.status_code}")
            except ValueError:
                print("Error: El ID debe ser un numero entero.")
            except requests.exceptions.RequestException:
                print("Error: No se pudo conectar con el servidor hospitalario")

        elif opcion == "4":
            # Eliminar medico
            try:
                mid = int(input("Ingrese ID del medico a eliminar (ej: 1 o 001): "))
                # Peticion HTTP DELETE
                r = requests.delete(f"{URL_BASE}/medicos/{mid}", headers=HEADERS)
                if r.status_code == 200:
                    print("Medico eliminado exitosamente.")
                    registrar_log(f"Eliminacion de medico ID {mid}")
                elif r.status_code == 404:
                    print("Error: Medico no encontrado.")
                else:
                    print(f"Error: {r.status_code}")
            except ValueError:
                print("Error: El ID debe ser un numero entero.")
            except requests.exceptions.RequestException:
                print("Error: No se pudo conectar con el servidor hospitalario")

        elif opcion == "5":
            # Listar medicos
            try:
                # Peticion HTTP GET
                r = requests.get(f"{URL_BASE}/medicos", headers=HEADERS)
                if r.status_code == 200:
                    medicos = r.json()
                    if not medicos:
                        print("No hay medicos registrados.")
                    for m in medicos:
                        print(f"ID: {m['id']:03d} | DNI: {m['dni']} | Nombre: {m['nombre']} | Especialidad: {m['especialidad']}")
                else:
                    print(f"Error: {r.status_code}")
            except requests.exceptions.RequestException:
                print("Error: No se pudo conectar con el servidor hospitalario")

        elif opcion == "6":
            break
        else:
            print("Opcion invalida.")

# Modulo de gestion de internaciones
def gestionar_internaciones():
    while True:
        print("\n--- GESTION DE INTERNACIONES ---")
        print("1. Alta de Internacion")
        print("2. Buscar Internacion por ID")
        print("3. Modificar Internacion")
        print("4. Eliminar Internacion")
        print("5. Listar Internaciones")
        print("6. Volver al Menu Principal")
        opcion = input("Seleccione una opcion: ")

        if opcion == "1":
            # Alta de internacion
            try:
                # Obtener internaciones actuales para calcular el siguiente ID
                r_todos = requests.get(f"{URL_BASE}/internaciones", headers=HEADERS)
                if r_todos.status_code == 200:
                    internaciones = r_todos.json()
                    proximo_id = 1
                    if internaciones:
                        proximo_id = max(i["id"] for i in internaciones) + 1
                else:
                    proximo_id = 1

                id_str = f"{proximo_id:03d}"
                print(f"ID auto-generado para el alta: {id_str}")

                # Validar existencia de paciente inmediatamente
                while True:
                    try:
                        paciente_id = int(input(f"ID: {id_str}>>> Ingrese ID del Paciente: "))
                        r_pac = requests.get(f"{URL_BASE}/pacientes/{paciente_id}", headers=HEADERS)
                        if r_pac.status_code == 200:
                            break
                        elif r_pac.status_code == 404:
                            print("Error: El paciente ingresado no existe.")
                        else:
                            print(f"Error al validar paciente: {r_pac.status_code}")
                    except ValueError:
                        print("Error: El ID debe ser un numero entero.")

                # Validar existencia de medico inmediatamente
                while True:
                    try:
                        medico_id = int(input("Ingrese ID del Medico: "))
                        r_med = requests.get(f"{URL_BASE}/medicos/{medico_id}", headers=HEADERS)
                        if r_med.status_code == 200:
                            break
                        elif r_med.status_code == 404:
                            print("Error: El medico ingresado no existe.")
                        else:
                            print(f"Error al validar medico: {r_med.status_code}")
                    except ValueError:
                        print("Error: El ID debe ser un numero entero.")

                # Validar que la cama este libre inmediatamente
                while True:
                    cama = input("Ingrese Cama: ")
                    r_ints = requests.get(f"{URL_BASE}/internaciones", headers=HEADERS)
                    if r_ints.status_code == 200:
                        ints = r_ints.json()
                        cama_ocupada = False
                        for item in ints:
                            if item["cama"] == cama:
                                cama_ocupada = True
                                break
                        if cama_ocupada:
                            print("Error: La cama ya esta ocupada por otra internacion.")
                            continue
                        break
                    else:
                        print(f"Error al validar cama: {r_ints.status_code}")
                        break

                # Pedir y validar fecha de ingreso
                fecha_ingreso = pedir_fecha_ingreso("Ingrese Fecha de Ingreso (DD-MM-AAAA o DDMM): ")
                
                payload = {
                    "id": proximo_id,
                    "paciente_id": paciente_id,
                    "medico_id": medico_id,
                    "cama": cama,
                    "fecha_ingreso": fecha_ingreso
                }
                # Peticion HTTP POST
                r = requests.post(f"{URL_BASE}/internaciones", json=payload, headers=HEADERS)
                if r.status_code == 200:
                    print("Internacion creada exitosamente.")
                    registrar_log(f"Alta de internacion ID {proximo_id}")
                elif r.status_code == 400:
                    try:
                        error_detalle = r.json().get("detail", "Datos invalidos.")
                        print(f"Error: {error_detalle}")
                    except Exception:
                        print("Error: Datos invalidos.")
                else:
                    print(f"Error: {r.status_code}")
            except ValueError:
                print("Error: Los IDs deben ser numeros enteros.")
            except requests.exceptions.RequestException:
                print("Error: No se pudo conectar con el servidor hospitalario")

        elif opcion == "2":
            # Buscar internacion por ID
            try:
                iid = int(input("Ingrese ID a buscar (ej: 1 o 001): "))
                # Peticion HTTP GET por ID
                r = requests.get(f"{URL_BASE}/internaciones/{iid}", headers=HEADERS)
                if r.status_code == 200:
                    i = r.json()
                    print(f"ID: {i['id']:03d} | Paciente ID: {i['paciente_id']:03d} | Medico ID: {i['medico_id']:03d} | Cama: {i['cama']} | Ingreso: {i['fecha_ingreso']}")
                elif r.status_code == 404:
                    print("Error: Internacion no encontrada.")
                else:
                    print(f"Error: {r.status_code}")
            except ValueError:
                print("Error: El ID debe ser un numero entero.")
            except requests.exceptions.RequestException:
                print("Error: No se pudo conectar con el servidor hospitalario")

        elif opcion == "3":
            # Modificar internacion
            try:
                iid = int(input("Ingrese ID de la internacion a modificar (ej: 1 o 001): "))
                # Validar si existe primero
                r_verificar = requests.get(f"{URL_BASE}/internaciones/{iid}", headers=HEADERS)
                if r_verificar.status_code == 404:
                    print("Error: Internacion no encontrada.")
                    continue
                elif r_verificar.status_code != 200:
                    print(f"Error: {r_verificar.status_code}")
                    continue
                
                # Validar existencia de paciente inmediatamente al modificar
                while True:
                    try:
                        paciente_id = int(input("Ingrese nuevo ID del Paciente: "))
                        r_pac = requests.get(f"{URL_BASE}/pacientes/{paciente_id}", headers=HEADERS)
                        if r_pac.status_code == 200:
                            break
                        elif r_pac.status_code == 404:
                            print("Error: El paciente ingresado no existe.")
                        else:
                            print(f"Error al validar paciente: {r_pac.status_code}")
                    except ValueError:
                        print("Error: El ID debe ser un numero entero.")

                # Validar existencia de medico inmediatamente al modificar
                while True:
                    try:
                        medico_id = int(input("Ingrese nuevo ID del Medico: "))
                        r_med = requests.get(f"{URL_BASE}/medicos/{medico_id}", headers=HEADERS)
                        if r_med.status_code == 200:
                            break
                        elif r_med.status_code == 404:
                            print("Error: El medico ingresado no existe.")
                        else:
                            print(f"Error al validar medico: {r_med.status_code}")
                    except ValueError:
                        print("Error: El ID debe ser un numero entero.")

                # Validar que la cama este libre inmediatamente al modificar
                while True:
                    cama = input("Ingrese nueva Cama: ")
                    r_ints = requests.get(f"{URL_BASE}/internaciones", headers=HEADERS)
                    if r_ints.status_code == 200:
                        ints = r_ints.json()
                        cama_ocupada = False
                        for item in ints:
                            if item["cama"] == cama and item["id"] != iid:
                                cama_ocupada = True
                                break
                        if cama_ocupada:
                            print("Error: La cama ya esta ocupada por otra internacion.")
                            continue
                        break
                    else:
                        print(f"Error al validar cama: {r_ints.status_code}")
                        break
                
                # Pedir y validar fecha de ingreso modificada
                fecha_ingreso = pedir_fecha_ingreso("Ingrese nueva Fecha de Ingreso (DD-MM-AAAA o DDMM): ")
                
                payload = {
                    "id": iid,
                    "paciente_id": paciente_id,
                    "medico_id": medico_id,
                    "cama": cama,
                    "fecha_ingreso": fecha_ingreso
                }
                # Peticion HTTP PUT
                r = requests.put(f"{URL_BASE}/internaciones/{iid}", json=payload, headers=HEADERS)
                if r.status_code == 200:
                    print("Internacion modificada exitosamente.")
                    registrar_log(f"Modificacion de internacion ID {iid}")
                elif r.status_code == 400:
                    try:
                        error_detalle = r.json().get("detail", "Datos invalidos.")
                        print(f"Error: {error_detalle}")
                    except Exception:
                        print("Error: Datos invalidos.")
                else:
                    print(f"Error: {r.status_code}")
            except ValueError:
                print("Error: Los IDs deben ser numeros enteros.")
            except requests.exceptions.RequestException:
                print("Error: No se pudo conectar con el servidor hospitalario")

        elif opcion == "4":
            # Eliminar internacion
            try:
                iid = int(input("Ingrese ID de la internacion a eliminar (ej: 1 o 001): "))
                # Peticion HTTP DELETE
                r = requests.delete(f"{URL_BASE}/internaciones/{iid}", headers=HEADERS)
                if r.status_code == 200:
                    print("Internacion eliminada exitosamente.")
                    registrar_log(f"Eliminacion de internacion ID {iid}")
                elif r.status_code == 404:
                    print("Error: Internacion no encontrada.")
                else:
                    print(f"Error: {r.status_code}")
            except ValueError:
                print("Error: El ID debe ser un numero entero.")
            except requests.exceptions.RequestException:
                print("Error: No se pudo conectar con el servidor hospitalario")

        elif opcion == "5":
            # Listar internaciones
            try:
                # Peticion HTTP GET
                r = requests.get(f"{URL_BASE}/internaciones", headers=HEADERS)
                if r.status_code == 200:
                    internaciones = r.json()
                    if not internaciones:
                        print("No hay internaciones registradas.")
                    for i in internaciones:
                        print(f"ID: {i['id']:03d} | Paciente ID: {i['paciente_id']:03d} | Medico ID: {i['medico_id']:03d} | Cama: {i['cama']} | Ingreso: {i['fecha_ingreso']}")
                else:
                    print(f"Error: {r.status_code}")
            except requests.exceptions.RequestException:
                print("Error: No se pudo conectar con el servidor hospitalario")

        elif opcion == "6":
            break
        else:
            print("Opcion invalida.")

# Menu interactivo principal
def main():
    while True:
        print("\n=== SISTEMA DE GESTION HOSPITALARIA ===")
        print("1. Gestionar Pacientes")
        print("2. Gestionar Medicos")
        print("3. Gestionar Internaciones")
        print("4. Salir")
        opcion = input("Seleccione una opcion: ")

        if opcion == "1":
            gestionar_pacientes()
        elif opcion == "2":
            gestionar_medicos()
        elif opcion == "3":
            gestionar_internaciones()
        elif opcion == "4":
            print("Saliendo del sistema...")
            break
        else:
            print("Opcion invalida. Intente de nuevo.")

if __name__ == "__main__":
    main()

