# ConvergeX

ConvergeX es un laboratorio de métodos numéricos que se abre en tu navegador. Está pensado para docentes y estudiantes de matemáticas que quieran encontrar raíces, interpolar datos o estudiar cómo cambia el error de una aproximación. Puedes introducir tus propios datos y seguir el cálculo con tablas y gráficas.

La versión actual es **0.4.0**. Puedes usarla sin instalar Git, sin abrir un editor de código y sin saber programar.

![Captura del ejemplo de bisección con la gráfica, el intervalo y las iteraciones](docs/convergex-v02.webp)

*La captura corresponde a una versión anterior y muestra cómo se presenta el resultado de bisección.*

## Funcionalidades

| Método | Para qué sirve |
| --- | --- |
| **Bisección** | Busca una raíz dividiendo un intervalo cuyos extremos tienen signos opuestos. |
| **Newton-Raphson** | Busca una raíz a partir de un valor inicial, usando la pendiente de la función en cada paso. |
| **Secante** | Busca una raíz a partir de dos valores iniciales, usando la recta que pasa por dos puntos de la función. |
| **Interpolación de Newton** | Construye, mediante diferencias divididas, un polinomio que pasa por los puntos dados y permite evaluarlo en otro valor. |
| **Interpolación de Lagrange** | Construye un polinomio que pasa por los puntos dados mediante una suma de polinomios base. |
| **Series de Taylor** | Aproxima una función cerca de un punto y compara el resultado con el valor de la función. |
| **Ajuste de curvas lineal y exponencial** | Encuentra una recta o una curva exponencial que represente la tendencia de un conjunto de datos. |
| **Teoría del error** | Calcula errores absolutos, relativos, porcentuales y entre iteraciones. También calcula una cota para el punto medio de bisección cuando se cumplen sus condiciones. Muestra la fórmula y la sustitución de valores. |

## Descargar el programa

1. Abre [ConvergeX en GitHub](https://github.com/yonier-dev/ConvergeX). Si aparece un selector de ramas, elige **main**.
2. Pulsa el botón verde **Code** y luego **Download ZIP**. [Guía de descarga de GitHub](https://docs.github.com/es/repositories/working-with-files/using-files/downloading-files-from-github)
3. Busca el archivo en **Descargas** y extráelo. Abre la carpeta extraída hasta que veas el archivo `run.py` y las carpetas `backend` y `frontend`. Usa esa carpeta en los pasos siguientes.

## Instalación por primera vez

Necesitas **Python** para hacer los cálculos y **Node.js** para iniciar la interfaz. **pip** y **npm** descargan las dependencias, que son las piezas que el programa necesita para funcionar. Necesitarás conexión a internet para descargarlas.

| Programa | Requisito | Qué elegir si vas a instalarlo |
| --- | --- | --- |
| Python | 3.11 como mínimo, con `venv` y `pip` | Python 3.14 es la serie usada en la comprobación en Arch Linux. |
| Node.js | 20.19 o posterior dentro de la serie 20, o 22.12 o posterior | Una versión LTS que cumpla el requisito y que incluya npm. |

La **terminal** es una ventana donde puedes escribir instrucciones. Copia una línea a la vez, pulsa **Intro** y espera a que termine antes de seguir. Si un comando muestra un error, consulta [Solución de problemas](#solución-de-problemas-frecuentes).

> La instalación y el arranque se probaron en **Arch Linux** con Python 3.14.10 y Node.js 26.15.0. El lanzador contempla Windows y macOS, y las instrucciones para esos sistemas se revisaron contra el código. Su ejecución no se probó en equipos con esos sistemas.

### Windows

1. Instala Python. Si el instalador ofrece **Add python.exe to PATH**, márcalo para que la terminal encuentre Python. [Descargar Python para Windows](https://www.python.org/downloads/windows/)
2. Descarga y ejecuta el instalador **Windows Installer (.msi)** de Node.js. Conserva la opción de instalar npm. [Descargar Node.js](https://nodejs.org/en/download)
3. En el **Explorador de archivos**, abre la carpeta extraída que contiene `run.py`. Haz clic en la barra de direcciones, escribe `cmd` y pulsa **Intro**. Se abrirá el **Símbolo del sistema** dentro de esa carpeta.
4. Comprueba que los programas estén disponibles.

   ```bat
   py -3 --version
   node --version
   npm --version
   ```

   Si `py -3` falla pero `python --version` muestra una versión compatible, usa `python` en lugar de `py -3` en esta guía.
5. Instala las dependencias.

   ```bat
   py -3 -m venv backend\.venv
   backend\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt
   npm --prefix frontend ci
   ```

### Linux

1. Abre el gestor de paquetes de tu distribución e instala Python con soporte para `venv` y `pip`, y Node.js con npm. En Arch Linux puedes consultar los paquetes oficiales [python](https://archlinux.org/packages/core/x86_64/python/), [nodejs](https://archlinux.org/packages/extra/x86_64/nodejs/) y [npm](https://archlinux.org/packages/extra/any/npm/). Si el Node.js que ofrece tu distribución es demasiado antiguo, consulta las [opciones oficiales de Node.js para Linux](https://nodejs.org/en/download).
2. Abre la carpeta que contiene `run.py` en tu gestor de archivos y usa **Abrir en terminal** si está disponible. También puedes abrir la terminal, escribir `cd ` con un espacio al final, arrastrar la carpeta desde el gestor de archivos a la ventana de la terminal y pulsar **Intro**.
3. Comprueba las versiones.

   ```sh
   python3 --version
   node --version
   npm --version
   ```

4. Instala las dependencias.

   ```sh
   python3 -m venv backend/.venv
   backend/.venv/bin/python -m pip install -r backend/requirements.txt
   npm --prefix frontend ci
   ```

### macOS

1. Descarga el instalador **macOS installer** de Python y ábrelo. [Descargar Python para macOS](https://www.python.org/downloads/macos/)
2. Instala la versión LTS compatible de Node.js con el instalador **macOS Installer (.pkg)**. [Descargar Node.js](https://nodejs.org/en/download)
3. Abre **Terminal** desde Spotlight. Escribe `cd ` con un espacio al final, arrastra desde Finder la carpeta que contiene `run.py` a la ventana de Terminal y pulsa **Intro**.
4. Comprueba las versiones.

   ```sh
   python3 --version
   node --version
   npm --version
   ```

5. Instala las dependencias.

   ```sh
   python3 -m venv backend/.venv
   backend/.venv/bin/python -m pip install -r backend/requirements.txt
   npm --prefix frontend ci
   ```

## Cómo ejecutar ConvergeX

1. Abre una terminal en la carpeta que contiene `run.py`, igual que en la instalación.
2. Ejecuta el comando para tu sistema.

   **Windows**
   ```bat
   py -3 run.py
   ```

   **Linux y macOS**
   ```sh
   python3 run.py
   ```

3. Cuando la terminal indique que ConvergeX está disponible, abre [http://127.0.0.1:5173/](http://127.0.0.1:5173/) si el navegador no se abre solo. Esa dirección corresponde a la aplicación en tu propio equipo. Mantén la terminal abierta mientras la usas.
4. Para detener la aplicación, vuelve a la terminal y pulsa **Ctrl+C**. Para usarla otro día, repite únicamente los pasos de esta sección en la misma carpeta.

## Cómo utilizar la aplicación

1. **Elige un método** en el menú lateral. Para empezar, prueba **Bisección**.
2. **Carga un ejemplo** con **Restaurar ejemplo** cuando esté disponible, o escribe tus propios datos. En bisección puedes usar la función cúbica con intervalo `[1, 2]` y tolerancia `0.0001`. En **Teoría del error**, elige **Error absoluto verdadero** e ingresa un valor verdadero de `10` y una aproximación de `9`.
3. **Realiza el cálculo** con el botón del formulario. El ejemplo de bisección obtiene una raíz cercana a `1.52142` en 14 iteraciones. El ejemplo de error absoluto muestra `|10 − 9| = 1`.
4. **Lee el resultado y la tabla.** Si aparece una tabla de iteraciones, cada fila muestra un paso del cálculo. Si la aplicación indica que el método no convergió, la última aproximación corresponde al último paso alcanzado.
5. **Explora la gráfica** cuando esté disponible. Pasa el puntero sobre la curva para consultar valores. Usa **Zoom** o **Mover** y arrastra sobre la gráfica. Pulsa **Restaurar vista** para volver a la escala inicial.

## Solución de problemas frecuentes

| Problema | Qué hacer |
| --- | --- |
| Python no se reconoce | Cierra y vuelve a abrir la terminal después de instalarlo. En Windows, prueba `py -3 --version` o `python --version`. En Linux y macOS, usa `python3 --version`. |
| Node.js o npm no se reconocen | Abre una terminal nueva y prueba `node --version` y `npm --version`. Si falla alguno, revisa la instalación de Node.js y npm. En Arch Linux, npm es un paquete aparte. |
| Faltan dependencias | Comprueba que estás en la carpeta que contiene `run.py`. Repite los comandos de instalación de dependencias de tu sistema con conexión a internet. |
| Aparece «El puerto 8000 o 5173 ya está en uso» | Si ConvergeX ya está abierto en otra terminal, vuelve a esa ventana. Puedes usar la instancia que ya está funcionando o detenerla con **Ctrl+C** antes de volver a iniciar. Si el puerto pertenece a otro programa, cierra ese programa solo si sabes cuál es y puedes detenerlo. |
| La página no abre | Espera el mensaje de disponibilidad, mantén la terminal abierta y comprueba que la dirección sea [http://127.0.0.1:5173/](http://127.0.0.1:5173/). Si la terminal mostró un error, revisa la primera línea que lo describe. |
| El navegador no se abre automáticamente | Abre tu navegador habitual y pega [http://127.0.0.1:5173/](http://127.0.0.1:5173/) en la barra de direcciones. Si prefieres abrirlo siempre a mano, añade `--no-browser` al comando de inicio. |

## Información del proyecto

ConvergeX nació como un proyecto universitario de métodos numéricos. Las contribuciones están registradas bajo los nombres **Yonier Vega**, **Andros-Q**, **Carp-Mesa** y **Carlos Humberto Gutierrez Mejia**. Se conservan los nombres y alias tal como aparecen en el historial.

Python y FastAPI realizan los cálculos. La interfaz usa HTML, CSS y JavaScript, con Vite para iniciarla y Plotly.js para las gráficas.

| Archivo o carpeta | Contenido |
| --- | --- |
| `run.py` | Inicia la aplicación. |
| `backend/` | Contiene los cálculos y sus pruebas. |
| `frontend/` | Contiene las páginas y las gráficas. |
| `docs/` | Contiene las capturas del proyecto. |

El código se publica con [licencia MIT](LICENSE).
