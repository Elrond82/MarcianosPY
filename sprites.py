import pygame
import random
from settings import *

# Clase del jugador
class Player:
    def __init__(self):
        self.width = 40
        self.height = 60
        self.x = 100
        self.y = HEIGHT - 250 
        self.speed = 5
        self.jump_power = 15
        self.y_velocity = 0
        self.is_jumping = False
        self.facing_right = True
        self.score = 0
        self.health = 100
        self.invincible = False
        self.invincible_timer = 0
        
    def draw(self, screen):
        # Si el jugador es invencible, parpadea
        if not self.invincible or pygame.time.get_ticks() % 200 < 100:
            # El cuerpo se hace más corto para que las piernas queden DENTRO de la altura total.
            # Esto sincroniza el dibujo con la caja de colisión.
            body_height = self.height - 15
            pygame.draw.rect(screen, PLAYER_COLOR, (self.x, self.y, self.width, body_height))

            # Ojos del jugador
            eye_x = self.x + 25 if self.facing_right else self.x + 10
            pygame.draw.circle(screen, WHITE, (eye_x, self.y + 20), 8)
            pygame.draw.circle(screen, BLACK, (eye_x, self.y + 20), 4)

            # Dibujamos las piernas en la parte inferior, dentro de la altura total.
            pygame.draw.rect(screen, PLAYER_COLOR, (self.x + 5, self.y + body_height, 8, 15))
            pygame.draw.rect(screen, PLAYER_COLOR, (self.x + self.width - 13, self.y + body_height, 8, 15))
    
    def update(self, platforms, collectibles, enemies, lasers, speedy_martian=None):
        # Movimiento y gravedad
        self.y_velocity += 0.8
        self.y += self.y_velocity
        
        if self.y_velocity > 15:
            self.y_velocity = 15
            
        player_rect = pygame.Rect(self.x, self.y, self.width, self.height)

        # Colisión con plataformas
        for platform in platforms:
            platform_rect = pygame.Rect(platform.x, platform.y, platform.width, 20)
            # Comprueba si el jugador choca con la plataforma mientras cae
            if self.y_velocity > 0 and player_rect.colliderect(platform_rect):
                # Coloca al jugador exactamente sobre la plataforma.
                self.y = platform_rect.top - self.height
                self.y_velocity = 0
                self.is_jumping = False
        
        # Recolección de frutas
        for collectible in collectibles[:]:
            collectible_rect = pygame.Rect(collectible.x, collectible.y, collectible.width, collectible.height)
            if player_rect.colliderect(collectible_rect):
                collectibles.remove(collectible)
                self.score += 10
                print(f"¡Fruta recolectada! Puntos: {self.score}")
        
        # Colisión con láseres
        for laser in lasers[:]:
            if player_rect.colliderect(laser.rect) and not self.invincible:
                self.take_damage(15) # Los láseres hacen un poco más de daño
                lasers.remove(laser)
                print(f"¡Alcanzado por un láser! Salud: {self.health}")

        # Colisión con enemigos
        for enemy in enemies:
            enemy_rect = pygame.Rect(enemy.x, enemy.y, enemy.width, enemy.height)
            if player_rect.colliderect(enemy_rect) and not self.invincible:
                self.take_damage(10)
                print(f"¡Te ha golpeado el enemigo! Salud: {self.health}")

        # Colisión con marciano velocista
        if speedy_martian:
            martian_rect = pygame.Rect(speedy_martian.x, speedy_martian.y, speedy_martian.width, speedy_martian.height)
            if player_rect.colliderect(martian_rect) and not self.invincible:
                self.take_damage(20) # Es más rápido, hace más daño
                print(f"¡Atropellado por el marciano velocista! Salud: {self.health}")
                
        # Invencibilidad y límites de pantalla
        if self.invincible:
            if pygame.time.get_ticks() - self.invincible_timer > 1000:
                self.invincible = False
                
        if self.x < 0:
            self.x = 0
        if self.x > WIDTH - self.width:
            self.x = WIDTH - self.width
        if self.y > HEIGHT:
            self.y = HEIGHT - 250
            self.take_damage(10)
            self.x = 100
            
    def take_damage(self, amount):
        self.health -= amount
        self.invincible = True
        self.invincible_timer = pygame.time.get_ticks()
        if self.health < 0:
            self.health = 0
            
    def jump(self):
        if not self.is_jumping:
            self.y_velocity = -self.jump_power
            self.is_jumping = True

# Clase del Enemigo
class Enemy:
    def __init__(self, x, y, platform):
        self.width = 35
        self.height = 45
        self.x = x
        self.y = y
        self.speed = 2 
        self.direction = 1  # 1 para derecha, -1 para izquierda
        self.platform = platform
        self.move_range = platform.width - self.width

    def draw(self, screen):
        # Cuerpo del enemigo
        pygame.draw.rect(screen, ENEMY_COLOR, (self.x, self.y, self.width, self.height))
        # Ojos del enemigo
        eye_offset = 10 if self.direction == 1 else -10
        pygame.draw.circle(screen, WHITE, (self.x + self.width//2 + eye_offset, self.y + 15), 6)
        pygame.draw.circle(screen, BLACK, (self.x + self.width//2 + eye_offset, self.y + 15), 3)

    def update(self):
        # Movimiento lateral en la plataforma
        self.x += self.speed * self.direction
        # Cambiar dirección si llega al borde de la plataforma
        if self.x <= self.platform.x:
            self.x = self.platform.x
            self.direction = 1
        elif self.x >= self.platform.x + self.platform.width - self.width:
            self.x = self.platform.x + self.platform.width - self.width
            self.direction = -1

# Clase de plataforma
class Platform:
    def __init__(self, x, y, width):
        self.x = x
        self.y = y
        self.width = width
        
    def draw(self, screen):
        pygame.draw.rect(screen, GREEN, (self.x, self.y, self.width, 20))
        # Detalles en la plataforma
        for i in range(0, self.width, 20):
            pygame.draw.rect(screen, BROWN, (self.x + i, self.y, 10, 5))

# Clase de Coleccionable
class Collectible:
    def __init__(self, x, y, image):
        self.x = x
        self.y = y
        self.width = 30
        self.height = 30
        self.image = image
        
    def draw(self, screen):
        screen.blit(self.image, (self.x, self.y))

# Clase del OVNI (UFO)
class UFO:
    def __init__(self):
        self.width = 70
        self.height = 30
        self.x = -self.width # Empieza fuera de la pantalla a la izquierda
        self.y = 60
        self.speed = 3
        self.fire_rate = 1500 # Dispara un láser cada 1.5 segundos
        self.last_shot_time = pygame.time.get_ticks()

    def draw(self, screen):
        # Dibuja el platillo
        pygame.draw.ellipse(screen, (150, 150, 150), (self.x, self.y, self.width, self.height))
        # Dibuja la cúpula
        pygame.draw.ellipse(screen, (0, 200, 200), (self.x + self.width // 4, self.y - 10, self.width // 2, 20))
        # Luces parpadeantes
        if pygame.time.get_ticks() % 1000 < 500:
            pygame.draw.circle(screen, YELLOW, (self.x + 15, self.y + 20), 4)
            pygame.draw.circle(screen, RED, (self.x + self.width - 15, self.y + 20), 4)

    def update(self, lasers_list):
        # Movimiento de lado a lado
        self.x += self.speed
        if self.x > WIDTH:
            self.x = -self.width # Reinicia a la izquierda cuando sale de la pantalla

        # Disparar rayos láser
        current_time = pygame.time.get_ticks()
        if current_time - self.last_shot_time > self.fire_rate:
            laser_x = self.x + self.width // 2
            laser_y = self.y + self.height
            lasers_list.append(Laser(laser_x, laser_y))
            self.last_shot_time = current_time

# Clase del Rayo Láser
class Laser:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.width = 4
        self.height = 20
        self.speed = 7
        self.rect = pygame.Rect(self.x, self.y, self.width, self.height)

    def draw(self, screen):
        pygame.draw.rect(screen, (255, 0, 255), self.rect)

    def update(self):
        # Mover el láser hacia abajo
        self.y += self.speed
        self.rect.y = self.y

# Clase para las partículas de humo
class SmokeParticle:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.radius = random.randint(5, 10)
        self.lifetime = 25 # Cuántos frames vivirá la partícula
        self.color = (100, 100, 100) # Gris oscuro

    def update(self):
        self.lifetime -= 1
        if self.radius > 0:
            self.radius -= 0.3 # Se encoge

    def draw(self, screen):
        if self.radius > 0:
            pygame.draw.circle(screen, self.color, (self.x, self.y), int(self.radius))

# Clase para el marciano violeta velocista
class SpeedyMartian:
    def __init__(self):
        self.width = 40
        self.height = 60
        self.direction = random.choice([-1, 1])
        self.x = -self.width if self.direction == 1 else WIDTH
        self.y = HEIGHT - 40 - self.height # Sobre la plataforma base
        self.speed = random.randint(9, 14)
        self.smoke_trail = []
        self.last_smoke_time = pygame.time.get_ticks()

    def update(self):
        # Movimiento
        self.x += self.speed * self.direction

        # Generar humo
        current_time = pygame.time.get_ticks()
        if current_time - self.last_smoke_time > 40:
            smoke_x = self.x + self.width // 2
            smoke_y = self.y + self.height - 10
            self.smoke_trail.append(SmokeParticle(smoke_x, smoke_y))
            self.last_smoke_time = current_time

        # Actualizar y eliminar partículas viejas
        for particle in self.smoke_trail: particle.update()
        self.smoke_trail = [p for p in self.smoke_trail if p.lifetime > 0]

    def draw(self, screen):
        for particle in self.smoke_trail: particle.draw(screen)
        
        VIOLET_COLOR = (138, 43, 226)
        
        # Cuerpo del marciano
        pygame.draw.rect(screen, VIOLET_COLOR, (self.x, self.y, self.width, self.height))
        
        # Ojo que mira en la dirección del movimiento
        eye_offset = 10 if self.direction == 1 else -10
        pygame.draw.circle(screen, WHITE, (self.x + self.width//2 + eye_offset, self.y + 20), 7)
        pygame.draw.circle(screen, BLACK, (self.x + self.width//2 + eye_offset, self.y + 20), 4)