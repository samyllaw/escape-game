import json
import random
from pathlib import Path
import pygame

from settings import *
from sprites import Player, Asteroid, Star, Particle, Bullet, Boss


class Game:
    def __init__(self, screen):
        self.screen = screen
        self.clock = pygame.time.Clock()
        self.running = True

        # Fonte principal: Jersey 15.
        # Para usar exatamente essa fonte, instale-a no computador:
        # https://fonts.google.com/specimen/Jersey+15
        # Caso não esteja instalada, o jogo usa uma fonte pixel/monospace similar.
        self.font_big = self.get_font(54)
        self.font_medium = self.get_font(32)
        self.font_small = self.get_font(24)
        self.font_tiny = self.get_font(18)

        self.state = "menu"
        self.bg_offset_1 = 0
        self.bg_offset_2 = 0
        self.bullet_cooldown = 0
        self.high_score = self.load_high_score()

        self.load_audio()
        self.reset_game()

    def asset_path(self, filename):
        return Path(__file__).resolve().parent / "assets" / filename

    def get_font(self, size):
        possible_names = [
            "Jersey 15",
            "Jersey15",
            "jersey15",
            "couriernew",
            "menlo",
            "monaco",
            "monospace"
        ]

        for name in possible_names:
            path = pygame.font.match_font(name)
            if path:
                return pygame.font.Font(path, size)

        return pygame.font.Font(None, size)

    def load_audio(self):
        self.audio_enabled = True
        self.start_sound = None

        try:
            self.start_sound = pygame.mixer.Sound(str(self.asset_path("start.wav")))
            pygame.mixer.music.load(str(self.asset_path("music.wav")))
            pygame.mixer.music.set_volume(0.25)
        except pygame.error:
            self.audio_enabled = False

    def start_gameplay_music(self):
        if self.audio_enabled:
            if self.start_sound:
                self.start_sound.play()
            pygame.mixer.music.play(-1)

    def stop_gameplay_music(self):
        if self.audio_enabled:
            pygame.mixer.music.stop()

    def load_high_score(self):
        path = Path(HIGH_SCORE_FILE)
        if path.exists():
            try:
                return json.loads(path.read_text()).get("high_score", 0)
            except Exception:
                return 0
        return 0

    def save_high_score(self):
        if self.score > self.high_score:
            self.high_score = self.score
            Path(HIGH_SCORE_FILE).write_text(json.dumps({"high_score": self.high_score}), encoding="utf-8")

    def reset_game(self):
        self.player = Player()

        self.all_sprites = pygame.sprite.Group(self.player)
        self.asteroids = pygame.sprite.Group()
        self.stars = pygame.sprite.Group()
        self.particles = pygame.sprite.Group()
        self.bullets = pygame.sprite.Group()
        self.boss_group = pygame.sprite.Group()

        for _ in range(8):
            asteroid = Asteroid()
            self.asteroids.add(asteroid)
            self.all_sprites.add(asteroid)

        for _ in range(3):
            star = Star()
            self.stars.add(star)
            self.all_sprites.add(star)

        self.score = 0
        self.lives = START_LIVES
        self.destroyed = 0
        self.boss_spawned = False
        self.boss_defeated = False
        self.bullet_cooldown = 0

    def run(self):
        while self.running:
            self.clock.tick(FPS)
            self.handle_events()

            if self.state == "playing":
                self.update()

            self.draw()

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    if self.state == "playing":
                        self.state = "menu"
                    else:
                        self.running = False

                if event.key == pygame.K_p and self.state == "playing":
                    self.state = "paused"

                elif event.key == pygame.K_p and self.state == "paused":
                    self.state = "playing"

                if self.state == "menu" and event.key == pygame.K_RETURN:
                    self.reset_game()
                    self.start_gameplay_music()
                    self.state = "playing"

                if self.state in ("victory", "game_over") and event.key == pygame.K_RETURN:
                    self.reset_game()
                    self.start_gameplay_music()
                    self.state = "playing"

    def shoot(self):
        if self.bullet_cooldown <= 0:
            bullet = Bullet(self.player.rect.centerx, self.player.rect.top)
            self.bullets.add(bullet)
            self.all_sprites.add(bullet)
            self.bullet_cooldown = BULLET_COOLDOWN

    def create_particles(self, x, y, amount=12, color=PINK):
        for _ in range(amount):
            p = Particle(x, y, random.choice([color, PINK, CYAN, YELLOW, WHITE]))
            self.particles.add(p)
            self.all_sprites.add(p)

    def update(self):
        keys = pygame.key.get_pressed()
        if keys[pygame.K_SPACE]:
            self.shoot()

        if self.bullet_cooldown > 0:
            self.bullet_cooldown -= 1

        self.all_sprites.update()

        # Coletar estrelas/cristais
        collected = pygame.sprite.spritecollide(self.player, self.stars, False)
        for star in collected:
            self.score += 1
            self.create_particles(star.rect.centerx, star.rect.centery, 14, YELLOW)
            star.reset()

        # Tiro acerta asteroide
        bullet_hits = pygame.sprite.groupcollide(self.asteroids, self.bullets, False, True)
        for asteroid in bullet_hits:
            self.destroyed += 1
            self.score += 1
            self.create_particles(asteroid.rect.centerx, asteroid.rect.centery, 18, RED)
            asteroid.reset()

        # Tiro acerta boss
        if self.boss_spawned:
            boss = self.boss_group.sprites()[0] if self.boss_group.sprites() else None
            if boss:
                boss_hits = pygame.sprite.spritecollide(boss, self.bullets, True)
                if boss_hits:
                    boss.life -= len(boss_hits)
                    self.create_particles(boss.rect.centerx, boss.rect.centery, 10, PURPLE)
                    if boss.life <= 0:
                        self.boss_defeated = True
                        self.score += 5
                        self.create_particles(boss.rect.centerx, boss.rect.centery, 40, GREEN)
                        boss.kill()
                        self.save_high_score()
                        self.stop_gameplay_music()
                        self.state = "victory"

        # Spawn boss após coletar/ganhar 20 pontos
        if self.score >= COINS_TO_WIN and not self.boss_spawned:
            boss = Boss()
            self.boss_group.add(boss)
            self.all_sprites.add(boss)
            self.boss_spawned = True

        # Colisão com asteroides
        if self.player.invincible_timer <= 0:
            hits = pygame.sprite.spritecollide(self.player, self.asteroids, False)
            if hits:
                self.lives -= 1
                self.player.invincible_timer = 90
                self.create_particles(self.player.rect.centerx, self.player.rect.centery, 22, PINK)

                for asteroid in hits:
                    asteroid.reset()

                if self.lives <= 0:
                    self.save_high_score()
                    self.stop_gameplay_music()
                    self.state = "game_over"

        # Colisão com boss
        if self.boss_spawned and self.player.invincible_timer <= 0:
            if pygame.sprite.spritecollide(self.player, self.boss_group, False):
                self.lives -= 1
                self.player.invincible_timer = 90
                self.create_particles(self.player.rect.centerx, self.player.rect.centery, 22, RED)
                if self.lives <= 0:
                    self.save_high_score()
                    self.stop_gameplay_music()
                    self.state = "game_over"

    def draw_pixel_background(self, clean=False):
        self.screen.fill(BLACK)

        self.bg_offset_1 = (self.bg_offset_1 + 1) % 32
        self.bg_offset_2 = (self.bg_offset_2 + 2) % 64

        # Grade discreta para manter o tema pixel sem poluir a tela
        for x in range(0, WIDTH, 48):
            pygame.draw.line(self.screen, DARK_BLUE, (x, 0), (x, HEIGHT), 1)
        for y in range(-48, HEIGHT, 48):
            pygame.draw.line(self.screen, DARK_BLUE, (0, y + self.bg_offset_1), (WIDTH, y + self.bg_offset_1), 1)

        # Na tela inicial, o fundo fica mais limpo: sem estrelas/blocos soltos.
        if clean:
            return

        # Estrelas discretas durante o jogo
        random.seed(18)
        for _ in range(36):
            x = random.randrange(0, WIDTH, 16)
            y = (random.randrange(0, HEIGHT, 16) + self.bg_offset_1) % HEIGHT
            pygame.draw.rect(self.screen, random.choice([BLUE, CYAN, LIGHT_PINK]), (x, y, 3, 3))

        # Fundo limpo: sem planetas ou blocos decorativos fixos.

    def draw_text(self, text, font, color, x, y, center=True):
        shadow = font.render(text, True, DARK_BLUE)
        main = font.render(text, True, color)
        r1 = shadow.get_rect()
        r2 = main.get_rect()

        if center:
            r1.center = (x + 4, y + 4)
            r2.center = (x, y)
        else:
            r1.topleft = (x + 3, y + 3)
            r2.topleft = (x, y)

        self.screen.blit(shadow, r1)
        self.screen.blit(main, r2)

    def draw_pixel_box(self, rect, border_color=PINK, fill_color=DARK_GRAY):
        pygame.draw.rect(self.screen, fill_color, rect)
        pygame.draw.rect(self.screen, border_color, rect, 4)
        pygame.draw.rect(self.screen, BLUE, rect.inflate(-10, -10), 2)

    def draw_cat_lives(self):
        for i in range(self.lives):
            x = WIDTH - 132 + i * 38
            y = 25
            pygame.draw.rect(self.screen, LIGHT_PINK, (x, y, 24, 20))
            pygame.draw.rect(self.screen, PINK, (x + 2, y - 6, 6, 8))
            pygame.draw.rect(self.screen, PINK, (x + 16, y - 6, 6, 8))
            pygame.draw.rect(self.screen, BLACK, (x + 6, y + 7, 4, 4))
            pygame.draw.rect(self.screen, BLACK, (x + 15, y + 7, 4, 4))
            pygame.draw.rect(self.screen, WHITE, (x + 11, y + 12, 3, 3))

    def draw_menu(self):
        self.draw_pixel_background(clean=True)

        title_box = pygame.Rect(WIDTH // 2 - 330, 70, 660, 105)
        self.draw_pixel_box(title_box, PINK, DARK_BLUE)

        self.draw_text("SAMY'S ESCAPE GAME", self.font_big, LIGHT_PINK, WIDTH // 2, 112)
        self.draw_text("Jogo 2D em Python + Pygame", self.font_small, CYAN, WIDTH // 2, 155)

        panel = pygame.Rect(WIDTH // 2 - 300, 220, 600, 215)
        self.draw_pixel_box(panel, BLUE, DARK_GRAY)

        self.draw_text("COMANDOS", self.font_medium, YELLOW, WIDTH // 2, 255)
        self.draw_text("Setas ou WASD  — mover", self.font_small, WHITE, WIDTH // 2, 300)
        self.draw_text("Espaço         — atirar", self.font_small, WHITE, WIDTH // 2, 332)
        self.draw_text("Shift          — impulso", self.font_small, WHITE, WIDTH // 2, 364)
        self.draw_text("P              — pausar", self.font_small, WHITE, WIDTH // 2, 396)

        self.draw_text(f"Recorde: {self.high_score}", self.font_small, LIGHT_PINK, WIDTH // 2, 475)
        self.draw_text("Pressione ENTER para iniciar", self.font_medium, GREEN, WIDTH // 2, 535)

    def draw_playing(self):
        self.draw_pixel_background()
        self.all_sprites.draw(self.screen)

        hud = pygame.Rect(12, 12, WIDTH - 24, 52)
        pygame.draw.rect(self.screen, DARK_GRAY, hud)
        pygame.draw.rect(self.screen, PINK, hud, 3)

        self.draw_text(f"ESTRELAS: {self.score}/{COINS_TO_WIN}", self.font_small, YELLOW, 25, 23, center=False)
        self.draw_text(f"METEOROS: {self.destroyed}", self.font_small, CYAN, 245, 23, center=False)
        self.draw_text(f"RECORD: {self.high_score}", self.font_small, LIGHT_PINK, 445, 23, center=False)
        self.draw_cat_lives()

        if self.boss_spawned and self.boss_group.sprites():
            boss = self.boss_group.sprites()[0]
            self.draw_text("BOSS FINAL!", self.font_small, RED, WIDTH // 2, 78)
            bar_width = 220
            filled = int(bar_width * boss.life / BOSS_LIFE)
            pygame.draw.rect(self.screen, DARK_GRAY, (WIDTH // 2 - 110, 95, bar_width, 14))
            pygame.draw.rect(self.screen, RED, (WIDTH // 2 - 110, 95, filled, 14))
            pygame.draw.rect(self.screen, WHITE, (WIDTH // 2 - 110, 95, bar_width, 14), 2)

    def draw_paused(self):
        self.draw_playing()
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        self.screen.blit(overlay, (0, 0))
        box = pygame.Rect(WIDTH // 2 - 210, HEIGHT // 2 - 80, 420, 160)
        self.draw_pixel_box(box, PINK, DARK_BLUE)
        self.draw_text("PAUSADO", self.font_big, YELLOW, WIDTH // 2, HEIGHT // 2 - 25)
        self.draw_text("Pressione P para voltar", self.font_small, WHITE, WIDTH // 2, HEIGHT // 2 + 35)

    def draw_end_screen(self, title, subtitle, color):
        self.draw_pixel_background()

        box = pygame.Rect(WIDTH // 2 - 340, 135, 680, 295)
        self.draw_pixel_box(box, PINK, DARK_BLUE)

        self.draw_text(title, self.font_big, color, WIDTH // 2, 195)
        self.draw_text(subtitle, self.font_small, WHITE, WIDTH // 2, 260)
        self.draw_text(f"PONTUAÇÃO FINAL: {self.score}", self.font_small, YELLOW, WIDTH // 2, 315)
        self.draw_text(f"HIGH SCORE: {self.high_score}", self.font_small, LIGHT_PINK, WIDTH // 2, 350)
        self.draw_text("ENTER - jogar novamente | ESC - sair", self.font_small, GREEN, WIDTH // 2, 505)

    def draw(self):
        if self.state == "menu":
            self.draw_menu()
        elif self.state == "playing":
            self.draw_playing()
        elif self.state == "paused":
            self.draw_paused()
        elif self.state == "victory":
            self.draw_end_screen("VITÓRIA!", "Samy derrotou o boss e escapou pela galáxia.", GREEN)
        elif self.state == "game_over":
            self.draw_end_screen("GAME OVER", "Os meteoros atingiram a nave da Samy.", RED)

        pygame.display.flip()
