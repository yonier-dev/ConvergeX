# ConvergeX

Simulador universitario de métodos numéricos para estudiar algoritmos de aproximación matemática. ConvergeX V0.4 reúne métodos numéricos con gráficas interactivas y resultados detallados.

![ConvergeX V0.2 calculando una raíz cúbica con la gráfica, el intervalo inicial y la aproximación](docs/convergex-v02.webp)

[Captura de la gráfica y el resultado en móvil](docs/convergex-v02-movil.webp)

## Estado actual (V0.4)

- Incluye bisección, Newton-Raphson, secante, series de Taylor con cálculo de error, interpolación por Newton y Lagrange, y ajuste de curvas lineal y exponencial. El lanzador inicia FastAPI y Vite desde una terminal.
- El equipo está formado por cuatro estudiantes. Sus nombres quedan por completar.

La aplicación web continúa el prototipo de escritorio en PyQt6. El backend usa Python, FastAPI, Pydantic y Uvicorn. El frontend usa HTML5, CSS3, JavaScript con módulos ES, Vite y Plotly.js Basic. La interfaz usa `fetch()` para enviar y recibir JSON. Vite reenvía las solicitudes bajo `/api` a FastAPI.

## Instalación inicial

Necesitas Python 3.11 o posterior con `venv` y `pip`, y Node.js 22.12 o posterior con npm. Ejecuta los comandos en la raíz del repositorio recién clonado.

**Linux (Bash o Zsh)**

```sh
python3 -m venv backend/.venv
backend/.venv/bin/python -m pip install -r backend/requirements.txt
npm --prefix frontend ci
```

**Windows (PowerShell)**

```powershell
py -3 -m venv backend/.venv
.\backend\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt
npm.cmd --prefix frontend ci
```

Las versiones de Python están fijadas en `backend/requirements.txt`. El archivo `frontend/package-lock.json` permite reproducir la instalación de npm.

## Ejecución desde una terminal

```sh
python run.py
```

Si tu sistema usa el comando `python3`, ejecuta `python3 run.py`. En Windows con el lanzador de Python puedes ejecutar `py -3 run.py`. El script usa el intérprete dentro de `backend/.venv` y el Vite de `frontend/node_modules`. Localiza las carpetas a partir de la ruta de `run.py`, por lo que también puedes invocarlo desde otro directorio.

La aplicación abre en [http://127.0.0.1:5173/](http://127.0.0.1:5173/). Usa `python run.py --no-browser` para evitar que se abra automáticamente. El lanzador comprueba la API en el puerto **8000** y la comunicación a través de Vite en el **5173**. `Ctrl+C` detiene ambos servidores. Si uno falla, el lanzador detiene el otro y muestra el error.

### Arranque independiente para desarrollo

Desde la raíz, usa una terminal para cada proceso.

| Proceso | Linux | Windows (PowerShell) |
| --- | --- | --- |
| FastAPI | `cd backend` y luego `.venv/bin/python -m uvicorn app.main:app --host 127.0.0.1 --port 8000` | `cd backend` y luego `.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000` |
| Vite | `cd frontend` y luego `npm run dev` | `cd frontend` y luego `npm.cmd run dev` |

## Familias y ejemplos

| Familia | Fórmula general | Ejemplo e intervalo inicial | Raíz de referencia |
| --- | --- | --- | --- |
| Cuadrática | a·x² + b·x + c | x² − 4 en [0, 3] | 2 |
| Cúbica | a·x³ + b·x² + c·x + d | x³ − x − 2 en [1, 2] | 1.5213797068 |
| Exponencial | a·e^(b·x) + c | e^x − 3 en [0, 2] | 1.0986122887 |
| Logarítmica | a·ln(x) + b, con x > 0 | ln(x) − 1 en [0.5, 4] | 2.7182818285 |
| Trigonométrica | a·sin(b·x) + c, en radianes | sin(x) − 0.5 en [0, 1.5] | 0.5235987756 |

Al abrir ConvergeX se grafica el ejemplo cúbico. Selecciona otra familia para cargar sus coeficientes e intervalo. Edita los valores o usa **Restaurar ejemplo** para recuperar los de la familia activa. Pulsa **Calcular raíz** para ver el resultado y la tabla de iteraciones.

La gráfica sombrea el intervalo inicial y marca sus extremos sobre el eje horizontal. Al pasar el cursor por un extremo se muestra su evaluación, si está definida. El marcador de la aproximación se dibuja en `(x, f(x))`. El rombo verde indica convergencia y el rombo ámbar vacío indica la última aproximación cuando se alcanza un límite. Arrastra sobre la gráfica en modo **Zoom** o **Mover**, y pulsa **Restaurar vista** para recuperar la escala automática.

Python calcula 401 puntos de la curva en el intervalo y un margen visual. Plotly dibuja esos puntos con el paquete local de npm. Los valores fuera del dominio o del rango numérico se envían como `null` y la curva deja un hueco. Un intervalo muy amplio o una función de alta frecuencia pueden requerir una ventana más estrecha para apreciar el detalle del muestreo.

## Criterio de convergencia

Para una función continua en `[a, b]`, un cambio de signo garantiza que hay una raíz dentro del intervalo. En cada paso se calcula el punto medio `m` y se conserva el subintervalo que mantiene el cambio de signo. La cota teórica es `(b - a)/2`. El algoritmo usa `max(m - a, b - m)` para tener en cuenta el redondeo del punto medio.

El método converge si una evaluación da cero o si la cota es menor o igual a la tolerancia. Una raíz en un extremo tiene cero iteraciones y error cero. Si se agotan las iteraciones o la precisión numérica impide reducir el intervalo antes de cumplir la tolerancia, se muestra la última aproximación sin marcarla como convergente.

Con el ejemplo cúbico, tolerancia `0.0001` y máximo de `100` iteraciones, el resultado es `1.52142333984375` en 14 pasos con cota `0.00006103515625`.

## Newton-Raphson y secante

Son métodos abiertos: no necesitan un intervalo con cambio de signo, convergen más rápido que la bisección, pero no garantizan la convergencia.

| Método | Fórmula | Valores iniciales | Ejemplo cúbico, tolerancia `0.0001` |
| --- | --- | --- | --- |
| Newton-Raphson | xₙ₊₁ = xₙ − f(xₙ) / f′(xₙ) | `x₀` | `x₀ = 2`: `1.52137970973` en 4 pasos |
| Secante | xₙ₊₁ = xₙ − f(xₙ)·(xₙ − xₙ₋₁) / (f(xₙ) − f(xₙ₋₁)) | `x₀`, `x₁` | `x₀ = 1`, `x₁ = 2`: `1.52137970798` en 6 pasos |

Cada familia del catálogo define su derivada exacta para Newton-Raphson.

| Familia | f′(x) |
| --- | --- |
| Cuadrática | 2·a·x + b |
| Cúbica | 3·a·x² + 2·b·x + c |
| Exponencial | a·b·e^(b·x) |
| Logarítmica | a / x |
| Trigonométrica | a·b·cos(b·x) |

El error estimado es `|xₙ₊₁ − xₙ|` y el método converge si es menor o igual a la tolerancia, o si `f(xₙ₊₁)` da cero. Además de `exact_root`, `tolerance` e `iteration_limit`, hay dos motivos de parada sin convergencia: `zero_slope` cuando la tangente o la secante es horizontal (`f′(xₙ) = 0` o `f(xₙ) = f(xₙ₋₁)`) e `invalid_step` cuando la nueva aproximación sale del dominio o del rango numérico. Si eso ocurre en el primer paso, la API responde `422` con un mensaje que pide cambiar los valores iniciales.

En estas páginas, los campos **Desde x** y **Hasta x** solo definen la ventana de la gráfica. La gráfica dibuja las rectas tangentes o secantes de cada paso y avisa si alguna aproximación queda fuera de la ventana.

## Arquitectura

```text
ConvergeX/
├── run.py
├── backend/
│   ├── app/
│   │   ├── main.py y schemas.py  # Aplicación y contratos JSON
│   │   ├── methods/             # Bisección, catálogo y muestreo
│   │   ├── routes/              # Endpoints HTTP
│   │   └── utils/expressions.py # Evaluador restringido de la V0.1
│   ├── tests/
│   └── requirements.txt
├── frontend/
│   ├── index.html
│   ├── src/css/styles.css
│   ├── src/js/                  # API, gráfica reutilizable y formulario
│   ├── package.json
│   ├── package-lock.json
│   └── vite.config.js
└── docs/                        # Capturas optimizadas
```

## API REST

Consulta el contrato interactivo en [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs).

| Método y ruta | Respuesta |
| --- | --- |
| `GET /api/health` | `200` con `{"status":"ok"}` |
| `GET /api/functions` | Identificadores de familias, fórmulas, derivadas, coeficientes e intervalos predeterminados |
| `POST /api/functions/sample` | Listas `x` e `y` alineadas y `endpoint_values` para el extremo inferior y el superior |
| `POST /api/methods/bisection` | Aproximación, evaluación de la función, error, convergencia e historial |
| `POST /api/methods/newton-raphson` | Igual que bisección. Cada paso incluye `x`, `function_value`, `derivative_value`, `next_x`, `next_function_value` y `estimated_error` |
| `POST /api/methods/secant` | Igual que bisección. Cada paso incluye `previous_x`, `x`, sus valores de `f`, `next_x`, `next_function_value` y `estimated_error` |
| `GET /api/methods/taylor/functions` | Catálogo de familias con centro, punto de evaluación y orden predeterminados para Taylor |
| `POST /api/methods/taylor` | Polinomio de Taylor, valor exacto, errores verdadero/relativo, cota de Lagrange, desglose por orden y curvas |
| `POST /api/interpolation/divided-differences` | Tabla de diferencias divididas, coeficientes del polinomio de Newton y evaluación opcional |
| `POST /api/interpolation/lagrange` | Polinomio de Lagrange, bases y evaluación opcional |
| `POST /api/methods/curve-fitting` | Parámetros de regresión lineal o exponencial, `R²`, sumatorias normales, tabla de residuos y curva ajustada |

Este cuerpo solicita la bisección del ejemplo cúbico.

```json
{
  "family": "cubic",
  "coefficients": {
    "coefficient_a": 1,
    "coefficient_b": 0,
    "coefficient_c": -1,
    "coefficient_d": -2
  },
  "lower_bound": 1,
  "upper_bound": 2,
  "tolerance": 0.0001,
  "max_iterations": 100
}
```

Newton-Raphson recibe `family`, `coefficients`, `x0`, `tolerance` y `max_iterations`. La secante recibe además `x1`, que debe ser distinto de `x0`. Ninguno de los dos acepta el formato de expresión de la V0.1.

Para obtener puntos con `/api/functions/sample`, envía el mismo cuerpo de la bisección sin `tolerance` ni `max_iterations`. Envía exactamente los coeficientes que devuelve el catálogo para la familia. Los coeficientes y extremos deben ser finitos y el extremo inferior debe ser estrictamente menor que el superior. La tolerancia debe ser positiva y finita. El máximo de iteraciones admite enteros del 1 al 1000.

Bisección devuelve `root`, `function_value`, `iterations`, `estimated_error`, `converged`, `reason` e `history`. Los motivos de parada son `exact_root`, `tolerance`, `iteration_limit` y `precision_limit`. Cada paso conserva `iteration`, `a`, `b`, `midpoint`, `function_value` y `estimated_error`. Los límites de iteraciones y precisión producen un resultado `200` con `converged: false`. Las peticiones inválidas devuelven `422` con un mensaje o una lista de errores por campo en `detail`.

### Compatibilidad con la V0.1

`POST /api/methods/bisection` también acepta `{"expression":"x^3-x-2","a":1,"b":2,"tolerance":0.0001,"max_iterations":100}`. El evaluador conserva la validación del árbol de sintaxis, con 200 caracteres, 64 nodos y 16 niveles como límites. Admite `x`, `pi`, `e`, paréntesis, números decimales o científicos, multiplicación explícita `*`, los operadores `+ - / ^ **` y las funciones `abs`, `sqrt`, `sin`, `cos`, `tan`, `exp`, `log` y `log10`.

## Pruebas y compilación

Desde `backend/` ejecuta `.venv/bin/python -m pytest` en Linux o `.\.venv\Scripts\python.exe -m pytest` en Windows. Sustituye `pytest` por `pip check` para comprobar el entorno. HTTPX ejecuta las pruebas de la API directamente contra FastAPI.

Desde `frontend/` ejecuta `npm run build` para compilar la interfaz en `dist/`.

## Cómo añadir un método

1. Implementa la lógica matemática en un módulo propio de `backend/app/methods/`. Puedes reutilizar el catálogo si el método recibe una de las familias existentes.
2. Define sus modelos de entrada y salida en `backend/app/schemas.py`.
3. Agrega el endpoint en `backend/app/routes/` y registra su router bajo `/api/methods` en `backend/app/main.py`.
4. Incorpora el formulario y la navegación en el frontend. Crea un módulo en `frontend/src/js/methods/` y reutiliza `function-plot.js` si el método necesita dibujar una función.
5. Añade pruebas del algoritmo y de la API en `backend/tests/`.

## Diseño y licencias

La interfaz está inspirada en Tokyo Night. La jerarquía tipográfica y los criterios de composición siguen la skill `frontend-design` de Anthropic, consultada en la revisión `41bbe19d1a1a7eaab5e7bb9050a417e5c6cffc8f` y publicada bajo Apache 2.0. [Pautas de diseño](https://github.com/anthropics/skills/blob/41bbe19d1a1a7eaab5e7bb9050a417e5c6cffc8f/skills/frontend-design/SKILL.md) y [licencia](https://github.com/anthropics/skills/blob/41bbe19d1a1a7eaab5e7bb9050a417e5c6cffc8f/skills/frontend-design/LICENSE.txt).

El proyecto conserva su [licencia original](LICENSE). La dependencia nueva es `plotly.js-basic-dist-min` 4.3.1, distribuida bajo licencia MIT. [Licencia de Plotly.js](https://github.com/plotly/plotly.js/blob/master/LICENSE).
