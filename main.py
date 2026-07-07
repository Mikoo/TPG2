import json
from datetime import datetime
from fastapi import FastAPI, Request, HTTPException
from models import Paciente, Medico, Internacion

# Inicializar la aplicacion
app = FastAPI()

# Constantes de persistencia
ARCH_PACIENTES = "pacientes.json"
ARCH_MEDICOS = "medicos.json"
ARCH_INTERNACIONES = "internaciones.json"

# Convertir objeto Pydantic a diccionario de forma compatible
def convertir_dict(objeto):
    if hasattr(objeto, "model_dump"):
        return objeto.model_dump()
    return objeto.dict()

# Cargar datos desde el archivo json correspondiente
def cargar_datos(archivo):
    try:
        with open(archivo, "r", encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return []

# Guardar datos en el archivo json correspondiente
def guardar_datos(archivo, datos):
    try:
        with open(archivo, "w", encoding="utf-8") as f:
            json.dump(datos, f, indent=4, ensure_ascii=False)
    except Exception:
        pass

# Validar el formato de la fecha DD-MM-AAAA y anio actual
def validar_fecha(fecha_str):
    try:
        partes = fecha_str.split("-")
        if len(partes) != 3:
            return False
        dia = int(partes[0])
        mes = int(partes[1])
        anio = int(partes[2])
        
        # Validar anio actual
        anio_actual = datetime.now().year
        if anio != anio_actual:
            return False
            
        # Validar mes
        if mes < 1 or mes > 12:
            return False
            
        # Validar dias por mes
        dias_por_mes = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
        # Bisiesto
        if anio % 4 == 0 and (anio % 100 != 0 or anio % 400 == 0):
            dias_por_mes[1] = 29
            
        if dia < 1 or dia > dias_por_mes[mes - 1]:
            return False
            
        return True
    except Exception:
        return False

# Validar el token estatico de autorizacion
def validar_token(request: Request):
    token = request.headers.get("Authorization")
    if token != "Bearer token-secreto-estudiante":
        raise HTTPException(status_code=401, detail="No autorizado")

# CRUD de pacientes

# Obtener todos los pacientes
@app.get("/pacientes")
def obtener_pacientes(request: Request):
    validar_token(request)
    return cargar_datos(ARCH_PACIENTES)

# Obtener un paciente por id
@app.get("/pacientes/{id}")
def obtener_paciente(id: int, request: Request):
    validar_token(request)
    datos = cargar_datos(ARCH_PACIENTES)
    for p in datos:
        if p["id"] == id:
            return p
    raise HTTPException(status_code=404, detail="Paciente no encontrado")

# Crear un paciente
@app.post("/pacientes")
def crear_paciente(paciente: Paciente, request: Request):
    validar_token(request)
    # Validar DNI
    if len(paciente.dni) != 8 or not paciente.dni.isdigit():
        raise HTTPException(status_code=400, detail="El DNI debe contener exactamente 8 números.")
    datos = cargar_datos(ARCH_PACIENTES)
    for p in datos:
        if p["id"] == paciente.id:
            raise HTTPException(status_code=400, detail="ID ya existe")
    datos.append(convertir_dict(paciente))
    guardar_datos(ARCH_PACIENTES, datos)
    return paciente

# Actualizar un paciente
@app.put("/pacientes/{id}")
def actualizar_paciente(id: int, paciente: Paciente, request: Request):
    validar_token(request)
    # Validar DNI
    if len(paciente.dni) != 8 or not paciente.dni.isdigit():
        raise HTTPException(status_code=400, detail="El DNI debe contener exactamente 8 números.")
    datos = cargar_datos(ARCH_PACIENTES)
    encontrado = False
    for i in range(len(datos)):
        if datos[i]["id"] == id:
            datos[i] = convertir_dict(paciente)
            datos[i]["id"] = id
            encontrado = True
            break
    if not encontrado:
        raise HTTPException(status_code=404, detail="Paciente no encontrado")
    guardar_datos(ARCH_PACIENTES, datos)
    return paciente

# Eliminar un paciente
@app.delete("/pacientes/{id}")
def eliminar_paciente(id: int, request: Request):
    validar_token(request)
    datos = cargar_datos(ARCH_PACIENTES)
    encontrado = False
    for i in range(len(datos)):
        if datos[i]["id"] == id:
            datos.pop(i)
            encontrado = True
            break
    if not encontrado:
        raise HTTPException(status_code=404, detail="Paciente no encontrado")
    guardar_datos(ARCH_PACIENTES, datos)
    return {"mensaje": "Paciente eliminado"}

# CRUD de medicos

# Obtener todos los medicos
@app.get("/medicos")
def obtener_medicos(request: Request):
    validar_token(request)
    return cargar_datos(ARCH_MEDICOS)

# Obtener un medico por id
@app.get("/medicos/{id}")
def obtener_medico(id: int, request: Request):
    validar_token(request)
    datos = cargar_datos(ARCH_MEDICOS)
    for m in datos:
        if m["id"] == id:
            return m
    raise HTTPException(status_code=404, detail="Medico no encontrado")

# Crear un medico
@app.post("/medicos")
def crear_medico(medico: Medico, request: Request):
    validar_token(request)
    # Validar DNI
    if len(medico.dni) != 8 or not medico.dni.isdigit():
        raise HTTPException(status_code=400, detail="El DNI debe contener exactamente 8 números.")
    datos = cargar_datos(ARCH_MEDICOS)
    for m in datos:
        if m["id"] == medico.id:
            raise HTTPException(status_code=400, detail="ID ya existe")
    datos.append(convertir_dict(medico))
    guardar_datos(ARCH_MEDICOS, datos)
    return medico

# Actualizar un medico
@app.put("/medicos/{id}")
def actualizar_medico(id: int, medico: Medico, request: Request):
    validar_token(request)
    # Validar DNI
    if len(medico.dni) != 8 or not medico.dni.isdigit():
        raise HTTPException(status_code=400, detail="El DNI debe contener exactamente 8 números.")
    datos = cargar_datos(ARCH_MEDICOS)
    encontrado = False
    for i in range(len(datos)):
        if datos[i]["id"] == id:
            datos[i] = convertir_dict(medico)
            datos[i]["id"] = id
            encontrado = True
            break
    if not encontrado:
        raise HTTPException(status_code=404, detail="Medico no encontrado")
    guardar_datos(ARCH_MEDICOS, datos)
    return medico

# Eliminar un medico
@app.delete("/medicos/{id}")
def eliminar_medico(id: int, request: Request):
    validar_token(request)
    datos = cargar_datos(ARCH_MEDICOS)
    encontrado = False
    for i in range(len(datos)):
        if datos[i]["id"] == id:
            datos.pop(i)
            encontrado = True
            break
    if not encontrado:
        raise HTTPException(status_code=404, detail="Medico no encontrado")
    guardar_datos(ARCH_MEDICOS, datos)
    return {"mensaje": "Medico eliminado"}

# CRUD de internaciones

# Obtener todas las internaciones
@app.get("/internaciones")
def obtener_internaciones(request: Request):
    validar_token(request)
    return cargar_datos(ARCH_INTERNACIONES)

# Obtener una internacion por id
@app.get("/internaciones/{id}")
def obtener_internacion(id: int, request: Request):
    validar_token(request)
    datos = cargar_datos(ARCH_INTERNACIONES)
    for i in datos:
        if i["id"] == id:
            return i
    raise HTTPException(status_code=404, detail="Internacion no encontrada")

# Crear una internacion
@app.post("/internaciones")
def crear_internacion(internacion: Internacion, request: Request):
    validar_token(request)
    
    # Validar Fecha
    if not validar_fecha(internacion.fecha_ingreso):
        raise HTTPException(status_code=400, detail="Fecha invalida. Debe ser DD-MM-AAAA del año actual.")
        
    # Verificar que el paciente exista
    pacientes = cargar_datos(ARCH_PACIENTES)
    paciente_existe = False
    for p in pacientes:
        if p["id"] == internacion.paciente_id:
            paciente_existe = True
            break
    if not paciente_existe:
        raise HTTPException(status_code=400, detail="El paciente ingresado no existe.")
        
    # Verificar que el medico exista
    medicos = cargar_datos(ARCH_MEDICOS)
    medico_existe = False
    for m in medicos:
        if m["id"] == internacion.medico_id:
            medico_existe = True
            break
    if not medico_existe:
        raise HTTPException(status_code=400, detail="El medico ingresado no existe.")
        
    # Verificar que la cama este libre
    internaciones = cargar_datos(ARCH_INTERNACIONES)
    for i in internaciones:
        if i["cama"] == internacion.cama:
            raise HTTPException(status_code=400, detail="La cama ya esta ocupada por otra internacion.")
            
    # Verificar que el ID de la internacion no este duplicado
    for i in internaciones:
        if i["id"] == internacion.id:
            raise HTTPException(status_code=400, detail="El ID de la internacion ya existe.")
            
    internaciones.append(convertir_dict(internacion))
    guardar_datos(ARCH_INTERNACIONES, internaciones)
    return internacion

# Actualizar una internacion
@app.put("/internaciones/{id}")
def actualizar_internacion(id: int, internacion: Internacion, request: Request):
    validar_token(request)
    
    # Validar Fecha
    if not validar_fecha(internacion.fecha_ingreso):
        raise HTTPException(status_code=400, detail="Fecha invalida. Debe ser DD-MM-AAAA del año actual.")
        
    # Verificar que el paciente exista
    pacientes = cargar_datos(ARCH_PACIENTES)
    paciente_existe = False
    for p in pacientes:
        if p["id"] == internacion.paciente_id:
            paciente_existe = True
            break
    if not paciente_existe:
        raise HTTPException(status_code=400, detail="El paciente ingresado no existe.")
        
    # Verificar que el medico exista
    medicos = cargar_datos(ARCH_MEDICOS)
    medico_existe = False
    for m in medicos:
        if m["id"] == internacion.medico_id:
            medico_existe = True
            break
    if not medico_existe:
        raise HTTPException(status_code=400, detail="El medico ingresado no existe.")
        
    # Verificar que la cama este libre (excluyendo la actual)
    internaciones = cargar_datos(ARCH_INTERNACIONES)
    for i in internaciones:
        if i["cama"] == internacion.cama and i["id"] != id:
            raise HTTPException(status_code=400, detail="La cama ya esta ocupada por otra internacion.")
            
    encontrado = False
    for i in range(len(internaciones)):
        if internaciones[i]["id"] == id:
            internaciones[i] = convertir_dict(internacion)
            internaciones[i]["id"] = id
            encontrado = True
            break
    if not encontrado:
        raise HTTPException(status_code=404, detail="Internacion no encontrada")
        
    guardar_datos(ARCH_INTERNACIONES, internaciones)
    return internacion

# Eliminar una internacion
@app.delete("/internaciones/{id}")
def eliminar_internacion(id: int, request: Request):
    validar_token(request)
    datos = cargar_datos(ARCH_INTERNACIONES)
    encontrado = False
    for i in range(len(datos)):
        if datos[i]["id"] == id:
            datos.pop(i)
            encontrado = True
            break
    if not encontrado:
        raise HTTPException(status_code=404, detail="Internacion no encontrada")
    guardar_datos(ARCH_INTERNACIONES, datos)
    return {"mensaje": "Internacion eliminada"}

