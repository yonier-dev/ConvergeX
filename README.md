# ConvergeX

Simulador interactivo de métodos numéricos construido en Python con **PyQt6**, orientado a explorar y comparar algoritmos de aproximación matemática como series de Taylor, búsqueda de raíces (bisección y Newton-Raphson) e interpolación.

## Estructura del proyecto

```text
ConvergeX/
├── LICENSE
├── README.md
├── requirements.txt
└── src/
    ├── main.py
    ├── methods/
    │   ├── bisection.py
    │   ├── interpolation.py
    │   ├── newton.py
    │   └── taylor.py
    └── ui/
        └── main_window.py
```

## Configuración del entorno virtual

El entorno virtual (`.venv/`) **no se sube al repositorio** para mantenerlo limpio y evitar conflictos entre sistemas operativos o versiones de paquetes. Cada desarrollador crea su propio entorno local e instala las dependencias desde `requirements.txt`.

### Linux (Bash / Zsh)

1. Crear el entorno virtual en la raíz del proyecto:
   ```bash
   python3 -m venv .venv
   ```

2. Activar el entorno virtual:
   ```bash
   source .venv/bin/activate
   ```

3. Instalar dependencias:
   ```bash
   pip install --upgrade pip
   pip install -r requirements.txt
   ```

4. Desactivar el entorno cuando termines:
   ```bash
   deactivate
   ```

### Windows (PowerShell)

1. Crear el entorno virtual en la raíz del proyecto:
   ```powershell
   python -m venv .venv
   ```

2. Activar el entorno virtual:
   ```powershell
   .venv\Scripts\Activate.ps1
   ```
   *(Si PowerShell bloquea la ejecución de scripts, puedes usar `cmd` con `.venv\Scripts\activate.bat` o habilitar scripts locales con `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser`.)*

3. Instalar dependencias:
   ```powershell
   python -m pip install --upgrade pip
   pip install -r requirements.txt
   ```

4. Desactivar el entorno cuando termines:
   ```powershell
   deactivate
   ```

## Ejecutar la aplicación

Con el entorno virtual activado:

* **Linux:**
  ```bash
  python3 src/main.py
  ```

* **Windows:**
  ```powershell
  python src\main.py
  ```