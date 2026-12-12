# ConvergeX

[![Versión 0.4.0](https://img.shields.io/badge/versión-0.4.0-7aa2f7)](frontend/package.json)
[![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-3776AB)](backend/requirements.txt)
[![Licencia MIT](https://img.shields.io/badge/licencia-MIT-9ece6a)](LICENSE)

**Laboratorio interactivo de métodos numéricos para estudiantes y docentes de matemáticas.** ConvergeX permite explorar cómo se aproxima una raíz, cómo se interpola un conjunto de puntos y cómo se mide el error. El objetivo académico es comparar procedimientos y entender sus resultados mediante ejemplos editables, tablas de cálculo y gráficas.

[Instalación](#descarga-e-instalación-local) · [Métodos](#métodos-disponibles) · [Galería](#galería) · [API](#api) · [Pruebas](#pruebas-y-compilación) · [Despliegue](#despliegue-en-render)

![Bisección con el intervalo inicial, el marcador de la raíz y el historial de iteraciones](docs/screenshots/biseccion.webp)

## Características

- Ejemplos precargados en los métodos que ofrecen **Restaurar ejemplo**, con parámetros editables.
- Gráficas interactivas para examinar curvas, puntos y aproximaciones. Los controles permiten ampliar, desplazar y restaurar la vista.
- Tablas de iteraciones, resultados y medidas de error según el método seleccionado.
- Interfaz web en español con tema Tokyo Night. El lanzador local inicia la aplicación desde una sola terminal.

## Métodos disponibles

| Método | Qué permite estudiar |
| --- | --- |
| **Bisección** | Encontrar una raíz reduciendo un intervalo con cambio de signo. Muestra los pasos y la cota del error. |
| **Newton-Raphson** | Aproximar una raíz desde un valor inicial mediante la pendiente de la función en cada iteración. |
| **Secante** | Aproximar una raíz desde dos valores iniciales mediante rectas secantes. |
| **Interpolación de Newton** | Construir y evaluar un polinomio mediante una tabla de diferencias divididas. |
| **Interpolación de Lagrange** | Construir y evaluar un polinomio interpolante mediante polinomios base. |
| **Series de Taylor** | Aproximar una función alrededor de un punto y comparar el valor exacto, el error y su cota. |
| **Ajuste de curvas** | Ajustar modelos lineales o exponenciales a datos y examinar sus predicciones, residuos y métricas de ajuste. |
| **Teoría del error** | Calcular errores verdaderos y aproximados entre iteraciones, o una cota para el punto medio de bisección cuando se cumplen sus condiciones. Muestra la fórmula y la sustitución. |

## Descarga e instalación local

1. Abre el [repositorio de ConvergeX](https://github.com/yonier-dev/ConvergeX), selecciona **main** y pulsa **Code → Download ZIP**. Extrae el archivo y abre la carpeta que contiene `run.py`. [Guía de GitHub para descargar archivos](https://docs.github.com/es/repositories/working-with-files/using-files/downloading-files-from-github)
2. Instala **Python 3.11 o posterior** con `venv` y `pip`, y **Node.js con npm**. El proyecto admite Node.js 20 desde 20.19, o 22.12 en adelante. Para una instalación nueva, elige una versión LTS compatible. [Descargar Python](https://www.python.org/downloads/) · [Descargar Node.js](https://nodejs.org/en/download)
3. Abre una terminal en la carpeta de `run.py`. En Windows puedes escribir `cmd` en la barra de direcciones del Explorador y pulsar **Intro**. En Linux o macOS puedes abrir la terminal, escribir `cd ` con un espacio al final, arrastrar la carpeta a la ventana y pulsar **Intro**.
4. Ejecuta los comandos de tu sistema. Estos instalan las dependencias dentro de la carpeta del proyecto.

   **Linux y macOS**
   ```sh
   python3 -m venv backend/.venv
   backend/.venv/bin/python -m pip install -r backend/requirements.txt
   npm --prefix frontend ci
   ```

   **Windows (Símbolo del sistema)**
   ```bat
   py -3 -m venv backend\.venv
   backend\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt
   npm --prefix frontend ci
   ```

   Si en Windows `py -3 --version` falla pero `python --version` indica una versión compatible, usa `python` en lugar de `py -3`.

La instalación y el arranque se probaron en **Arch Linux** con Python 3.14.10 y Node.js 26.15.0. El lanzador contempla Windows y macOS. Las instrucciones para esos sistemas se contrastaron con el código y quedan por probar en sus respectivos entornos.

### Uso cotidiano

Desde la misma carpeta, ejecuta `python3 run.py` en Linux o macOS, o `py -3 run.py` en Windows. Mantén la terminal abierta. Si el navegador no se abre automáticamente, visita [http://127.0.0.1:5173/](http://127.0.0.1:5173/). Pulsa **Ctrl+C** en la terminal para detener la aplicación. Para volver otro día basta con repetir el comando de inicio.

Como primer ejercicio, abre **Bisección**, elige el ejemplo cúbico y pulsa **Calcular raíz**. Con el intervalo `[1, 2]` y tolerancia `0.0001`, la raíz aproximada es `1.52142` tras 14 iteraciones. En la gráfica puedes consultar las coordenadas y en la tabla puedes seguir el intervalo de cada paso.

<details>
<summary>Problemas frecuentes</summary>

| Si ocurre esto | Qué hacer |
| --- | --- |
| La terminal no reconoce Python o Node.js | Abre una terminal nueva. Comprueba `python3 --version` en Linux o macOS, o `py -3 --version` en Windows. Comprueba también `node --version` y `npm --version`. |
| El lanzador indica que faltan dependencias | Desde la carpeta de `run.py`, vuelve a ejecutar los comandos de instalación de tu sistema. |
| El puerto 8000 o 5173 está ocupado | Si dejaste ConvergeX abierto, usa esa instancia o detén el lanzador anterior con **Ctrl+C** antes de volver a iniciarlo. |
| La página no abre | Espera el mensaje de disponibilidad y verifica la dirección `http://127.0.0.1:5173/`. Si el navegador no se inicia solo, abre esa dirección manualmente. Puedes añadir `--no-browser` al comando para abrirla siempre a mano. |

</details>

## Galería

![Taylor con el polinomio aproximado, el error y las sumas parciales](docs/screenshots/taylor.webp)

<details>
<summary>Ver las demás pantallas</summary>

| Vista | Vista |
| --- | --- |
| **Página principal** [![Página inicial de ConvergeX](docs/screenshots/principal.webp)](docs/screenshots/principal.webp) | **Newton-Raphson** [![Gráfica y resultado de Newton-Raphson](docs/screenshots/newton-raphson.webp)](docs/screenshots/newton-raphson.webp) |
| **Secante** [![Gráfica y resultado de la secante](docs/screenshots/secante.webp)](docs/screenshots/secante.webp) | **Interpolación de Newton** [![Polinomio y tabla de diferencias divididas](docs/screenshots/newton.webp)](docs/screenshots/newton.webp) |
| **Interpolación de Lagrange** [![Polinomio y gráfica de Lagrange](docs/screenshots/lagrange.webp)](docs/screenshots/lagrange.webp) | **Ajuste de curvas** [![Ajuste exponencial a partir de datos](docs/screenshots/ajuste-curvas.webp)](docs/screenshots/ajuste-curvas.webp) |
| **Teoría del error** [![Fórmula, sustitución y resultado del error porcentual](docs/screenshots/teoria-error.webp)](docs/screenshots/teoria-error.webp) | |

Las capturas se tomaron en Brave a 1920 × 1080. La página principal muestra el estado inicial de bisección. Las demás muestran cálculos ejecutados en la aplicación.

</details>

## Arquitectura

```mermaid
flowchart LR
    L["run.py"] --> V["Vite · puerto 5173"]
    L --> A["FastAPI / Uvicorn · puerto 8000"]
    N["Navegador · HTML, CSS, JavaScript y Plotly.js"] -->|"Páginas y peticiones /api"| V
    V -->|"Proxy local /api · JSON"| A
    A --> M["Métodos numéricos en Python"]
```

**Python, FastAPI y Pydantic** ejecutan los métodos y validan los datos. **Uvicorn** ejecuta el servidor de la API. **HTML, CSS y JavaScript** presentan la interfaz. **Vite** sirve las páginas en desarrollo y las compila para publicación. **Plotly.js Basic** dibuja las gráficas y **pytest** verifica los métodos y las respuestas de la API.

```text
ConvergeX/
├── run.py                     # Lanzador local
├── backend/
│   ├── app/
│   │   ├── methods/           # Algoritmos y catálogo de funciones
│   │   ├── routes/            # Endpoints HTTP
│   │   ├── utils/             # Evaluación restringida de expresiones
│   │   ├── main.py            # Aplicación FastAPI
│   │   └── schemas.py         # Contratos de datos
│   ├── tests/
│   └── requirements.txt
├── frontend/
│   ├── *.html                 # Una página por herramienta
│   ├── src/                   # Estilos, formularios y gráficas
│   ├── package-lock.json
│   └── vite.config.js
└── docs/screenshots/
```

## API

Con la aplicación en ejecución, consulta [Swagger UI](http://127.0.0.1:8000/docs) o el [contrato OpenAPI](http://127.0.0.1:8000/openapi.json).

| Método | Endpoint | Finalidad |
| --- | --- | --- |
| GET | `/api/health` | Estado del servidor |
| GET | `/api/functions` | Catálogo de funciones |
| POST | `/api/functions/sample` | Muestreo para las gráficas |
| POST | `/api/methods/bisection` | Raíz por bisección e historial |
| POST | `/api/methods/newton-raphson` | Raíz por Newton-Raphson e historial |
| POST | `/api/methods/secant` | Raíz por secante e historial |
| POST | `/api/interpolation/divided-differences` | Tabla de Newton y evaluación del polinomio |
| POST | `/api/interpolation/lagrange` | Bases de Lagrange y evaluación del polinomio |
| GET | `/api/methods/taylor/functions` | Familias y ejemplos de Taylor |
| POST | `/api/methods/taylor` | Aproximación, errores, cota y curvas |
| POST | `/api/methods/curve-fitting` | Ajuste, métricas y predicción |
| POST | `/api/errors/calculate` | Fórmula, sustitución y resultado del error |

## Pruebas y compilación

Tras instalar las dependencias, ejecuta desde la raíz del proyecto:

**Linux y macOS**
```sh
(cd backend && .venv/bin/python -m pytest)
node --test frontend/tests/api.test.js
npm --prefix frontend run build
```

**Windows (Símbolo del sistema)**
```bat
cd backend
.venv\Scripts\python.exe -m pytest
cd ..
node --test frontend/tests/api.test.js
npm --prefix frontend run build
```

Vite genera las ocho páginas y sus recursos en `frontend/dist/`.

## Despliegue en Render

ConvergeX está preparado para un **único servicio web Docker**. El [Dockerfile](Dockerfile) compila las ocho páginas con Vite y copia el resultado a la imagen de Python. FastAPI sirve las páginas y sus recursos después de registrar las rutas de la API. El navegador usa rutas relativas a `/api` en el mismo dominio, sin configuración adicional de CORS. [Docker en Render](https://render.com/docs/docker)

### Publicar desde el panel

1. Cuando decidas publicar, sube estos archivos a la rama de GitHub que desplegarás. Debe incluir `render.yaml`, `Dockerfile`, `backend/` y `frontend/`.
2. Abre el [panel de Render](https://dashboard.render.com/) y elige **New → Blueprint**. Conecta GitHub si hace falta y pulsa **Connect** junto a **ConvergeX**.
3. Indica un nombre para el Blueprint, selecciona la rama que contiene los cambios y deja `render.yaml` como **Blueprint Path**. Revisa la vista previa y confirma **Deploy Blueprint**. Debe aparecer un solo servicio **Web Service**, con runtime **Docker**, plan **Free** y comprobación de estado `/api/health`. [Guía de Blueprints](https://render.com/docs/infrastructure-as-code)
4. Abre el servicio creado y espera a que el despliegue figure como **Live**. Usa la URL que muestra Render. Comprueba la página principal, añade `/api/health` a esa misma URL para verificar que devuelve `{"status":"ok"}` y realiza un cálculo desde el navegador.

Si prefieres crear el servicio manualmente, elige **New → Web Service**, conecta el repositorio y selecciona la rama publicada. Usa **Docker** como lenguaje, **Free** como plan, la raíz del repositorio como directorio y `./Dockerfile` como ruta del Dockerfile. En **Advanced**, deja vacío **Docker Command** e indica `/api/health` en **Health Check Path**. Elige una de las dos formas de creación para evitar un servicio duplicado. [Configuración de Web Services](https://render.com/docs/web-services) · [Comprobaciones de estado](https://render.com/docs/health-checks)

Render proporciona `PORT` y el contenedor inicia Uvicorn en `0.0.0.0` usando ese valor. `CONVERGEX_STATIC_DIR` ya está definido en el Dockerfile. El servicio puede crearse con los valores del Blueprint, sin introducir variables de entorno en el panel.

### Arranque en frío y plan gratuito

Render suspende servicios gratuitos tras 15 minutos sin tráfico y su reactivación suele tardar alrededor de un minuto. La primera visita puede mostrar la pantalla de espera de Render antes de que se cargue ConvergeX. Si la aplicación ya está abierta, los catálogos reintentan respuestas transitorias dentro de un presupuesto de 90 segundos. Los cálculos esperan dentro del mismo límite y, si fallan, piden volver a intentarlo. El plan gratuito asigna 750 horas de instancia mensuales por espacio de trabajo y aplica cuotas de compilación y transferencia. [Límites del plan gratuito](https://render.com/docs/free)

### Simular producción en Arch Linux

Con las dependencias instaladas y desde la raíz del repositorio, compila la interfaz y arranca solo Uvicorn:

```sh
npm --prefix frontend run build
(
  export CONVERGEX_STATIC_DIR="$PWD/frontend/dist" PORT=10000
  cd backend
  .venv/bin/python -m uvicorn app.main:app --host 127.0.0.1 --port "$PORT"
)
```

Abre [http://127.0.0.1:10000/](http://127.0.0.1:10000/). Aquí FastAPI sirve tanto la interfaz compilada como `/api`. Cierra con **Ctrl+C**. Para el desarrollo habitual, sigue usando `python3 run.py`. El lanzador local sigue usando Vite y FastAPI en sus puertos de desarrollo.

## Equipo y licencia

Proyecto universitario de métodos numéricos. El historial identifica a **Yonier Vega**, **Andros-Q**, **Carp-Mesa** y **Carlos Humberto Gutierrez Mejia** como colaboradores, con los nombres y alias registrados en el repositorio.

Publicado bajo la [licencia MIT](LICENSE).
