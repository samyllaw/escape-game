import random
import pygame
from settings import *

class Player(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.base_image = pygame.Surface((48, 48), pygame.SRCALPHA)

        # Samy ship: pixel art blocks
        pygame.draw.rect(self.base_image, PINK, (20, 0, 8, 8))
        pygame.draw.rect(self.base_image, BLUE, (16, 8, 16, 8))
        pygame.draw.rect(self.base_image, BLUE, (12, 16, 24, 8))
        pygame.draw.rect(self.base_image, CYAN, (8, 24, 32, 8))
        pygame.draw.rect(self.base_image, BLUE, (4, 32, 40, 8))
        pygame.draw.rect(self.base_image, PINK, (0, 40, 12, 8))
        pygame.draw.rect(self.base_image, PINK, (36, 40, 12, 8))
        pygame.draw.rect(self.base_image, WHITE, (20, 18, 8, 8))
        pygame.draw.rect(self.base_image, LIGHT_PINK, (20, 40, 8, 8))

        self.image = self.base_image.copy()
        self.rect = self.image.get_rect()
        self.rect.centerx = WIDTH // 2
        self.rect.bottom = HEIGHT - 35

        self.dash_timer = 0
        self.dash_cooldown = 0
        self.invincible_timer = 0

    def update(self):
        keys = pygame.key.get_pressed()

        speed = PLAYER_SPEED
        if self.dash_timer > 0:
            speed = DASH_SPEED
            self.dash_timer -= 1
        if self.dash_cooldown > 0:
            self.dash_cooldown -= 1
        if self.invincible_timer > 0:
            self.invincible_timer -= 1

        if (keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT]) and self.dash_cooldown == 0:
            self.dash_timer = DASH_TIME
            self.dash_cooldown = DASH_COOLDOWN

        dx = dy = 0
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            dx -= speed
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            dx += speed
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            dy -= speed
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            dy += speed

        self.rect.x += dx
        self.rect.y += dy

        self.rect.left = max(0, self.rect.left)
        self.rect.right = min(WIDTH, self.rect.right)
        self.rect.top = max(60, self.rect.top)
        self.rect.bottom = min(HEIGHT, self.rect.bottom)

        # Blink while invincible
        if self.invincible_timer > 0 and self.invincible_timer % 8 < 4:
            self.image = pygame.Surface((48, 48), pygame.SRCALPHA)
        else:
            self.image = self.base_image.copy()


class Bullet(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.image = pygame.Surface((8, 18), pygame.SRCALPHA)
        pygame.draw.rect(self.image, CYAN, (2, 0, 4, 18))
        pygame.draw.rect(self.image, PINK, (0, 4, 8, 8))
        self.rect = self.image.get_rect(center=(x, y))

    def update(self):
        self.rect.y -= BULLET_SPEED
        if self.rect.bottom < 0:
            self.kill()


class Asteroid(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.size = random.choice([32, 40, 48, 56])
        self.image = pygame.Surface((self.size, self.size), pygame.SRCALPHA)

        pygame.draw.rect(self.image, RED, (8, 0, self.size - 16, 8))
        pygame.draw.rect(self.image, RED, (0, 8, self.size, self.size - 16))
        pygame.draw.rect(self.image, RED, (8, self.size - 8, self.size - 16, 8))
        pygame.draw.rect(self.image, DARK_GRAY, (8, 8, 8, 8))
        pygame.draw.rect(self.image, PINK, (self.size - 16, 16, 8, 8))
        pygame.draw.rect(self.image, DARK_GRAY, (16, self.size - 16, 8, 8))

        self.rect = self.image.get_rect()
        self.reset()

    def update(self):
        self.rect.y += self.speed
        self.rect.x += self.drift

        # Rebate levemente nas laterais para a queda parecer mais orgânica
        if self.rect.left < 0 or self.rect.right > WIDTH:
            self.drift *= -1

        if self.rect.top > HEIGHT:
            self.reset()

    def reset(self):
        self.rect.x = random.randint(0, WIDTH - self.size)
        self.rect.y = random.randint(-420, -40)
        self.speed = random.uniform(ASTEROID_SPEED_MIN, ASTEROID_SPEED_MAX + 1.5)
        self.drift = random.choice([-1.5, -1, -0.5, 0, 0.5, 1, 1.5])


class Star(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.image = pygame.Surface((32, 32), pygame.SRCALPHA)
        pygame.draw.rect(self.image, YELLOW, (12, 0, 8, 8))
        pygame.draw.rect(self.image, YELLOW, (12, 24, 8, 8))
        pygame.draw.rect(self.image, YELLOW, (0, 12, 8, 8))
        pygame.draw.rect(self.image, YELLOW, (24, 12, 8, 8))
        pygame.draw.rect(self.image, PINK, (8, 8, 16, 16))
        pygame.draw.rect(self.image, WHITE, (12, 12, 8, 8))
        self.rect = self.image.get_rect()
        self.reset()

    def update(self):
        self.rect.y += COIN_SPEED
        if self.rect.top > HEIGHT:
            self.reset()

    def reset(self):
        self.rect.x = random.randint(20, WIDTH - 40)
        self.rect.y = random.randint(-360, -40)


class Particle(pygame.sprite.Sprite):
    def __init__(self, x, y, color):
        super().__init__()
        self.size = random.choice([3, 4, 5, 6])
        self.image = pygame.Surface((self.size, self.size), pygame.SRCALPHA)
        pygame.draw.rect(self.image, color, (0, 0, self.size, self.size))
        self.rect = self.image.get_rect(center=(x, y))
        self.vel = pygame.Vector2(random.uniform(-3, 3), random.uniform(-3, 3))
        self.life = random.randint(18, 34)

    def update(self):
        self.rect.x += self.vel.x
        self.rect.y += self.vel.y
        self.life -= 1
        if self.life <= 0:
            self.kill()


class Boss(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.image = pygame.Surface((128, 80), pygame.SRCALPHA)
        pygame.draw.rect(self.image, PURPLE, (16, 16, 96, 40))
        pygame.draw.rect(self.image, PINK, (0, 32, 128, 24))
        pygame.draw.rect(self.image, CYAN, (32, 0, 64, 16))
        pygame.draw.rect(self.image, RED, (28, 34, 16, 12))
        pygame.draw.rect(self.image, RED, (84, 34, 16, 12))
        pygame.draw.rect(self.image, DARK_BLUE, (48, 56, 32, 12))
        self.rect = self.image.get_rect(center=(WIDTH // 2, 105))
        self.life = BOSS_LIFE
        self.direction = 1

    def update(self):
        self.rect.x += self.direction * 3
        if self.rect.left < 20 or self.rect.right > WIDTH - 20:
            self.direction *= -1
