from importlib.metadata import version

from rich.console import Console

from timeshift_tui.interfaz import (
    confirmar_accion,
    mostrar_error,
    mostrar_menu,
    mostrar_snapshots,
    mostrar_versiones,
    solicitar_comentario,
    solicitar_numero_snapshot,
    mostrar_almacenamiento
)
from timeshift_tui.timeshift import (
    Snapshot,
    crear_snapshot,
    eliminar_snapshot,
    listar_snapshots,
    obtener_version_timeshift,
    restaurar_snapshot,
    consultar_almacenamiento
)

console = Console()

def obtener_version_app() -> str:
    """Devuelve la versión instalada de la aplicación."""
    return version("timeshift-tui")

def main() -> None:
    # Obtenemos las versiones de la App y de Timeshift
    app_version: str = obtener_version_app()
    timeshift_version: str | None = obtener_version_timeshift()
    
    # Llamamos a la función para mostrar el panel con las versiones
    mostrar_versiones(app_version, timeshift_version)
    
    # Comprobamos que Timeshift está instalado
    if timeshift_version is None:
            mostrar_error("Timeshift no está instalado o no se pudo obtener su versión.")
            return
    
    try:
        while True:
            # Mostramos el estado del almacenamiento
            mostrar_almacenamiento(consultar_almacenamiento())
            
            # Mostramos el menu
            opcion_elegida: int = mostrar_menu()

            match opcion_elegida:
                # Salir
                case 0:
                    return
                
                # Listar Snapshots
                case 1:
                    try:
                        snapshots: list[Snapshot] = listar_snapshots()
                    except KeyboardInterrupt:
                        console.print(
                            "\n[yellow]Listado interrumpido. "
                            "Volviendo al menú principal.[/yellow]"
                        )
                        continue

                    # Si obtenemos una lista vacía [] (no ha snapshots)
                    if not snapshots:
                        console.print(
                            "[yellow]No hay snapshots en el sistema.[/yellow]"
                        )
                        continue

                    mostrar_snapshots(snapshots)

                # Crear Snapshot
                case 2:
                    try:
                        comentario: str = solicitar_comentario()
                        crear_snapshot(comentario)
                    except KeyboardInterrupt:
                        console.print(
                            "\n[yellow]Operación interrumpida. "
                            "Volviendo al menú principal.[/yellow]"
                        )
                        continue
                    except RuntimeError as error:
                        mostrar_error(str(error))
                        continue
                
                # Eliminar Snapshot
                case 3:
                    # Obtenemos los snapshots
                    try:
                        snapshots: list[Snapshot] = listar_snapshots()
                    except KeyboardInterrupt:
                        console.print(
                            "\n[yellow]Listado interrumpido. "
                            "Volviendo al menú principal.[/yellow]"
                        )
                        continue

                    # Comprobamos que haya snapshots
                    if not snapshots:
                        console.print(
                            "[yellow]No hay snapshots en el sistema.[/yellow]"
                        )
                        continue

                    # Mostramos la tabla
                    mostrar_snapshots(snapshots)

                    try:
                        # Solicitamos el número del snapshot
                        numero_snapshot: int = solicitar_numero_snapshot(
                            "¿Qué snapshot desea eliminar?"
                        )
                    except KeyboardInterrupt:
                        console.print(
                            "\n[yellow]Selección interrumpida. "
                            "Volviendo al menú principal.[/yellow]"
                        )
                        continue

                    # Buscamos el snapshot seleccionado
                    snapshot_encontrado: bool = False
                    for snapshot in snapshots:
                        if snapshot.numero == numero_snapshot:
                            snapshot_encontrado = True

                            # Solicitamos confirmación
                            try:
                                confirmacion_accion: bool = confirmar_accion(
                                    f"¿Está seguro de que desea eliminar el snapshot "
                                    f"[bold cyan]{snapshot.nombre}[/bold cyan]?"
                                )
                            except KeyboardInterrupt:
                                console.print(
                                    "\n[yellow]Confirmación interrumpida. "
                                    "Volviendo al menú principal.[/yellow]"
                                )
                                break

                            if not confirmacion_accion:
                                console.print(
                                    "[yellow]Operación cancelada "
                                    "por el usuario.[/yellow]"
                                )
                                break

                            # Ejecutamos la eliminación
                            try:
                                resultado: bool = eliminar_snapshot(snapshot.nombre)
                            except KeyboardInterrupt:
                                console.print(
                                    "\n[yellow]Eliminación interrumpida. "
                                    "Volviendo al menú principal.[/yellow]"
                                )
                                break

                            # Comprobamos el resultado
                            if resultado:
                                console.print(
                                    "[bold green]Snapshot eliminado "
                                    "correctamente.[/bold green]"
                                )
                            else:
                                console.print(
                                    "[bold red]Error al eliminar "
                                    "el snapshot.[/bold red]"
                                )
                            break

                    if not snapshot_encontrado:
                        console.print(
                            "[bold red]No se encontró el "
                            "snapshot seleccionado.[/bold red]"
                        )

                # Restaurar Snapshot
                case 4:
                    # Obtenemos los snapshots
                    try:
                        snapshots: list[Snapshot] = listar_snapshots()
                    except KeyboardInterrupt:
                        console.print(
                            "\n[yellow]Listado interrumpido. "
                            "Volviendo al menú principal.[/yellow]"
                        )
                        continue
                    except RuntimeError as error:
                        mostrar_error(str(error))
                        continue

                    # Comprobamos que haya snapshots
                    if not snapshots:
                        console.print(
                            "[yellow]No hay snapshots en el sistema.[/yellow]"
                        )
                        continue

                    # Mostramos la tabla
                    mostrar_snapshots(snapshots)

                    try:
                        # Solicitamos el número del snapshot
                        numero_snapshot: int = solicitar_numero_snapshot(
                            "¿Qué snapshot desea restaurar?"
                        )
                    except KeyboardInterrupt:
                        console.print(
                            "\n[yellow]Selección interrumpida. "
                            "Volviendo al menú principal.[/yellow]"
                        )
                        continue

                    # Buscamos el snapshot seleccionado
                    snapshot_encontrado: bool = False
                    for snapshot in snapshots:
                        if snapshot.numero == numero_snapshot:
                            snapshot_encontrado = True

                            # Solicitamos confirmación
                            try:
                                confirmacion_accion: bool = confirmar_accion(
                                    f"¿Está seguro de que desea restaurar el snapshot "
                                    f"[bold cyan]{snapshot.nombre}[/bold cyan]?\n"
                                    "[bold red]Esta operación "
                                    "modificará archivos del sistema. "
                                    "No interrumpa la restauración con Ctrl+C; "
                                    "puede dejar el sistema inestable.[/bold red]"
                                )
                            except KeyboardInterrupt:
                                console.print(
                                    "\n[yellow]Confirmación interrumpida. "
                                    "Volviendo al menú principal.[/yellow]"
                                )
                                break

                            if not confirmacion_accion:
                                console.print(
                                    "[yellow]Operación cancelada "
                                    "por el usuario.[/yellow]"
                                )
                                break

                            # Ejecutamos la restauración
                            restaurar_snapshot(snapshot.nombre)
                            break

                    if not snapshot_encontrado:
                        console.print(
                            "[bold red]No se encontró el "
                            "snapshot seleccionado.[/bold red]"
                        )

                case _:
                    console.print("[bold red]Opción no válida.[/bold red]")

    except KeyboardInterrupt:
        console.print(
            "\n[yellow]Operación interrumpida. "
            "Saliendo de la aplicación.[/yellow]"
        )

if __name__ == "__main__":
    main()