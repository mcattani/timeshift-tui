[![Python](https://img.shields.io/badge/Python-3.13%2B-3776AB?logo=python&logoColor=white)](#requisitos)
[![Timeshift](https://img.shields.io/badge/Timeshift-snapshots-blue)](#requisitos)
[![Rich](https://img.shields.io/badge/Rich-15%2B-purple)](#requisitos)
[![uv](https://img.shields.io/badge/uv-gesti%C3%B3n%20del%20entorno-DE5FE9)](#instalaci%C3%B3n)
[![Licencia: GPL v3](https://img.shields.io/badge/Licencia-GPLv3-blue.svg)](LICENSE)

# Timeshift TUI

Interfaz de terminal para administrar snapshots de Timeshift desde un menú sencillo. Permite listar, crear, eliminar y restaurar snapshots del sistema.

## Características

- Lista los snapshots disponibles y muestra su número, nombre, etiqueta y descripción.
- Crea snapshots con un comentario personalizado.
- Elimina snapshots después de solicitar confirmación.
- Restaura snapshots con una advertencia antes de modificar el sistema.
- Muestra las versiones instaladas de la aplicación y de Timeshift.
- Al iniciar, muestra el uso y el espacio disponible en el dispositivo configurado para Timeshift; si todavía no hay snapshots, muestra el espacio requerido para la primera.

## Requisitos

- [Timeshift](https://github.com/linuxmint/timeshift) instalado y configurado.
- Python 3.13 o superior.
- [uv](https://docs.astral.sh/uv/) o `pip` para instalar el proyecto.
- Permisos para ejecutar Timeshift mediante `sudo`. Las operaciones administrativas pueden solicitar la contraseña.

## Instalación

### Con uv

Con [uv](https://docs.astral.sh/uv/) instalado, desde la raíz del repositorio ejecuta:

```bash
uv sync
```

`uv sync` crea el entorno virtual e instala las dependencias del proyecto.

### Con pip

Si no tienes `uv`, puedes instalar el proyecto con `pip` dentro de un entorno virtual. Desde la raíz del repositorio ejecuta:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install .
```

El entorno virtual mantiene las dependencias del proyecto separadas de las del sistema.

## Ejecución

Con `uv`, inicia la aplicación desde el directorio del proyecto:

```bash
uv run timeshift-tui
```

Si instalaste con `pip`, activa el entorno virtual y ejecuta:

```bash
timeshift-tui
```

El menú permite elegir entre:

| Opción | Acción |
| --- | --- |
| `1` | Listar snapshots |
| `2` | Crear un snapshot |
| `3` | Eliminar un snapshot |
| `4` | Restaurar un snapshot |
| `0` | Salir |

**La restauración modifica archivos del sistema y puede requerir reiniciar el equipo. La aplicación solicita confirmación y luego inicia el flujo interactivo de Timeshift (`sudo timeshift --restore --snapshot <nombre>`). No interrumpas el proceso mientras se está ejecutando!**

## Estructura del proyecto

```text
.
├── src/
│   └── timeshift_tui/
│       ├── __init__.py
│       ├── interfaz.py   # Interfaz de terminal con Rich
│       ├── main.py       # Menú y flujo principal
│       └── timeshift.py  # Operaciones y comandos de Timeshift
├── pyproject.toml        # Metadatos, dependencias y comando
├── uv.lock               # Dependencias bloqueadas
└── LICENSE               # Licencia GNU GPL v3
```

## Licencia

Este proyecto se distribuye bajo la licencia [GNU General Public License v3.0](LICENSE).

---

Desarrollado por [The Nerdy Apprentice](https://thenerdyapprentice.blogspot.com/).

[![Invítame un café en Cafecito](https://img.shields.io/badge/Cafecito-Soporte-orange?style=flat-square&logo=coffeescript&logoColor=white)](https://cafecito.app/thenerdyapprentice)