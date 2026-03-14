🦅 Black Spirit Lens (BSL) - Especificación Técnica Completa
Black Spirit Lens es un sistema de auditoría de loot y rendimiento económico para Black Desert Online. Su objetivo es proporcionar un rastreo de precisión quirúrgica de drops (especialmente en situaciones de alta densidad de loot) mediante visión artificial, manteniendo una invisibilidad total frente a sistemas Anti-Cheat.

🏛️ 1. Filosofía de Diseño
Invisibilidad Pasiva: Cero inyección de código. Uso de APIs nativas de Windows para captura de pantalla (DXGI/WGC).

Rendimiento "Zero-Impact": Ejecución de modelos de IA optimizados en formato ONNX para mantener el uso de CPU < 2%.

Precisión en Ráfagas: Capacidad de procesar 10 o más popups de drop simultáneos mediante segmentación vertical por slots.

🏗️ 2. Arquitectura Híbrida
El sistema opera con dos motores trabajando en paralelo:

A. Core (Rust + Tauri)
Es el "Cerebro Estratégico".

Responsabilidad: Gestión de la base de datos SQLite, comunicación con el Sidecar, orquestación de la UI y seguridad de procesos.

Base de Datos: SQLite en modo WAL (Write-Ahead Logging) para evitar bloqueos durante sesiones intensas de escritura.

B. Sidecar (Python + ONNX)
Es el "Músculo Táctico".

Responsabilidad: Captura de frames a 60 FPS (DXCAM), detección de rareza por color (HSV), reconocimiento de iconos y OCR numérico.

Comunicación: Canal asíncrono vía stdin/stdout mediante mensajes JSON.

📂 3. Estructura de Directorios Detallada
Plaintext
black-spirit-lens/
├── app/                        # FRONTEND: Interfaz de usuario (React/Vue)
├── src-tauri/                  # CORE (Rust): Lógica de sistema y DB
│   ├── src/
│   │   ├── bridge/             # Túnel de comunicación con Python
│   │   ├── database/           # Consultas y persistencia (SQLite)
│   │   └── security/           # Validación de procesos y tokens
├── sidecar/                   # VISIÓN (Python): El motor de IA
│   ├── main.py                # Punto de entrada y loop de eventos
│   ├── engine/
│   │   ├── capture.py         # Captura DXCAM (GPU Direct)
│   │   ├── scanner.py         # Escáner de Slots (Ráfagas 10+)
│   │   ├── processor.py       # Filtros HSV y Binarización "Lens"
│   │   └── ocr_engine.py      # Reconocimiento de Iconos y OCR
│   ├── models/                 # Modelos ONNX (MobileNetV3, PaddleOCR)
│   └── utils/                 # Helpers, Logger y Validadores (Pydantic)
├── resources/                  # ACTIVOS: DB maestra, iconos y sonidos
└── debug_output/               # LABORATORIO: Logs y capturas de error
👁️ 4. El "Vision Engine" y el Manejo de Ráfagas
Para procesar el caos de 10 o más popups apareciendo rápidamente sin stackeo, el sistema emplea una Segmentación por Slots:

Detección de Entrada: Se monitorea una "línea de meta" en la zona de drops.

Segmentación Vertical: La zona se divide en 12 ranuras (slots). Cada una se analiza de forma independiente.

Filtro de Rareza (HSV):

Amarillo/Naranja: Prioridad Crítica (Drops especiales).

Azul/Verde: Prioridad Alta.

Blanco/Gris: Prioridad Media (Trash loot).

Deduplicación: Uso de un Buffer Circular de Hashes. Si un ítem se desplaza verticalmente, el sistema lo ignora tras la primera lectura exitosa.

🛰️ 5. Protocolo de Comunicación (JSON Bridge)
Reportes (Sidecar ➔ Core)
COUNT_UPDATE: Notifica incremento de ítems (especialmente útil para Trash Loot).

RARE_DROP: Notifica hallazgo de ítems especiales para disparar alertas sonoras.

Comandos (Core ➔ Sidecar)
SET_CONTEXT: Cambia el modo de visión (Grind, Inventario, Mercado).

UPDATE_COORDS: Ajusta los ROIs (Regiones de Interés) según la resolución y el escalado de UI del usuario.

🛠️ 6. Sistema de Debugging y Trazabilidad
BSL incluye herramientas para que el desarrollo sea transparente:

Vision Overlay: Ventanas OpenCV que muestran qué está viendo la IA, resaltando slots ocupados con cuadros de colores.

Filtro Lens View: Previsualización de la imagen binarizada para ajustar el umbral (threshold) del OCR.

Frame Dumps: Almacenamiento automático de imágenes donde el OCR tiene baja confianza (< 70%) para calibración posterior.

🔒 7. Seguridad y Cumplimiento
Sin Inyección: No se accede a la memoria del juego ni se abren handles al proceso de BDO.

Pasividad Total: La captura DXGI es indistinguible para el Anti-cheat (EAC) de una herramienta como OBS o Discord.

Solo Lectura: El sistema no simula ninguna interacción humana (teclas o ratón).

🚀 8. Roadmap de Desarrollo Técnico
Módulo de Captura: Lograr stream estable de la zona de drop a 60 FPS con DXCAM.

Pre-procesador "Lens": Implementar filtros de limpieza para que el texto sea blanco puro sobre negro.

Entrenamiento de Slots: Calibrar las 12 ranuras de detección basadas en el video de prueba.

Bridge de Rust: Crear el lanzador Tauri que reciba y procese los JSON.