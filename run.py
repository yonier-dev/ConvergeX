"""Inicia y supervisa los dos servidores de desarrollo de ConvergeX."""

import argparse
import os
import shutil
import signal
import socket
import subprocess
import sys
import threading
import time
import webbrowser
from pathlib import Path
from urllib.request import ProxyHandler, build_opener

ROOT = Path(__file__).resolve().parent
HOST = "127.0.0.1"
API_PORT = 8000
WEB_PORT = 5173
URL = f"http://{HOST}:{WEB_PORT}/"
WINDOWS = os.name == "nt"
HTTP = build_opener(ProxyHandler({}))


def start_servers(processes):
    backend = ROOT / "backend"
    frontend = ROOT / "frontend"
    python = backend / (".venv/Scripts/python.exe" if WINDOWS else ".venv/bin/python")
    node = shutil.which("node")
    vite = frontend / "node_modules/vite/bin/vite.js"
    plotly = frontend / "node_modules/plotly.js-basic-dist-min/package.json"

    if not python.is_file() or subprocess.run(
        [str(python), "-c", "import fastapi, pydantic, uvicorn"],
        cwd=backend, capture_output=True,
    ).returncode:
        raise RuntimeError(
            "Falta el entorno de Python o una dependencia. Crea backend/.venv e instala "
            "backend/requirements.txt siguiendo el README."
        )
    if not node or not vite.is_file() or not plotly.is_file():
        raise RuntimeError("Instala Node.js y ejecuta npm ci en frontend/ siguiendo el README.")

    for port in (API_PORT, WEB_PORT):
        try:
            connection = socket.create_connection((HOST, port), timeout=0.4)
        except ConnectionRefusedError:
            continue
        except OSError as exc:
            raise RuntimeError(f"No se pudo comprobar el puerto {port}: {exc}") from exc
        else:
            connection.close()
            raise RuntimeError(f"El puerto {port} ya está en uso. Libéralo antes de iniciar ConvergeX.")

    options = {"creationflags": subprocess.CREATE_NEW_PROCESS_GROUP} if WINDOWS else {"start_new_session": True}
    commands = [
        ("FastAPI", [str(python), "-m", "uvicorn", "app.main:app", "--host", HOST, "--port", str(API_PORT)], backend),
        ("Vite", [node, str(vite)], frontend),
    ]
    for name, command, directory in commands:
        processes[name] = subprocess.Popen(
            command, cwd=directory, stdin=subprocess.DEVNULL, **options
        )


def check_processes(processes):
    for name, process in processes.items():
        code = process.poll()
        if code is not None:
            raise RuntimeError(f"{name} se detuvo (código {code}). Revisa los mensajes del servidor.")


def ready(url, expected):
    try:
        with HTTP.open(url, timeout=0.4) as response:
            return expected in response.read(32_768)
    except OSError:
        return False


def wait_for_servers(processes):
    deadline = time.monotonic() + 20
    while time.monotonic() < deadline:
        check_processes(processes)
        if (
            ready(f"http://{HOST}:{API_PORT}/api/health", b'"status":"ok"')
            and ready(URL, b"ConvergeX")
            and ready(URL + "api/health", b'"status":"ok"')
        ):
            check_processes(processes)
            return
        time.sleep(0.15)
    raise RuntimeError("FastAPI y Vite tardaron demasiado en responder. Revisa los mensajes del servidor.")


def signal_group(process, force=False):
    try:
        if not WINDOWS:
            os.killpg(process.pid, signal.SIGKILL if force else signal.SIGTERM)
        elif process.poll() is None:
            if force:
                subprocess.run(
                    ["taskkill", "/PID", str(process.pid), "/T", "/F"],
                    capture_output=True, timeout=4,
                )
                if process.poll() is None:
                    process.kill()
            else:
                process.send_signal(signal.CTRL_BREAK_EVENT)
    except (OSError, subprocess.TimeoutExpired):
        if WINDOWS and force and process.poll() is None:
            process.kill()


def stop_servers(processes):
    for process in processes.values():
        signal_group(process)
    deadline = time.monotonic() + 3
    for process in processes.values():
        try:
            process.wait(timeout=max(0, deadline - time.monotonic()))
        except subprocess.TimeoutExpired:
            pass
    for process in processes.values():
        signal_group(process, force=True)
        process.wait(timeout=5)


def open_browser():
    try:
        if webbrowser.open(URL):
            return
    except (OSError, webbrowser.Error):
        pass
    print(f"Abre la aplicación desde tu navegador en {URL}", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--no-browser", action="store_true", help="Inicia sin abrir el navegador.")
    args = parser.parse_args()
    processes = {}
    try:
        start_servers(processes)
        wait_for_servers(processes)
        print(f"ConvergeX disponible en {URL} (Ctrl+C para detener).", flush=True)
        if not args.no_browser:
            threading.Thread(target=open_browser, daemon=True).start()
        while True:
            check_processes(processes)
            time.sleep(0.25)
    except KeyboardInterrupt:
        print("\nCerrando ConvergeX…", flush=True)
        return 0
    except (RuntimeError, OSError) as exc:
        print(f"Error al ejecutar ConvergeX: {exc}", file=sys.stderr, flush=True)
        return 1
    finally:
        # Un segundo Ctrl+C no debe interrumpir la limpieza.
        signal.signal(signal.SIGINT, signal.SIG_IGN)
        stop_servers(processes)


if __name__ == "__main__":
    sys.exit(main())
