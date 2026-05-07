import pygame
import random
import sys
from src.config import *

class Player:
    def __init__(self):
        self.width = 40
        self.height = 40
        self.x = WIDTH // 2 - self.width // 2
        self.y = HEIGHT - 80
        self.speed = PLAYER_SPEED
        self.lives = MAX_LIVES
        self.invincible = 0
        self.shoot_cooldown = 0

    def update(self, keys):
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.x -= self.speed
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.x += self.speed
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            self.y -= self.speed
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            self.y += self.speed

        self.x = max(0, min(self.x, WIDTH - self.width))
        self.y = max(0, min(self.y, HEIGHT - self.height))

        if self.invincible > 0:
            self.invincible -= 1
        if self.shoot_cooldown > 0:
            self.shoot_cooldown -= 1

    def shoot(self):
        if self.shoot_cooldown <= 0:
            self.shoot_cooldown = 15
            return Bullet(self.x + self.width // 2 - 2, self.y, BULLET_SPEED, (0, 255, 255))
        return None

    def hit(self):
        if self.invincible <= 0:
            self.lives -= 1
            self.invincible = 90
            return True
        return False

    def draw(self, screen):
        if self.invincible > 0 and self.invincible % 10 < 5:
            return
        points = [
            (self.x + self.width // 2, self.y),
            (self.x + self.width, self.y + self.height),
            (self.x + self.width // 2, self.y + self.height - 10),
            (self.x, self.y + self.height),
        ]
        pygame.draw.polygon(screen, CYAN, points)
        pygame.draw.polygon(screen, WHITE, points, 2)


class Bullet:
    def __init__(self, x, y, speed, color, is_enemy=False):
        self.x = x
        self.y = y
        self.speed = speed
        self.color = color
        self.width = 6
        self.height = 14
        self.is_enemy = is_enemy
        self.active = True

    def update(self):
        self.y += self.speed
        if self.y < -20 or self.y > HEIGHT + 20:
            self.active = False

    def draw(self, screen):
        glow = pygame.Surface((self.width + 8, self.height + 8), pygame.SRCALPHA)
        glow.fill((*self.color[:3], 60))
        screen.blit(glow, (self.x - 4, self.y - 4))
        pygame.draw.rect(screen, self.color, (self.x, self.y, self.width, self.height))
        pygame.draw.rect(screen, WHITE, (self.x, self.y, self.width, self.height), 1)

    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.width, self.height)


class Enemy:
    def __init__(self, x, y, enemy_type="basic"):
        self.x = x
        self.y = y
        self.type = enemy_type
        self.active = True
        self.shoot_timer = random.randint(60, 180)
        self.move_counter = 0
        self.direction = 1

        if enemy_type == "basic":
            self.width = 40
            self.height = 35
            self.hp = 1
            self.speed = random.uniform(1.0, 2.0)
            self.color = RED
            self.score = 100
        elif enemy_type == "fast":
            self.width = 30
            self.height = 25
            self.hp = 1
            self.speed = random.uniform(3.0, 4.5)
            self.color = ORANGE
            self.score = 150
        elif enemy_type == "tank":
            self.width = 50
            self.height = 45
            self.hp = 3
            self.speed = random.uniform(0.8, 1.2)
            self.color = PURPLE
            self.score = 300

    def update(self):
        self.y += self.speed * 0.3
        self.move_counter += 1
        if self.move_counter > 30:
            self.direction *= -1
            self.move_counter = 0
        self.x += self.speed * self.direction * 0.5
        self.x = max(10, min(self.x, WIDTH - self.width - 10))

        self.shoot_timer -= 1

        if self.y > HEIGHT + 50:
            self.active = False

    def shoot(self):
        if self.shoot_timer <= 0:
            self.shoot_timer = random.randint(90, 240)
            return Bullet(self.x + self.width // 2 - 2, self.y + self.height, ENEMY_BULLET_SPEED, RED, True)
        return None

    def take_damage(self):
        self.hp -= 1
        if self.hp <= 0:
            self.active = False
            return True
        return False

    def draw(self, screen):
        if self.type == "basic":
            points = [
                (self.x + self.width // 2, self.y + self.height),
                (self.x, self.y),
                (self.x + self.width, self.y),
            ]
            pygame.draw.polygon(screen, self.color, points)
            pygame.draw.polygon(screen, WHITE, points, 2)
        elif self.type == "fast":
            points = [
                (self.x + self.width // 2, self.y),
                (self.x, self.y + self.height),
                (self.x + self.width, self.y + self.height),
            ]
            pygame.draw.polygon(screen, self.color, points)
            pygame.draw.polygon(screen, WHITE, points, 2)
        elif self.type == "tank":
            rect = pygame.Rect(self.x, self.y, self.width, self.height)
            pygame.draw.rect(screen, self.color, rect, border_radius=4)
            pygame.draw.rect(screen, WHITE, rect, 2, border_radius=4)
            cx = self.x + self.width // 2
            cy = self.y + self.height // 2
            pygame.draw.circle(screen, WHITE, (cx, cy), 6, 2)

    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.width, self.height)


class Boss:
    def __init__(self, wave):
        self.x = WIDTH // 2 - 80
        self.y = -100
        self.width = 160
        self.height = 100
        self.hp = 20 + wave * 2
        self.max_hp = self.hp
        self.speed = 1.5
        self.direction = 1
        self.active = True
        self.entering = True
        self.shoot_timer = 0
        self.move_pattern = 0
        self.score = 1000 + wave * 200

    def update(self):
        if self.entering:
            self.y += 2
            if self.y >= 50:
                self.entering = False
            return

        self.move_pattern += 1
        self.x += self.speed * self.direction
        if self.x <= 20 or self.x >= WIDTH - self.width - 20:
            self.direction *= -1

        self.y += pygame.math.Vector2(0, 0.3).y * pygame.math.Vector2(0, 1).rotate(self.move_pattern * 0.5).y * 0.1
        self.y = max(30, min(self.y, 120))

        self.shoot_timer -= 1

    def shoot(self):
        if self.shoot_timer <= 0:
            self.shoot_timer = 30
            bullets = []
            offsets = [-20, 0, 20]
            for offset in offsets:
                b = Bullet(self.x + self.width // 2 + offset - 3, self.y + self.height, ENEMY_BULLET_SPEED + 1, (255, 100, 100), True)
                bullets.append(b)
            return bullets
        return None

    def take_damage(self):
        self.hp -= 1
        if self.hp <= 0:
            self.active = False
            return True
        return False

    def draw(self, screen):
        rect = pygame.Rect(self.x, self.y, self.width, self.height)
        pygame.draw.rect(screen, DARK_BLUE, rect, border_radius=10)
        pygame.draw.rect(screen, RED, rect, 3, border_radius=10)

        cx, cy = self.x + self.width // 2, self.y + self.height // 2
        pygame.draw.circle(screen, RED, (cx - 30, cy - 10), 12)
        pygame.draw.circle(screen, RED, (cx + 30, cy - 10), 12)
        pygame.draw.circle(screen, YELLOW, (cx - 30, cy - 10), 6)
        pygame.draw.circle(screen, YELLOW, (cx + 30, cy - 10), 6)

        for i in range(3):
            px = cx - 20 + i * 20
            py = cy + 15
            pygame.draw.rect(screen, RED, (px, py, 8, 15))

        bar_width = self.width - 20
        ratio = self.hp / self.max_hp
        pygame.draw.rect(screen, GRAY, (self.x + 10, self.y - 15, bar_width, 8))
        pygame.draw.rect(screen, GREEN if ratio > 0.3 else RED, (self.x + 10, self.y - 15, int(bar_width * ratio), 8))

    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.width, self.height)


class Particle:
    def __init__(self, x, y, color):
        self.x = x
        self.y = y
        self.vx = random.uniform(-4, 4)
        self.vy = random.uniform(-4, 4)
        self.color = color
        self.life = random.randint(20, 40)
        self.max_life = self.life

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.vy += 0.1
        self.life -= 1
        return self.life > 0

    def draw(self, screen):
        alpha = int(255 * (self.life / self.max_life))
        size = max(1, int(4 * (self.life / self.max_life)))
        s = pygame.Surface((size * 2, size * 2), pygame.SRCALPHA)
        pygame.draw.circle(s, (*self.color, alpha), (size, size), size)
        screen.blit(s, (int(self.x - size), int(self.y - size)))


class Star:
    def __init__(self):
        self.x = random.randint(0, WIDTH)
        self.y = random.randint(0, HEIGHT)
        self.speed = random.uniform(0.5, 2.0)
        self.size = random.randint(1, 3)
        self.brightness = random.randint(100, 255)

    def update(self):
        self.y += self.speed
        if self.y > HEIGHT:
            self.y = 0
            self.x = random.randint(0, WIDTH)

    def draw(self, screen):
        pygame.draw.circle(screen, (self.brightness, self.brightness, self.brightness), (int(self.x), int(self.y)), self.size)


class Game:
    def __init__(self):
        pygame.init()
        pygame.mixer.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Defensor Estelar")
        self.clock = pygame.time.Clock()
        self.font_large = pygame.font.Font(None, 72)
        self.font_medium = pygame.font.Font(None, 48)
        self.font_small = pygame.font.Font(None, 32)
        self.font_tiny = pygame.font.Font(None, 24)
        self.state = "menu"
        self.stars = [Star() for _ in range(100)]
        self.reset()

    def reset(self):
        self.player = Player()
        self.bullets = []
        self.enemies = []
        self.enemy_bullets = []
        self.particles = []
        self.score = 0
        self.wave = 1
        self.enemies_spawned = 0
        self.enemies_per_wave = 5 + self.wave * 2
        self.spawn_timer = 0
        self.boss = None
        self.boss_defeated = False
        self.wave_delay = 0
        self.wave_intro_timer = 0
        self.showing_wave = False
        self.current_wave_text = ""

    def spawn_enemy(self):
        types = ["basic"]
        if self.wave >= 2:
            types.append("fast")
        if self.wave >= 3:
            types.append("tank")
        if self.wave >= 5:
            types.extend(["basic", "fast"])

        e_type = random.choice(types)
        x = random.randint(30, WIDTH - 70)
        y = random.randint(-60, -30)
        self.enemies.append(Enemy(x, y, e_type))
        self.enemies_spawned += 1

    def start_wave(self):
        self.showing_wave = True
        is_boss_wave = self.wave % BOSS_WAVE_INTERVAL == 0
        if is_boss_wave:
            self.current_wave_text = f"CHEFÃO - ONDA {self.wave}!"
        else:
            self.current_wave_text = f"Onda {self.wave}"
        self.wave_intro_timer = 120
        self.enemies_spawned = 0
        self.enemies_per_wave = 5 + self.wave * 2
        self.boss = None
        self.boss_defeated = False
        self.spawn_timer = 0

    def check_wave_complete(self):
        if self.wave % BOSS_WAVE_INTERVAL == 0:
            if self.boss and not self.boss.active:
                self.boss_defeated = True
                return True
            return False

        if self.enemies_spawned >= self.enemies_per_wave and len(self.enemies) == 0:
            return True
        return False

    def add_explosion(self, x, y, color):
        for _ in range(20):
            self.particles.append(Particle(x, y, color))

    def run(self):
        running = True
        while running:
            dt = self.clock.tick(FPS)
            running = self.handle_events()

            for star in self.stars:
                star.update()

            if self.state == "menu":
                self.update_menu()
            elif self.state == "playing":
                self.update_playing()
            elif self.state == "game_over":
                self.update_game_over()
            elif self.state == "victory":
                self.update_victory()

            self.draw()
            pygame.display.flip()

        pygame.quit()
        sys.exit()

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return False
                if self.state == "menu" and event.key == pygame.K_RETURN:
                    self.state = "playing"
                    self.reset()
                    self.start_wave()
                if self.state == "game_over" and event.key == pygame.K_RETURN:
                    self.state = "menu"
                if self.state == "victory" and event.key == pygame.K_RETURN:
                    self.state = "menu"
        return True

    def update_menu(self):
        keys = pygame.key.get_pressed()

    def update_playing(self):
        keys = pygame.key.get_pressed()

        if self.showing_wave:
            self.wave_intro_timer -= 1
            if self.wave_intro_timer <= 0:
                self.showing_wave = False
                if self.wave % BOSS_WAVE_INTERVAL == 0:
                    self.boss = Boss(self.wave)
            return

        if self.wave_delay > 0:
            self.wave_delay -= 1
            if self.wave_delay <= 0:
                self.wave += 1
                if self.wave > TOTAL_WAVES:
                    self.state = "victory"
                    return
                self.start_wave()
            return

        self.player.update(keys)

        if keys[pygame.K_SPACE]:
            bullet = self.player.shoot()
            if bullet:
                self.bullets.append(bullet)

        if self.boss:
            boss_bullets = self.boss.shoot()
            if boss_bullets:
                self.enemy_bullets.extend(boss_bullets)
            self.boss.update()

        if self.wave % BOSS_WAVE_INTERVAL == 0:
            if self.boss and self.boss.active == False and not self.boss_defeated:
                self.add_explosion(self.boss.x + self.boss.width // 2, self.boss.y + self.boss.height // 2, YELLOW)
                self.add_explosion(self.boss.x + self.boss.width // 2, self.boss.y + self.boss.height // 2, RED)
                self.score += self.boss.score
                self.wave_delay = 120
        else:
            self.spawn_timer -= 1
            if self.spawn_timer <= 0 and self.enemies_spawned < self.enemies_per_wave:
                self.spawn_enemy()
                self.spawn_timer = max(15, 60 - self.wave * 3)

        for enemy in self.enemies[:]:
            enemy.update()
            enemy_bullet = enemy.shoot()
            if enemy_bullet:
                self.enemy_bullets.append(enemy_bullet)
            if not enemy.active:
                self.enemies.remove(enemy)

        for bullet in self.bullets[:]:
            bullet.update()
            if not bullet.active:
                self.bullets.remove(bullet)
                continue

            hit = False
            for enemy in self.enemies[:]:
                if bullet.get_rect().colliderect(enemy.get_rect()):
                    if enemy.take_damage():
                        self.add_explosion(enemy.x + enemy.width // 2, enemy.y + enemy.height // 2, enemy.color)
                        self.score += enemy.score
                        self.enemies.remove(enemy)
                    self.bullets.remove(bullet)
                    hit = True
                    break

            if hit:
                continue

            if self.boss and self.boss.active and bullet.get_rect().colliderect(self.boss.get_rect()):
                if self.boss.take_damage():
                    self.add_explosion(self.boss.x + self.boss.width // 2, self.boss.y + self.boss.height // 2, YELLOW)
                    self.score += self.boss.score
                self.bullets.remove(bullet)

        for bullet in self.enemy_bullets[:]:
            bullet.update()
            if not bullet.active:
                self.enemy_bullets.remove(bullet)
                continue
            if bullet.get_rect().colliderect(pygame.Rect(self.player.x, self.player.y, self.player.width, self.player.height)):
                if self.player.hit():
                    self.add_explosion(self.player.x + self.player.width // 2, self.player.y + self.player.height // 2, CYAN)
                    if self.player.lives <= 0:
                        self.state = "game_over"
                self.enemy_bullets.remove(bullet)

        for particle in self.particles[:]:
            if not particle.update():
                self.particles.remove(particle)

        if self.check_wave_complete() and self.wave_delay <= 0 and not self.showing_wave:
            self.wave_delay = 60

    def update_game_over(self):
        keys = pygame.key.get_pressed()

    def update_victory(self):
        keys = pygame.key.get_pressed()

    def draw(self):
        self.screen.fill(BLACK)

        for star in self.stars:
            star.draw(self.screen)

        if self.state == "menu":
            self.draw_menu()
        elif self.state == "playing":
            self.draw_game()
        elif self.state == "game_over":
            self.draw_game()
            self.draw_overlay()
        elif self.state == "victory":
            self.draw_game()
            self.draw_overlay()

    def draw_menu(self):
        title = self.font_large.render("STAR DEFENDER", True, CYAN)
        title_shadow = self.font_large.render("STAR DEFENDER", True, DARK_BLUE)
        self.screen.blit(title_shadow, (WIDTH // 2 - title.get_width() // 2 + 3, 123))
        self.screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 120))

        subtitle = self.font_small.render("Uma Aventura Espacial", True, WHITE)
        self.screen.blit(subtitle, (WIDTH // 2 - subtitle.get_width() // 2, 190))

        pygame.draw.line(self.screen, CYAN, (200, 220), (600, 220), 2)

        controls_title = self.font_medium.render("CONTROLES", True, YELLOW)
        self.screen.blit(controls_title, (WIDTH // 2 - controls_title.get_width() // 2, 260))

        controls = [
            ("SETAS / WASD", "Mover Nave"),
            ("ESPAÇO", "Atirar"),
            ("ESC", "Pausar / Sair"),
        ]
        y_off = 320
        for key, action in controls:
            k = self.font_small.render(key, True, CYAN)
            a = self.font_small.render(action, True, WHITE)
            self.screen.blit(k, (WIDTH // 2 - 180, y_off))
            self.screen.blit(a, (WIDTH // 2 + 40, y_off))
            y_off += 40

        blink = pygame.time.get_ticks() % 1000 < 500
        if blink:
            prompt = self.font_medium.render("Pressione ENTER para Iniciar", True, GREEN)
            self.screen.blit(prompt, (WIDTH // 2 - prompt.get_width() // 2, 500))

        info = self.font_tiny.render("v1.0 - Projeto Acadêmico", True, GRAY)
        self.screen.blit(info, (10, HEIGHT - 30))

    def draw_game(self):
        self.player.draw(self.screen)

        for bullet in self.bullets:
            bullet.draw(self.screen)
        for bullet in self.enemy_bullets:
            bullet.draw(self.screen)
        for enemy in self.enemies:
            enemy.draw(self.screen)
        if self.boss and self.boss.active:
            self.boss.draw(self.screen)
        for particle in self.particles:
            particle.draw(self.screen)

        if self.showing_wave:
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 180))
            self.screen.blit(overlay, (0, 0))
            text = self.font_large.render(self.current_wave_text, True, YELLOW)
            self.screen.blit(text, (WIDTH // 2 - text.get_width() // 2, HEIGHT // 2 - 50))

            if self.wave % BOSS_WAVE_INTERVAL == 0:
                warn = self.font_small.render("Um inimigo poderoso se aproxima...", True, RED)
                self.screen.blit(warn, (WIDTH // 2 - warn.get_width() // 2, HEIGHT // 2 + 20))

        self.draw_hud()

    def draw_hud(self):
        lives_text = self.font_small.render(f"Vidas: {'♡' * self.player.lives}{'♡' * (MAX_LIVES - self.player.lives)}", True, WHITE)
        self.screen.blit(lives_text, (10, 10))

        score_text = self.font_small.render(f"Pontos: {self.score}", True, YELLOW)
        self.screen.blit(score_text, (10, 45))

        wave_text = self.font_small.render(f"Onda: {self.wave}/{TOTAL_WAVES}", True, CYAN)
        self.screen.blit(wave_text, (10, 80))

        if self.wave % BOSS_WAVE_INTERVAL != 0:
            remain = max(0, self.enemies_per_wave - self.enemies_spawned + len(self.enemies))
            enemy_text = self.font_tiny.render(f"Inimigos restantes: ~{remain}", True, GRAY)
            self.screen.blit(enemy_text, (10, 110))

    def draw_overlay(self):
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        self.screen.blit(overlay, (0, 0))

        if self.state == "game_over":
            text = self.font_large.render("FIM DE JOGO", True, RED)
            sub = self.font_small.render(f"Pontuação Final: {self.score} - Onda {self.wave}", True, WHITE)
            hint = self.font_small.render("Pressione ENTER para Voltar ao Menu", True, GRAY)
        else:
            text = self.font_large.render("VITÓRIA!", True, YELLOW)
            sub = self.font_small.render(f"Pontuação Final: {self.score} - Todas as Ondas Derrotadas!", True, WHITE)
            hint = self.font_small.render("Pressione ENTER para Voltar ao Menu", True, GRAY)

        self.screen.blit(text, (WIDTH // 2 - text.get_width() // 2, HEIGHT // 2 - 60))
        self.screen.blit(sub, (WIDTH // 2 - sub.get_width() // 2, HEIGHT // 2 + 10))
        self.screen.blit(hint, (WIDTH // 2 - hint.get_width() // 2, HEIGHT // 2 + 60))
