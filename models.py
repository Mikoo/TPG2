import json
try:
    from pydantic import BaseModel
except ImportError:
    from pydantic.main import BaseModel

# Modelo para los pacientes
class Paciente(BaseModel):
    id: int
    dni: str
    nombre: str
    apellido: str
    enfermedad: str

# Modelo para los médicos
class Medico(BaseModel):
    id: int
    dni: str
    nombre: str
    especialidad: str

# Modelo para las internaciones
class Internacion(BaseModel):
    id: int
    paciente_id: int
    medico_id: int
    cama: str
    fecha_ingreso: str

# Función para leer el archivo JSON
def cargar_datos(archivo):
    try:
        with open(archivo, "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return []

# Función para escribir en el archivo JSON
def guardar_datos(archivo, datos):
    with open(archivo, "w", encoding="utf-8") as f:
        json.dump(datos, f, indent=4, ensure_ascii=False)

