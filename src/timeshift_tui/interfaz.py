from datetime import datetime

from rich import box
from rich.console import Console, Group
from rich.panel import Panel
from rich.prompt import Confirm, IntPrompt, Prompt
from rich.table import Table
from rich.progress import Progress, BarColumn, TextColumn
from rich.text import Text

from timeshift_tui.timeshift import Snapshot, Almacenamiento

console = Console()

def mostrar_snapshots(snapshots: list[Snapshot]) -> None:
    """Muestra los snapshots en una tabla usando Rich.
    Args:
        snapshots: Snapshots que se mostrarán.
    """
    # Si no hay snapshots, mostramos un mensaje y salimos de la función
    if not snapshots:
        console.print("[yellow]No se encontraron snapshots.[/yellow]")
        return
    
    # Creamos la tabla con los estilos y configuraciones
    tabla: Table = Table(
        title="Snapshots",
        style="dim",
        box=box.ROUNDED,
        header_style="bold cyan",
        border_style="bright_blue",
    )
    
    # Agregamos las columnas a la tabla
    tabla.add_column("N.º", justify="right", style="cyan", no_wrap=True)
    tabla.add_column("Nombre", style="white", no_wrap=True)
    tabla.add_column("Etiqueta", justify="center", style="magenta")
    tabla.add_column("Descripción", style="white")
        
    # Agregamos las filas a la tabla con los datos de los snapshots
    for snapshot in snapshots:
        tabla.add_row(
            str(snapshot.numero),
            snapshot.nombre,
            snapshot.etiqueta,
            snapshot.descripcion
        )
    
    console.print(tabla)  # Mostramos la tabla en la consola

def mostrar_versiones(version_app: str, version_timeshift: str | None) -> None:
    """Muestra en un panel las versiones de la aplicación y de Timeshift.
    Args:
        version_app: Versión de la aplicación.
        version_timeshift: Versión de Timeshift o ``None`` si no está disponible.
    """
    version_ts: str | None = (
        version_timeshift if version_timeshift is not None else "No disponible"
    )

    panel: Panel = Panel(
        f"Versión TUI: {version_app}\n"
        f"{version_ts}",
        title="Timeshift TUI",
        box=box.ROUNDED,
        padding=(1, 2),
        border_style="bright_blue",
        expand=False,
    )

    console.print(panel)

def mostrar_error(mensaje_error: str) -> None:
    """Muestra un mensaje de error con formato.
    Args:
        mensaje_error: Texto que describe el error.
    """
    console.print(f"[bold red]Error: {mensaje_error}[/bold red]")

def mostrar_menu() -> int:
    """Muestra el menú principal
    Returns:
        int: la opción elegida
    """
    # Definimos los elementos del menú
    menu_opciones: str = (
        "[bold cyan]1.[/bold cyan] Listar snapshots\n"
        "[bold cyan]2.[/bold cyan] Crear snapshot\n"
        "[bold cyan]3.[/bold cyan] Eliminar snapshot\n"
        "[bold cyan]4.[/bold cyan] Restaurar snapshot\n"
        "[bold yellow]0. Salir[/bold yellow]"
    )

    # Creamos el panel que contendrá el manú
    panel: Panel = Panel(
        menu_opciones,
        title="[bold bright_blue]Menú principal[/bold bright_blue]",
        box=box.ROUNDED,
        padding=(1, 2),
        border_style="bright_blue",
        expand=False,
    )

    console.print(panel)

    # Utilizamos 'prompt' solicitar al usuario la opción a elegir (prompt devuelve un str)
    opcion: str = Prompt.ask(
        "Seleccioná una opción",
        choices=["1", "2", "3", "4", "0"],
        console=console,
    )

    return int(opcion)

def solicitar_comentario() -> str:
    """Solicita al usuario un comentario para el nuevo snapshot.
    Si el usuario deja el campo vacío, se utiliza la fecha y hora actual
    como valor predeterminado.
    Returns:
        El comentario ingresado o la fecha y hora formateadas como
        ``DD-MM-YYYY HH:MM``.
    """
    # Obtenemos la fecha y hora actual (formateada "%d-%m-%Y %H:%M")
    fecha_formateada: str = datetime.now().strftime("%d-%m-%Y %H:%M")

    # Solicitamos al usuario que ingrese un comentario
    comentario: str = Prompt.ask(
        "Ingrese un comentario; deje vacío para usar la fecha actual.",
        default=fecha_formateada,
    )
    return comentario

def solicitar_numero_snapshot(mensaje: str = "Seleccione una Snapshot (#)") -> int:
    """Solicita al usuario el número del snapshot que desea operar.
    Args:
        mensaje: Texto del prompt a mostrar.
    Returns:
        El número del snapshot seleccionado.
    """

    # Solicitamos el número del snapshot
    numero_snapshot: int = IntPrompt.ask(mensaje)

    return numero_snapshot

def confirmar_accion(texto: str) -> bool:
    """Solicita confirmación al usuario con un texto personalizado.
    Args:
        texto: Mensaje de confirmación a mostrar.
    Returns:
        True si el usuario confirma la acción, False en caso contrario.
    """
    # Solicitamos confirmación al usuario
    confirmacion: bool = Confirm.ask(texto, default=False)

    return confirmacion

def mostrar_almacenamiento(resultado: Almacenamiento | float | None) -> None:
    """Muestra información del almacenamiento disponible para Timeshift."""

    # Si hay snapshots -> mostramos el espacio utilizado y disponible.
    if isinstance(resultado, Almacenamiento):

        # Determinamos el color de la barra según el porcentaje utilizado
        if resultado.porcentaje_utilizado < 70:
            color = "green"
        elif resultado.porcentaje_utilizado <= 85:
            color = "yellow"
        else:
            color = "bold red"

        # Creamos la barra de progreso
        progreso = Progress(
            TextColumn("Uso"),
            BarColumn(bar_width=40, complete_style=color),
            expand=True,
        )

        # Agregamos una tarea que representa el porcentaje de espacio utilizado.
        progreso.add_task(
        f"{resultado.porcentaje_utilizado:.0f}%",
        total=100,
        completed=round(resultado.porcentaje_utilizado),
        )

        # Convertimos el espacio disponible de bytes a GB
        espacio_disponible = resultado.espacio_disponible / 1_000_000_000

        # Creamos el texto con los porcentajes y el espacio disponible.
        informacion = Text()
        informacion.append(
            f"Utilizado: {resultado.porcentaje_utilizado:.0f}%"
        )
        informacion.append("    ")
        informacion.append(
            f"Disponible: {resultado.porcentaje_disponible:.0f}%\n"
        )
        informacion.append(
            f"{espacio_disponible:.1f}GB disponibles",
            style="bold",
        )

        # Agrupamos la barra y la información para mostrarlas en un mismo panel.
        contenido = Group(progreso, informacion)
        console.print(Panel(contenido, 
                            title="Almacenamiento",
                            width=50,))

    # Si no hay snapshots -> mostramos el espacio requerido para la tarea
    elif isinstance(resultado, float):

        # Creamos el texto informativo
        contenido = Text()
        contenido.append("Sin snapshots en el sistema.\n")
        contenido.append("Espacio requerido para la primera snapshot: ")
        contenido.append(f"{resultado:.1f}GB", style="bold")

        # Mostramos el panel.
        console.print(Panel(contenido, 
                            title="Almacenamiento",
                            width=70))

    # Si hay un error -> no se pudo obtener la información.
    else:
        mostrar_error("No se pudo obtener información del almacenamiento.")