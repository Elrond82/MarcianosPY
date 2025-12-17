import pygame
import sys
import random
import os
from settings import *
from sprites import Player, Enemy, Platform, Collectible, UFO, Laser, SpeedyMartian

# Inicializar Pygame
pygame.init()
pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=512)
pygame.mixer.set_num_channels(16) # Aumentar el número de canales de 8 a 16
# Reservar el canal 0 para sonidos críticos (game over, perder vida, etc.)
critical_sound_channel = pygame.mixer.Channel(0)
pygame.mixer.set_reserved(1)

# --- Rutas a los recursos ---
script_dir = os.path.dirname(__file__)
img_dir = os.path.join(script_dir, 'imagenes')
snd_dir = os.path.join(script_dir, 'sonidos')

# --- CONSTANTES Y FUNCIONES DE AYUDA ---
HIGH_SCORE_FILE = "high_scores.txt"
FONT_NAME = pygame.font.match_font('arial')

def draw_text(surf, text, size, x, y, color=WHITE):
    """Dibuja texto en la pantalla."""
    font = pygame.font.Font(FONT_NAME, size)
    text_surface = font.render(text, True, color)
    text_rect = text_surface.get_rect()
    text_rect.midtop = (x, y)
    surf.blit(text_surface, text_rect)

def load_high_scores():
    """Carga los mejores puntajes desde un archivo."""
    scores = []
    if os.path.exists(HIGH_SCORE_FILE):
        with open(HIGH_SCORE_FILE, 'r') as f:
            for line in f:
                try:
                    score, initials = line.strip().split(',')
                    scores.append((int(score), initials))
                except ValueError:
                    continue
    scores.sort(key=lambda item: item[0], reverse=True)
    return scores[:5]

def save_high_scores(scores):
    """Guarda la lista de puntajes en el archivo."""
    with open(HIGH_SCORE_FILE, 'w') as f:
        for score, initials in scores:
            f.write(f"{score},{initials}\n")

# Configuración de la pantalla
screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.FULLSCREEN | pygame.SCALED)
pygame.display.set_caption(GAME_TITLE)

# Cargar imagen de fondo para el menú principal
try:
    background_image = pygame.image.load(os.path.join(img_dir, 'intro.png')).convert()
    background_image = pygame.transform.scale(background_image, (WIDTH, HEIGHT))
except pygame.error as e:
    print(f"No se pudo cargar la imagen de fondo 'intro.png': {e}")
    background_image = None # Si falla, se usará un color sólido

# Cargar imagen de flor decorativa
try:
    flower_image = pygame.image.load(os.path.join(img_dir, 'flor.png')).convert_alpha()
    # Escalar a una altura de 40px manteniendo la proporción
    flower_rect = flower_image.get_rect()
    scale = 40 / flower_rect.height
    new_width = int(flower_rect.width * scale)
    flower_image = pygame.transform.scale(flower_image, (new_width, 40))
except pygame.error as e:
    print(f"Advertencia: No se pudo cargar la imagen 'flor.png': {e}")
    flower_image = None

# Cargar imagen de árbol decorativo
try:
    tree_image = pygame.image.load(os.path.join(img_dir, 'arbol.gif')).convert_alpha()
    # Escalar a una altura deseada manteniendo la proporción
    target_height = 300 # <-- CAMBIA ESTE NÚMERO PARA AJUSTAR EL TAMAÑO
    tree_rect = tree_image.get_rect()
    scale_ratio = target_height / tree_rect.height
    target_width = int(tree_rect.width * scale_ratio)
    tree_image = pygame.transform.scale(tree_image, (target_width, target_height))
except pygame.error as e:
    print(f"Advertencia: No se pudo cargar la imagen 'arbol.gif': {e}")
    tree_image = None

# Cargar música de fondo
try:
    pygame.mixer.music.load(os.path.join(snd_dir, 'a.wav'))
    pygame.mixer.music.set_volume(0.4) # Ajusta el volumen (0.0 a 1.0)
except pygame.error as e:
    print(f"Advertencia: No se pudo cargar la música de fondo 'a.wav': {e}")

# Reloj para controlar los FPS
clock = pygame.time.Clock()

# Cargar sonidos
try:
    jump_sound = pygame.mixer.Sound(os.path.join(snd_dir, 'salto.wav'))
    laser_sound = pygame.mixer.Sound(os.path.join(snd_dir, 'lasershot.wav'))
    game_over_sound = pygame.mixer.Sound(os.path.join(snd_dir, 'gameover.wav'))
    hit_sound = pygame.mixer.Sound(os.path.join(snd_dir, 'perdervida.wav'))
    low_health_sound = pygame.mixer.Sound(os.path.join(snd_dir, 'pocavida.wav'))
except pygame.error as e:
    print(f"Advertencia: No se pudo cargar un sonido: {e}")
    # Asignar un objeto 'dummy' para que el juego no se caiga si falta un archivo
    class DummySound:
        def play(self): pass
    # Asignar un dummy a CUALQUIER sonido que no se haya podido cargar
    if 'jump_sound' not in locals(): jump_sound = DummySound()
    if 'laser_sound' not in locals(): laser_sound = DummySound()
    if 'game_over_sound' not in locals(): game_over_sound = DummySound()
    if 'hit_sound' not in locals(): hit_sound = DummySound()
    if 'low_health_sound' not in locals(): low_health_sound = DummySound()



def load_fruit_image():
    # --- Cereza ---
    try:
        cherry_image = pygame.image.load(os.path.join(img_dir, 'cereza.png'))
        cherry_image = pygame.transform.scale(cherry_image, (30, 30))
        return cherry_image
    except:
        print("No se pudo cargar 'cereza.png'. Usando imagen temporal.")
        surf = pygame.Surface((30, 30), pygame.SRCALPHA)
        pygame.draw.circle(surf, RED, (10, 20), 7)
        pygame.draw.circle(surf, RED, (20, 18), 7)
        pygame.draw.line(surf, GREEN, (10, 13), (15, 5), 2)
        pygame.draw.line(surf, GREEN, (20, 11), (15, 5), 2)
        return surf

def reset_game():
    """Crea y devuelve todos los objetos necesarios para una nueva partida."""
    platforms = [
        Platform(0, HEIGHT - 40, WIDTH),
        Platform(200, HEIGHT - 120, 150),
        Platform(400, HEIGHT - 200, 150),
        Platform(100, HEIGHT - 280, 150),
        Platform(500, HEIGHT - 350, 200),
        Platform(200, HEIGHT - 450, 150),
    ]
    collectibles = []
    if fruit_image:
        for p in platforms[1:]:
            x_pos = random.randint(p.x, p.x + p.width - 30)
            y_pos = p.y - 35
            collectibles.append(Collectible(x_pos, y_pos, fruit_image))
    
    enemies = [
        Enemy(250, HEIGHT - 165, platforms[1]),
        Enemy(550, HEIGHT - 395, platforms[4]),
        Enemy(220, HEIGHT - 495, platforms[5]),
    ]
    
    player = Player()
    ufo = UFO()
    lasers = []
    speedy_martian = None # Inicialmente no hay marciano velocista
    
    return player, platforms, collectibles, enemies, ufo, lasers, speedy_martian

def cpu_control(player, platforms, collectibles, enemies, lasers):
    """Controla al jugador con una IA mejorada para navegar entre plataformas."""
    if not collectibles:
        return 0

    # 1. Lógica de evasión (prioridad máxima)
    for enemy in enemies:
        dist_x = abs(player.x - enemy.x)
        dist_y = abs(player.y - enemy.y)
        if dist_x < 50 and dist_y < 30 and not player.is_jumping:
            player.jump()
            return 0
    for laser in lasers:
        if abs(player.x - laser.x) < 25 and laser.y > player.y - 100 and not player.is_jumping:
            player.jump()
            return 0

    # 2. Selección de objetivo (fruta más cercana)
    target_fruit = min(collectibles, key=lambda c: pygame.math.Vector2(c.x - player.x, c.y - player.y).length())

    # 3. Planificación de movimiento (Pathfinding simple)
    target_x = target_fruit.x
    target_y = target_fruit.y

    # Encontrar la plataforma del jugador y la del objetivo
    player_platform = None
    target_platform = None
    for p in platforms:
        if p.x < player.x < p.x + p.width and abs((player.y + player.height) - p.y) < 5:
            player_platform = p
        if p.x < target_x < p.x + p.width and abs(target_y - (p.y - 35)) < 10:
            target_platform = p

    # Si el objetivo está en una plataforma diferente y más alta, el objetivo no es la fruta,
    # sino el borde de la plataforma actual desde donde se puede saltar.
    if player_platform and target_platform and player_platform != target_platform and target_platform.y < player_platform.y:
        # ¿Es mejor ir por la izquierda o por la derecha de la plataforma actual?
        # Moverse hacia el borde de la plataforma actual que esté más cerca del centro de la plataforma objetivo.
        if target_platform.x + target_platform.width / 2 < player_platform.x + player_platform.width / 2:
            target_x = player_platform.x - 5 # Ir al borde izquierdo
        else:
            target_x = player_platform.x + player_platform.width - player.width + 5 # Ir al borde derecho

    # 4. Lógica de salto
    # Saltar si el objetivo está claramente más alto
    if target_y < player.y - 20 and not player.is_jumping:
        player.jump()
    # Saltar si estamos en el borde de una plataforma y el objetivo está en otra (para cruzar)
    elif player_platform and not player.is_jumping:
        is_at_left_edge = abs(player.x - player_platform.x) < player.speed
        is_at_right_edge = abs(player.x + player.width - (player_platform.x + player_platform.width)) < player.speed
        if (is_at_left_edge or is_at_right_edge) and target_platform != player_platform:
            player.jump()

    # 5. Lógica de movimiento horizontal
    # Moverse hacia el target_x calculado
    move_dir = 0
    if target_x < player.x - player.speed:
        move_dir = -1
    elif target_x > player.x + player.speed:
        move_dir = 1

    # No moverse si ya estamos muy cerca del objetivo en la misma plataforma
    if player_platform and target_platform and player_platform == target_platform:
        if abs(player.x - target_fruit.x) < 10:
            move_dir = 0

    return move_dir

def show_start_screen():
    """Muestra la pantalla de inicio con los mejores puntajes."""
    if background_image:
        screen.blit(background_image, (0, 0))
    else:
        screen.fill(SKY_BLUE) # Color de fondo si la imagen no se carga

    # El título y la instrucción de "Enter" ya están en la imagen de fondo.
    draw_text(screen, "Usa las flechas y ESPACIO para jugar", 22, WIDTH / 2, HEIGHT / 2 + 130, WHITE)
    # draw_text(screen, "Presiona ENTER para empezar", 22, WIDTH / 2, HEIGHT * 3 / 4, BLACK)
    
    high_scores = load_high_scores()
    draw_text(screen, "MEJORES PUNTAJES", 24, WIDTH / 2, HEIGHT / 2 + 160, WHITE)
    y_pos = HEIGHT / 2 + 220
    for i, (score, initials) in enumerate(high_scores):
        draw_text(screen, f"{i+1}. {initials} - {score}", 20, WIDTH / 2, y_pos, WHITE)
        y_pos += 25

    pygame.display.flip()
    
    last_activity = pygame.time.get_ticks()
    waiting = True
    while waiting:
        clock.tick(FPS)

        # Si pasan 8 segundos de inactividad, inicia el modo DEMO
        if pygame.time.get_ticks() - last_activity > 8000: # Aumentado de 5000 a 8000
            return "DEMO"

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            # Cualquier acción del teclado o ratón resetea el temporizador
            if event.type in [pygame.KEYUP, pygame.KEYDOWN, pygame.MOUSEMOTION]:
                last_activity = pygame.time.get_ticks()
                if event.type == pygame.KEYUP and event.key == pygame.K_RETURN:
                    return "PLAYING"

def show_game_over_screen(final_score):
    """Muestra la pantalla de fin de partida y maneja el ingreso de iniciales."""
    high_scores = load_high_scores()
    is_high_score = len(high_scores) < 5 or final_score > high_scores[-1][0]

    if not is_high_score:
        screen.fill(BLACK)
        draw_text(screen, "GAME OVER", 64, WIDTH / 2, HEIGHT / 4)
        draw_text(screen, f"Tu puntaje: {final_score}", 30, WIDTH / 2, HEIGHT / 2)
        draw_text(screen, "Presiona ENTER para continuar", 22, WIDTH / 2, HEIGHT * 3 / 4)
        pygame.display.flip()
        
        waiting = True
        while waiting:
            clock.tick(FPS)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                if event.type == pygame.KEYUP and event.key == pygame.K_RETURN:
                    waiting = False
        return

    initials = ""
    input_active = True
    while input_active:
        screen.fill((20, 0, 40))
        draw_text(screen, "¡NUEVO MEJOR PUNTAJE!", 48, WIDTH / 2, HEIGHT / 4)
        draw_text(screen, "Ingresa tus iniciales (3 letras):", 22, WIDTH / 2, HEIGHT / 2 - 50)
        draw_text(screen, initials, 60, WIDTH / 2, HEIGHT / 2)
        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN and len(initials) == 3:
                    input_active = False
                elif event.key == pygame.K_BACKSPACE:
                    initials = initials[:-1]
                elif len(initials) < 3 and event.unicode.isalpha():
                    initials += event.unicode.upper()
    
    high_scores.append((final_score, initials))
    high_scores.sort(key=lambda item: item[0], reverse=True)
    save_high_scores(high_scores[:5])

    # Muestra una pantalla de confirmación antes de volver al menú
    screen.fill(BLACK)
    draw_text(screen, "¡Puntaje Guardado!", 48, WIDTH / 2, HEIGHT / 4)
    draw_text(screen, "Presiona ENTER para continuar", 22, WIDTH / 2, HEIGHT * 3 / 4)
    pygame.display.flip()
    waiting = True
    while waiting:
        clock.tick(FPS)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYUP and event.key == pygame.K_RETURN:
                waiting = False

# --- BUCLE PRINCIPAL DEL JUEGO ---
fruit_image = load_fruit_image()
fruit_spawn_interval = 2000
max_fruits_on_screen = 15

# Variables de estado
game_state = "START"
running = True
while running:
    if game_state == "START":
        next_state = show_start_screen()
        if next_state == "PLAYING":
            player, platforms, collectibles, enemies, ufo, lasers, speedy_martian = reset_game()
            last_fruit_spawn_time = pygame.time.get_ticks()
            low_health_sound_played = False
            game_state = "PLAYING"
            pygame.mixer.music.play(loops=-1)
            # Temporizador para el marciano velocista
            last_speedy_spawn = pygame.time.get_ticks() - 4000 # Para que el primero aparezca rápido
            next_speedy_spawn_delay = random.randint(5000, 7000) # Entre 5 y 7 seg
        elif next_state == "DEMO":
            player, platforms, collectibles, enemies, ufo, lasers, speedy_martian = reset_game()
            last_fruit_spawn_time = pygame.time.get_ticks()
            low_health_sound_played = False
            game_state = "DEMO"
            demo_start_time = pygame.time.get_ticks()
            # Temporizador para el marciano velocista en modo DEMO (más frecuente)
            last_speedy_spawn = pygame.time.get_ticks()
            next_speedy_spawn_delay = random.randint(5000, 7000) # Entre 5 y 7 seg

    elif game_state == "PLAYING":
        clock.tick(FPS)
        # Manejo de eventos
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                player.jump()
                jump_sound.play()

        # Movimiento del jugador
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT]:
            player.x -= player.speed
            player.facing_right = False
        if keys[pygame.K_RIGHT]:
            player.x += player.speed
            player.facing_right = True
        
        # Guardar estado para detectar disparo
        old_laser_count = len(lasers)
        old_health = player.health

        # Lógica del marciano velocista
        current_time = pygame.time.get_ticks()
        if not speedy_martian:
            if current_time - last_speedy_spawn > next_speedy_spawn_delay:
                speedy_martian = SpeedyMartian()
        else:
            speedy_martian.update()
            # Si se fue de la pantalla, lo eliminamos y reiniciamos el temporizador
            if (speedy_martian.direction == 1 and speedy_martian.x > WIDTH) or \
               (speedy_martian.direction == -1 and speedy_martian.x < -speedy_martian.width):
                speedy_martian = None
                last_speedy_spawn = pygame.time.get_ticks() # Usar el tiempo actual para reiniciar
                next_speedy_spawn_delay = random.randint(5000, 7000)

        # Escalado de Dificultad (se aplica en ambos modos)
        fruits_collected = player.score // 10
        ufo.speed = 3 + (fruits_collected * 0.1)
        # El tiempo entre disparos (fire_rate) se reduce.
        ufo.fire_rate = 1500 - (fruits_collected * 25)
        if ufo.fire_rate < 400: ufo.fire_rate = 400

        # Actualizaciones
        player.update(platforms, collectibles, enemies, lasers, speedy_martian)
        for enemy in enemies: enemy.update()
        ufo.update(lasers)
        for laser in lasers[:]:
            laser.update()
            if laser.y > HEIGHT: lasers.remove(laser)

        # Reproducir sonido de disparo si se creó un láser
        # Solo reproducir el disparo si hay un canal de audio libre, para no saturar
        if len(lasers) > old_laser_count and pygame.mixer.find_channel():
            laser_sound.play() # Este sonido ahora tiene menor prioridad

        # --- Lógica de sonidos y estado por pérdida de vida ---
        # Comprobar si el juego termina (evento más importante)
        if player.health <= 0:
            # Solo cambia el estado. Los sonidos y la música se manejarán en el estado GAME_OVER.
            final_score = player.score
            game_state = "GAME_OVER"
        # Si no es game over, comprobar si solo se perdió vida
        elif player.health < old_health:
            # Prioridad 1: Si la vida baja a 10 o menos, el sonido de advertencia es el más importante.
            if player.health <= 10 and not low_health_sound_played:
                critical_sound_channel.play(low_health_sound)
                low_health_sound_played = True
            # Prioridad 2: Si no, es un golpe normal.
            else:
                critical_sound_channel.play(hit_sound)

        # Respawn de frutas
        # current_time ya está definido arriba
        if current_time - last_fruit_spawn_time > fruit_spawn_interval:
            if len(collectibles) < max_fruits_on_screen:
                spawn_platform = random.choice(platforms[1:])
                x_pos = random.randint(spawn_platform.x, spawn_platform.x + spawn_platform.width - 30)
                y_pos = spawn_platform.y - 35
                collectibles.append(Collectible(x_pos, y_pos, fruit_image))
            last_fruit_spawn_time = current_time

        # Dibujado
        screen.fill(SKY_BLUE)
        for i in range(5):
            x = (i * 200 + pygame.time.get_ticks() // 50) % (WIDTH + 200) - 100
            pygame.draw.circle(screen, WHITE, (x, 80), 30)
            pygame.draw.circle(screen, WHITE, (x + 20, 70), 25)
            pygame.draw.circle(screen, WHITE, (x - 20, 70), 25)

        # Dibujar elementos decorativos como las flores
        if flower_image:
            # Colocar algunas flores en la plataforma del suelo
            # 40 es la altura de la plataforma base
            flower_y = HEIGHT - 40 - flower_image.get_height()
            screen.blit(flower_image, (150, flower_y))
            screen.blit(flower_image, (450, flower_y))

        # Dibujar elementos decorativos como el árbol
        if tree_image:
            # Colocar el árbol en la plataforma del suelo, a la derecha
            # Para moverlo, suma o resta un valor al final.
            # Restar lo mueve hacia ARRIBA, sumar lo mueve hacia ABAJO.
            tree_y = HEIGHT + 10 - tree_image.get_height() - 30 # -30 para subirlo
            screen.blit(tree_image, (650, tree_y)) # Cambia este valor (550) para moverlo izq/der

        for item in platforms + collectibles + enemies + lasers: item.draw(screen)
        player.draw(screen)
        ufo.draw(screen)
        if speedy_martian:
            speedy_martian.draw(screen)
        
        # HUD
        pygame.draw.rect(screen, (50, 50, 50), (0, 0, WIDTH, 30))
        draw_text(screen, f"Frutas: {player.score // 10}", 28, 80, 5)
        draw_text(screen, f"Salud: {player.health}", 28, WIDTH - 80, 5)

        pygame.display.flip()

    elif game_state == "DEMO":
        clock.tick(FPS)
        # Vuelve al menú principal después de 30 segundos de demostración
        if pygame.time.get_ticks() - demo_start_time > 30000: # 30000 milisegundos = 30 segundos
            game_state = "START"
            continue # Salta el resto del bucle para cambiar de estado inmediatamente

        # Manejo de eventos para salir del modo DEMO
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN and event.key == pygame.K_RETURN:
                game_state = "START" # Vuelve a la pantalla de inicio

        # Si el jugador "muere", reinicia el modo DEMO
        if player.health <= 0:
            player, platforms, collectibles, enemies, ufo, lasers, speedy_martian = reset_game()
            last_fruit_spawn_time = pygame.time.get_ticks()

        # Control por IA
        move_dir = cpu_control(player, platforms, collectibles, enemies, lasers)
        player.x += player.speed * move_dir
        if move_dir != 0:
            player.facing_right = (move_dir == 1)

        # Lógica del marciano velocista en modo DEMO (con reaparición)
        current_time = pygame.time.get_ticks()
        if not speedy_martian:
            if current_time - last_speedy_spawn > next_speedy_spawn_delay:
                speedy_martian = SpeedyMartian()
        else:
            speedy_martian.update()
            if (speedy_martian.direction == 1 and speedy_martian.x > WIDTH) or \
               (speedy_martian.direction == -1 and speedy_martian.x < -speedy_martian.width):
                speedy_martian = None
                last_speedy_spawn = current_time
                next_speedy_spawn_delay = random.randint(5000, 7000)

        # Escalado de Dificultad (se aplica en ambos modos)
        fruits_collected = player.score // 10
        ufo.speed = 3 + (fruits_collected * 0.1)
        # El tiempo entre disparos (fire_rate) se reduce.
        ufo.fire_rate = 1500 - (fruits_collected * 25)
        if ufo.fire_rate < 400: ufo.fire_rate = 400

        # Actualizaciones de los objetos del juego
        player.update(platforms, collectibles, enemies, lasers, speedy_martian)
        for enemy in enemies: enemy.update()
        ufo.update(lasers)
        for laser in lasers[:]:
            laser.update()
            if laser.y > HEIGHT: lasers.remove(laser)

        # Respawn de frutas
        # current_time ya está definido arriba
        if current_time - last_fruit_spawn_time > fruit_spawn_interval:
            if len(collectibles) < max_fruits_on_screen:
                spawn_platform = random.choice(platforms[1:])
                x_pos = random.randint(spawn_platform.x, spawn_platform.x + spawn_platform.width - 30)
                y_pos = spawn_platform.y - 35
                collectibles.append(Collectible(x_pos, y_pos, fruit_image))
            last_fruit_spawn_time = current_time

        # Dibujado
        screen.fill(SKY_BLUE)
        # Nubes
        for i in range(5):
            x = (i * 200 + pygame.time.get_ticks() // 50) % (WIDTH + 200) - 100
            pygame.draw.circle(screen, WHITE, (x, 80), 30)
            pygame.draw.circle(screen, WHITE, (x + 20, 70), 25)
            pygame.draw.circle(screen, WHITE, (x - 20, 70), 25)

        # Dibujar elementos decorativos como las flores
        if flower_image:
            # Colocar algunas flores en la plataforma del suelo
            # 40 es la altura de la plataforma base
            flower_y = HEIGHT - 40 - flower_image.get_height()
            screen.blit(flower_image, (150, flower_y))
            screen.blit(flower_image, (450, flower_y))

        # Dibujar elementos decorativos como el árbol
        if tree_image:
            # Colocar el árbol en la plataforma del suelo, a la derecha
            # Para moverlo, suma o resta un valor al final.
            # Restar lo mueve hacia ARRIBA, sumar lo mueve hacia ABAJO.
            tree_y = HEIGHT + 10 - tree_image.get_height() - 30 # -30 para subirlo
            screen.blit(tree_image, (650, tree_y)) # Cambia este valor (550) para moverlo izq/der

        # Dibujar todos los elementos del juego
        for item in platforms + collectibles + enemies + lasers: item.draw(screen)
        player.draw(screen)
        ufo.draw(screen)
        if speedy_martian:
            speedy_martian.draw(screen)


        pygame.display.flip()

    elif game_state == "GAME_OVER":
        # Al entrar en este estado, primero maneja los sonidos y luego muestra la pantalla.
        pygame.mixer.music.stop()
        critical_sound_channel.play(game_over_sound)
        show_game_over_screen(final_score)
        game_state = "START"

# Salir del juego
pygame.quit()
sys.exit()