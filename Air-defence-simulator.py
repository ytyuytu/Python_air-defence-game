
import pygame
import math
import random
import time

pygame.init()

WIDTH, HEIGHT = 1200, 800
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("PVO Simulator - Air Defense Model")

WHITE = (255, 255, 255)
GREEN = (0, 255, 0)
RED = (255, 0, 0)
BLUE = (0, 0, 255)
GRAY = (100, 100, 100)
BLACK = (0, 0, 0)
ORANGE = (255, 165, 0)

clock = pygame.time.Clock()
FPS = 60

GRAVITY = 0.3
AIR_RESISTANCE = 0.99

class MovingObject:
    def __init__(self, x, y, vx, vy):
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy

    def update(self):
        self.vy += GRAVITY
        self.vx *= AIR_RESISTANCE
        self.vy *= AIR_RESISTANCE
        self.x += self.vx
        self.y += self.vy

class Bullet(MovingObject):
    def __init__(self, x, y, angle):
        speed = 10
        vx = speed * math.cos(angle)
        vy = speed * math.sin(angle)
        super().__init__(x, y, vx, vy)
        self.radius = 5

    def draw(self):
        pygame.draw.circle(screen, BLUE, (int(self.x), int(self.y)), self.radius)

class Rocket(MovingObject):
    def __init__(self, target_x, target_y):
        x = random.randint(100, WIDTH - 100)
        y = -50
        dx = target_x - x
        dy = target_y - y
        angle = math.atan2(dy, dx)
        speed = random.uniform(1.5, 2.5)
        vx = speed * math.cos(angle)
        vy = speed * math.sin(angle)
        super().__init__(x, y, vx, vy)
        self.length = 20

    def draw(self):
        angle = math.atan2(self.vy, self.vx)
        end_x = self.x + self.length * math.cos(angle)
        end_y = self.y + self.length * math.sin(angle)
        pygame.draw.line(screen, RED, (self.x, self.y), (end_x, end_y), 2)
        pygame.draw.polygon(screen, RED, [
            (end_x, end_y),
            (end_x - 5 * math.cos(angle - math.pi / 6), end_y - 5 * math.sin(angle - math.pi / 6)),
            (end_x - 5 * math.cos(angle + math.pi / 6), end_y - 5 * math.sin(angle + math.pi / 6)),
        ])

class Gun:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.angle = -math.pi / 2
        self.last_shot_time = 0
        self.rotation_speed = math.radians(5)

    def rotate(self, direction):
        self.angle += self.rotation_speed * direction

    def shoot(self):
        current_time = time.time()
        if current_time - self.last_shot_time >= 0.5:
            self.last_shot_time = current_time
            return Bullet(self.x, self.y, self.angle)
        return None

    def draw(self):
        length = 60
        end_x = self.x + length * math.cos(self.angle)
        end_y = self.y + length * math.sin(self.angle)
        pygame.draw.rect(screen, BLACK, (self.x - 25, self.y, 50, 50))
        pygame.draw.line(screen, BLACK, (self.x, self.y), (end_x, end_y), 6)

class ProtectedObject:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.size = 80
        self.hp = 3

    def draw(self):
        pygame.draw.rect(screen, ORANGE, (self.x - self.size // 2, self.y - self.size // 2, self.size, self.size))
        font = pygame.font.SysFont(None, 24)
        text = font.render(f'HP: {self.hp}', True, BLACK)
        screen.blit(text, (self.x - 20, self.y - self.size // 2 - 20))

class Radar:
    def __init__(self, x, y, max_distance=800, rotation_speed=math.radians(90)):
        self.x = x
        self.y = y
        self.max_distance = max_distance
        self.rotation_speed = rotation_speed
        self.angle = 0
        self.detected = []

    def update(self, targets):
        self.angle += self.rotation_speed / FPS
        if self.angle > 2 * math.pi:
            self.angle -= 2 * math.pi
        new_detected = []
        for target in targets:
            dx = target.x - self.x
            dy = self.y - target.y
            distance = math.hypot(dx, dy)
            if distance <= self.max_distance:
                angle_to_target = math.atan2(-dy, dx)
                if angle_to_target < 0:
                    angle_to_target += 2 * math.pi
                diff = (angle_to_target - self.angle + 2 * math.pi) % (2 * math.pi)
                if diff < math.pi:
                    new_detected.append((distance, angle_to_target))
        self.detected = new_detected

    def draw(self):
        r = 100
        surface = pygame.Surface((2*r, r), pygame.SRCALPHA)
        pygame.draw.arc(surface, GREEN, (0, 0, 2*r, 2*r), 0, math.pi, 2)
        for d, a in self.detected:
            x = r + r * math.cos(a)
            y = r - r * math.sin(a)
            pygame.draw.circle(surface, RED, (int(x), int(y)), 3)
        x2 = r + r * math.cos(self.angle)
        y2 = r - r * math.sin(self.angle)
        pygame.draw.line(surface, GREEN, (r, r), (x2, y2), 1)
        screen.blit(surface, (self.x - r, self.y - r))

gun = Gun(WIDTH // 2, HEIGHT - 100)
protected = ProtectedObject(WIDTH // 2 - 150, HEIGHT - 80)
radar = Radar(WIDTH - 80, HEIGHT - 80)
bullets = []
rockets = []
auto_mode = False
rocket_spawn_timer = 0

def check_collisions():
    global bullets, rockets
    for bullet in bullets[:]:
        for rocket in rockets[:]:
            dx = bullet.x - rocket.x
            dy = bullet.y - rocket.y
            if math.hypot(dx, dy) < rocket.length / 2:
                bullets.remove(bullet)
                rockets.remove(rocket)
                break

def check_hits():
    global rockets
    for rocket in rockets[:]:
        if rocket.y > protected.y and abs(rocket.x - protected.x) < protected.size // 2:
            protected.hp -= 1
            rockets.remove(rocket)

def draw_surface():
    pygame.draw.rect(screen, GRAY, (0, HEIGHT - 60, WIDTH, 60))

running = True
while running:
    dt = clock.tick(FPS)
    screen.fill(WHITE)
    draw_surface()

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    keys = pygame.key.get_pressed()

    if keys[pygame.K_LEFT]:
        gun.rotate(-1)
        auto_mode = False
    if keys[pygame.K_RIGHT]:
        gun.rotate(1)
        auto_mode = False
    if keys[pygame.K_SPACE]:
        bullet = gun.shoot()
        if bullet:
            bullets.append(bullet)
            auto_mode = False
    if keys[pygame.K_a]:
        auto_mode = True

    rocket_spawn_timer += 1
    if rocket_spawn_timer > 90:
        rocket_spawn_timer = 0
        rockets.append(Rocket(protected.x, protected.y))

    for bullet in bullets:
        bullet.update()
    for rocket in rockets:
        rocket.update()

    check_collisions()
    check_hits()

    bullets = [b for b in bullets if 0 <= b.x <= WIDTH and 0 <= b.y <= HEIGHT]
    rockets = [r for r in rockets if r.y <= HEIGHT]

    radar.update(rockets + bullets)
    radar.draw()

    if auto_mode and radar.detected:
        closest = min(radar.detected, key=lambda t: t[0])
        angle = closest[1]
        if angle > math.pi:
            angle -= 2 * math.pi
        angle_diff = angle - (-math.pi / 2)
        if abs(angle_diff) > math.radians(2):
            direction = 1 if angle_diff > 0 else -1
            gun.rotate(direction)
        else:
            bullet = gun.shoot()
            if bullet:
                bullets.append(bullet)

    gun.draw()
    protected.draw()
    for bullet in bullets:
        bullet.draw()
    for rocket in rockets:
        rocket.draw()

    if protected.hp <= 0:
        font = pygame.font.SysFont(None, 48)
        text = font.render("Object destroyed!", True, RED)
        screen.blit(text, (WIDTH // 2 - 150, HEIGHT // 2))
        pygame.display.flip()
        pygame.time.wait(3000)
        running = False

    pygame.display.flip()

pygame.quit()
