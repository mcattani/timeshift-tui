from dataclasses import dataclass
import signal
import subprocess
from shutil import which

@dataclass
class Snapshot:
    """Representa una snapshot de Timeshift.

    Attributes:
        numero: Número del snapshot.
        nombre: Nombre del snapshot.
        etiqueta: Etiqueta asociada al snapshot.
        descripcion: Descripción del snapshot.
    """

    numero: int
    nombre: str
    etiqueta: str
    descripcion: str
    
@dataclass
class Almacenamiento:
    """Representa almacenamiento disponible para Timeshift en el sistema.

    Attributes:
        espacio_total: Espacio total en bytes.
        espacio_utilizado: Espacio utilizado en bytes.
        espacio_disponible: Espacio disponible en bytes.
        porcentaje_utilizado: Porcentaje de espacio utilizado.
        porcentaje_disponible: Porcentaje de espacio disponible.
    """

    espacio_total: int
    espacio_utilizado: int
    espacio_disponible: int
    porcentaje_utilizado: float
    porcentaje_disponible: float

def listar_snapshots() -> list[Snapshot]:
    """Lista los snapshots del sistema.
    Returns:
        Los snapshots encontrados o una lista vacía si no hay snapshots.
    """
    resultado: subprocess.CompletedProcess[str] = ejecutar_comando(
        ["sudo", "timeshift", "--list"]
    )

    snapshots: list[Snapshot] = []

    # Dividimos la salida en líneas.
    lineas: list[str] = resultado.stdout.splitlines() if resultado.stdout else []

    # Recorremos las líneas.
    for linea in lineas:
        if "No snapshots found" in linea:
            return []

        # Dividimos la línea en un máximo de 5 elementos.
        elementos: list[str] = linea.split(maxsplit=4)

        # Verificamos si la línea contiene un número y el símbolo ">".
        if len(elementos) >= 2 and elementos[0].isdigit() and elementos[1] == ">":
            # Guardamos los datos parseados en la lista de objetos Snapshot.
            snapshots.append(
                Snapshot(
                    numero=int(elementos[0]),
                    nombre=elementos[2],
                    etiqueta=elementos[3],
                    descripcion=elementos[4] if len(elementos) > 4 else "",
                )
            )

    return snapshots

def comprobar_timeshift() -> bool:
    """Comprueba si el ejecutable ``timeshift`` está disponible en el sistema.
    Returns:
        ``True`` si está disponible; ``False`` en caso contrario.
    """
    return which("timeshift") is not None

def ejecutar_comando(argumentos: list[str], mostrar_salida: bool = False) -> subprocess.CompletedProcess[str]:
    """Ejecuta un comando y devuelve el resultado del proceso.
    Args:
        argumentos: Comando y argumentos que se ejecutarán.
        mostrar_salida: Si es True, muestra stdout y stderr directamente
            en la terminal en lugar de capturarlos.
    Returns:
        Resultado del proceso, incluido el código de salida. Cuando
        ``mostrar_salida`` es False, incluye ``stdout`` y ``stderr``.
        Cuando es True, ambos serán None. 
    Raises:
        KeyboardInterrupt: Si el proceso fue interrumpido mediante Ctrl+C.
    """

    resultado: subprocess.CompletedProcess[str] = subprocess.run(
        argumentos,
        capture_output=not mostrar_salida,
        text=True,
        check=False,
    )

    # Comprobamos si el proceso fue interrumpido por Ctrl+C
    if resultado.returncode == -signal.SIGINT:
        raise KeyboardInterrupt

    return resultado

def obtener_version_timeshift() -> str | None:
    """Obtiene la versión instalada de Timeshift, si está disponible.
    Returns:
        Versión si Timeshift si está instalado y el comando termina
        correctamente; ``None`` en caso contrario.
    """
    if comprobar_timeshift():
        resultado: subprocess.CompletedProcess[str] = ejecutar_comando(
            ["timeshift", "--version"]
        )
        if resultado.returncode == 0:
            return resultado.stdout.strip()

    return None

def crear_snapshot(descripcion: str) -> None:
    """Crea una snapshot en el sistema.
    Args:
        descripcion: Descripción asociada a la snapshot.
    Raises:
        RuntimeError: Si Timeshift no puede crear el snapshot.
    """
    resultado: subprocess.CompletedProcess[str] = ejecutar_comando(
        ["sudo", "timeshift", "--create", "--comments", descripcion, "--tags", "O"],
        mostrar_salida=True,
    )

    if resultado.returncode != 0:
        raise RuntimeError(
            "Timeshift no pudo crear el snapshot. "
            f"Código de salida: {resultado.returncode}"
        )

def eliminar_snapshot(nombre: str) -> bool:
    """Elimina una snapshot del sistema.
    Args:
        nombre: Nombre interno del snapshot que se desea eliminar.
    Returns:
        True si la eliminación fue exitosa, False en caso contrario.
    """

    # Ejecutamos el comando de eliminación mostrando la salida en terminal
    resultado: subprocess.CompletedProcess[str] = ejecutar_comando(
        ["sudo", "timeshift", "--delete", "--snapshot", nombre],
        mostrar_salida=True,
    )

    # Comprobamos si la eliminación fue exitosa
    return resultado.returncode == 0

def restaurar_snapshot(nombre: str) -> None:
    """Restaura una snapshot mediante Timeshift.
    Args:
        nombre: Nombre del snapshot que se desea restaurar.
    """
    # Ejecutamos el comando de restauración interactivo
    ejecutar_comando(
        ["sudo", "timeshift", "--restore", "--snapshot", nombre],
        mostrar_salida=True,
    )

def obtener_almacenamiento(dispositivo: str) -> Almacenamiento | None:
    """Obtiene Información del almacenamiento en el dispositivo.
    Args:
        dispositivo: Dispositivo de almacenamiento utilizado por Timeshift.
    Returns:
        Objeto `Almacenamiento` con los datos obtenidos o None si ocurre un error.
    """
    
    # Obtenemos el punto de montaje
    resultado:subprocess.CompletedProcess[str] = ejecutar_comando(
        ["findmnt", "-S", dispositivo, "-n", "-o", "TARGET"])
    if resultado.returncode != 0 or not resultado.stdout:
        return None
    
    punto_montaje: str = resultado.stdout.strip()
    
    # Obtener información de almacenamiento
    resultado:subprocess.CompletedProcess[str] = ejecutar_comando(
        ["df", "-B1", "--output=size,used,avail,pcent", punto_montaje])
    if resultado.returncode != 0 or not resultado.stdout.strip():
        return None
    
    # Procesamos los datos obtenidos
    datos: list[str] = resultado.stdout.splitlines()[1].split()
    
    espacio_total: int = int(datos[0])
    espacio_utilizado: int = int(datos[1])
    espacio_disponible: int = int(datos[2])
    porcentaje_utilizado: float = float(datos[3].replace("%", ""))
    
    return Almacenamiento(
        espacio_total = espacio_total,
        espacio_utilizado = espacio_utilizado,
        espacio_disponible= espacio_disponible,
        porcentaje_utilizado= porcentaje_utilizado,
        porcentaje_disponible = 100.0 - porcentaje_utilizado
    )

def obtener_dispositivo() -> str | None:
    """Obtiene el dispositivo de almacenamiento configurado en Timeshift.
    Returns:
        Ruta del dispositivo o None si no se pudo obtener.
    """
    
    resultado: subprocess.CompletedProcess[str] = ejecutar_comando(
        ["sudo", "timeshift", "--list"]
    )
    if not resultado.stdout:
        return None

    for linea in resultado.stdout.splitlines():
        if linea.strip().startswith("Device"):
            return linea.split(":", maxsplit=1)[1].strip()

    return None

def consultar_almacenamiento() -> Almacenamiento | float | None:
    """Consulta el almacenamiento disponible para Timeshift.
    Returns:
        Almacenamiento si existen snapshots, float con los GB requeridos
        para la primera snapshot si no existen, o None si ocurre un error.
    """
    resultado: subprocess.CompletedProcess[str] = ejecutar_comando(
        ["sudo", "timeshift", "--list"]
    )
    if not resultado.stdout:
        return None

    lineas: list[str] = resultado.stdout.splitlines()

    # Comprobar si no hay snapshots
    for linea in lineas:
        if "No snapshots found" in linea:
            for linea in lineas:
                if "First snapshot requires:" in linea:
                    espacio: str = linea.split(":", maxsplit=1)[1].strip()
                    return float(espacio.split()[0])
            return None

    # Obtener el dispositivo
    dispositivo: str | None = None
    for linea in lineas:
        if linea.strip().startswith("Device"):
            dispositivo = linea.split(":", maxsplit=1)[1].strip()
            break

    if dispositivo is None:
        return None

    return obtener_almacenamiento(dispositivo)