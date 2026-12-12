# ConvergeX

[![Versión 0.4.0](https://img.shields.io/badge/versión-0.4.0-7aa2f7)](frontend/package.json)
[![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-3776AB)](backend/requirements.txt)
[![Licencia MIT](https://img.shields.io/badge/licencia-MIT-9ece6a)](LICENSE)

**Laboratorio interactivo de métodos numéricos para estudiantes y docentes de matemáticas.** ConvergeX permite explorar cómo se aproxima una raíz, cómo se interpola un conjunto de puntos y cómo se mide el error. El objetivo académico es comparar procedimientos y entender sus resultados mediante ejemplos editables, tablas de cálculo y gráficas.

[Instalación](#descarga-e-instalación-local) · [Métodos](#métodos-disponibles) · [Galería](#galería) · [API](#api) · [Pruebas](#pruebas-y-compilación) · [Despliegue](#propuesta-de-despliegue)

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
npm --prefix frontend run build
```

**Windows (Símbolo del sistema)**
```bat
cd backend
.venv\Scripts\python.exe -m pytest
cd ..
npm --prefix frontend run build
```

Vite genera las ocho páginas y sus recursos en `frontend/dist/`.

## Propuesta de despliegue

Para una demo pública de portafolio, la opción recomendada es **un servicio web de Render** que entregue las páginas compiladas y la API FastAPI bajo el mismo dominio. Así se mantienen las llamadas relativas a `/api` y la navegación entre páginas. El plan gratuito puede tardar alrededor de un minuto en reactivarse después de 15 minutos sin tráfico. [Servicios web de Render](https://render.com/docs/web-services) · [Límites del plan gratuito](https://render.com/docs/free)

<details>
<summary>Comparación de plataformas y cambios propuestos</summary>

| Plataforma | Viabilidad y límites |
| --- | --- |
| **GitHub Pages** | Alojamiento estático gratuito para repositorios públicos. FastAPI necesita otro alojamiento. Para un sitio bajo `/ConvergeX/`, hay que configurar `base` en Vite, adaptar los enlaces internos absolutos y apuntar la API a un dominio HTTPS externo. El sitio publicado admite hasta 1 GB. [GitHub Pages](https://docs.github.com/en/pages/getting-started-with-github-pages/what-is-github-pages) · [Límites](https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits) · [Guía de Vite](https://vite.dev/guide/static-deploy.html) |
| **Vercel** | Puede alojar el resultado de Vite y ejecutar FastAPI como función. La estructura actual requiere definir cómo se construyen ambas partes y cómo se enruta `/api/*`. Una opción es separar los proyectos y configurar una reescritura en `vercel.json`. Hobby es gratuito sujeto a sus condiciones y cuotas. Con Fluid Compute, Hobby admite hasta 300 s por función y el límite habitual del cuerpo de petición o respuesta es de 4.5 MB. [FastAPI](https://vercel.com/kb/guide/ship-a-fastapi-app-on-vercel) · [Hobby](https://vercel.com/docs/plans/hobby) · [Duración](https://vercel.com/docs/functions/configuring-functions/duration) · [Límites](https://vercel.com/docs/functions/limitations) |
| **Render** | FastAPI puede servir las ocho páginas desde un único Web Service. El plan gratuito asigna 750 horas de instancia mensuales por espacio de trabajo y tiene cuotas de transferencia y compilación. Tras suspenderse por inactividad, el arranque en frío puede superar los 10 s que hoy espera el cliente. [Límites del plan gratuito](https://render.com/docs/free) |
| **Railway** | Puede servir FastAPI y los archivos estáticos en un solo servicio, usando el puerto asignado y un dominio HTTPS. El plan Free está sujeto a un crédito mensual de uso y a sus límites de recursos. La red pública puede cerrar una petición tras cinco minutos sin transferencia. [FastAPI](https://railway.com/guides/fastapi) · [Planes](https://docs.railway.com/pricing/plans) · [Límites de red](https://docs.railway.com/networking/public-networking/specs-and-limits) |

El proxy de Vite existe durante el desarrollo. El build genera HTML, CSS y JavaScript, y las peticiones relativas a `/api` siguen necesitando un servidor. Si la interfaz y la API usan orígenes distintos, configura `VITE_API_BASE_URL` en el build, adapta `frontend/src/js/api.js` y permite el origen exacto de la interfaz mediante CORS en FastAPI. Una variable `VITE_*` se incorpora al código público y debe contener solo configuración pública. [Variables de entorno en Vite](https://vite.dev/guide/env-and-mode.html) · [CORS en FastAPI](https://fastapi.tiangolo.com/tutorial/cors/)

**Plan concreto para Render**

1. Crear un **`Dockerfile` multietapa** y un **`.dockerignore`**. La primera etapa usaría Node.js para ejecutar `npm ci` y `npm run build`. La segunda usaría Python 3.14, instalaría `backend/requirements.txt` y copiaría el backend y `frontend/dist/`. Excluir del contexto los entornos locales y las dependencias ya descargadas. [Docker en Render](https://render.com/docs/docker)
2. Modificar **`backend/app/main.py`** para montar los archivos compilados en `/` mediante `StaticFiles(html=True)`, después de registrar las rutas API. Activar el montaje mediante una variable como `CONVERGEX_STATIC_DIR`. Mantener Vite y `run.py` para el trabajo local.
3. Configurar un Web Service con rama `main`, comprobación de estado en `/api/health` y arranque desde `backend/` con `uvicorn app.main:app --host 0.0.0.0 --port "$PORT"`. Render proporciona `PORT`. La URL de la API y CORS no requieren configuración adicional al compartir origen.
4. Adaptar el manejo de espera del catálogo inicial en **`frontend/src/js/api.js`** para el arranque en frío y ofrecer un reintento si el servicio aún está iniciando. Probar las ocho páginas, sus enlaces directos y al menos un cálculo por método tanto en un arranque en frío como con la instancia activa.

Esta propuesta se basa en el código actual y en la documentación de las plataformas. El despliegue queda pendiente de implementación y pruebas.

</details>

## Equipo y licencia

Proyecto universitario de métodos numéricos. El historial identifica a **Yonier Vega**, **Andros-Q**, **Carp-Mesa** y **Carlos Humberto Gutierrez Mejia** como colaboradores, con los nombres y alias registrados en el repositorio.

Publicado bajo la [licencia MIT](LICENSE).
