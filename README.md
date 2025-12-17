# Juego de Plataformas: Marcianos vs Frutas

¡Bienvenido! Este es un juego de plataformas de acción desarrollado en Python utilizando la librería **Pygame**. Tu misión es recolectar frutas, esquivar enemigos alienígenas y sobrevivir el mayor tiempo posible para alcanzar la puntuación más alta.

## 🎮 Descripción del Juego

Controlas a un personaje que debe navegar por un nivel con múltiples plataformas. El objetivo principal es recolectar **cerezas** que aparecen aleatoriamente. Cada fruta te otorga puntos, pero ten cuidado: el escenario está protegido por varios tipos de amenazas extraterrestres.

### Características Principales:
*   **Enemigos Variados:**
    *   **Patrullas:** Enemigos terrestres que caminan sobre las plataformas.
    *   **OVNI:** Un platillo volador que te persigue desde el aire y dispara láseres.
    *   **Marciano Velocista:** Un enemigo rápido que cruza la pantalla horizontalmente de forma sorpresiva.
*   **Dificultad Progresiva:** A medida que recolectas más frutas, el juego se vuelve más difícil (el OVNI aumenta su velocidad y frecuencia de disparo).
*   **Modo Demo (IA):** Si dejas el juego inactivo en el menú principal, una Inteligencia Artificial tomará el control automáticamente para demostrar cómo jugar.
*   **High Scores:** El juego guarda localmente tus 5 mejores puntuaciones. ¡Podrás ingresar tus iniciales si logras un récord!
*   **Sistema de Salud:** Tienes una barra de vida que disminuye al contactar con enemigos o láseres.

## 🕹️ Controles

| Tecla | Acción |
| :---: | :--- |
| **Flecha Izquierda** (`←`) | Mover personaje a la izquierda |
| **Flecha Derecha** (`→`) | Mover personaje a la derecha |
| **Espacio** | Saltar |
| **Enter** | Iniciar juego / Confirmar (en menús) |

## 🛠️ Requisitos e Instalación

Para jugar, necesitas tener instalado Python y la librería Pygame.

1.  **Instalar dependencias:**
    Abre tu terminal y ejecuta:
    ```bash
    pip install pygame
    ```

2.  **Ejecutar el juego:**
    Navega a la carpeta del proyecto y ejecuta:
    ```bash
    python main.py
    ```

## 📂 Estructura del Proyecto
*   `main.py`: Lógica principal, bucle del juego y manejo de estados (Menú, Juego, Game Over).
*   `sprites.py`: Clases de los objetos (Jugador, Enemigos, Plataformas, Coleccionables).
*   `settings.py`: Constantes de configuración (pantalla, colores, física).
*   `imagenes/`: Recursos gráficos (fondos, sprites).
*   `sonidos/`: Efectos de sonido y música de fondo.
*   `high_scores.txt`: Archivo de texto donde se persisten las mejores puntuaciones.
