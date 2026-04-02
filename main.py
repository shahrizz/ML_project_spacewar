import pygame
import math

pygame.init()

WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
clock = pygame.time.Clock()

# Colors
WHITE = (255, 255, 255)
BLUE = (100, 200, 255)
RED = (255, 100, 100)
BLACK = (0, 0, 0)

# Ship class
class Ship:
    def __init__(self, x, y, color, controls):
        self.x = x
        self.y = y
        self.angle = 0
        self.vx = 0
        self.vy = 0
        self.color = color
        self.controls = controls
        self.radius = 10

    def update(self, keys):
        if keys[self.controls["left"]]:
            self.angle -= 0.05
        if keys[self.controls["right"]]:
            self.angle += 0.05
        if keys[self.controls["thrust"]]:
            self.vx += math.cos(self.angle) * 0.2
            self.vy += math.sin(self.angle) * 0.2

        # friction
        self.vx *= 0.99
        self.vy *= 0.99

        self.x += self.vx
        self.y += self.vy

        # wrap around
        self.x %= WIDTH
        self.y %= HEIGHT

    def draw(self, surface):
        tip = (
            self.x + math.cos(self.angle) * 15,
            self.y + math.sin(self.angle) * 15
        )
        left = (
            self.x + math.cos(self.angle + 2.5) * 10,
            self.y + math.sin(self.angle + 2.5) * 10
        )
        right = (
            self.x + math.cos(self.angle - 2.5) * 10,
            self.y + math.sin(self.angle - 2.5) * 10
        )
        pygame.draw.polygon(surface, self.color, [tip, left, right])

# Bullet class
class Bullet:
    def __init__(self, x, y, angle):
        self.x = x
        self.y = y
        self.vx = math.cos(angle) * 5
        self.vy = math.sin(angle) * 5
        self.life = 120

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.life -= 1

    def draw(self, surface):
        pygame.draw.circle(surface, WHITE, (int(self.x), int(self.y)), 2)

# Controls
p1_controls = {
    "left": pygame.K_a,
    "right": pygame.K_d,
    "thrust": pygame.K_w,
    "shoot": pygame.K_SPACE
}

p2_controls = {
    "left": pygame.K_LEFT,
    "right": pygame.K_RIGHT,
    "thrust": pygame.K_UP,
    "shoot": pygame.K_RETURN
}

p1 = Ship(200, 300, BLUE, p1_controls)
p2 = Ship(600, 300, RED, p2_controls)

bullets = []

VISION_RADIUS = 120

running = True
while running:
    screen.fill((20, 20, 30))

    keys = pygame.key.get_pressed()

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:
            if event.key == p1_controls["shoot"]:
                bullets.append(Bullet(p1.x, p1.y, p1.angle))
            if event.key == p2_controls["shoot"]:
                bullets.append(Bullet(p2.x, p2.y, p2.angle))

    # Update
    p1.update(keys)
    p2.update(keys)

    for b in bullets[:]:
        b.update()
        if b.life <= 0:
            bullets.remove(b)

    # Draw world (full)
    world = pygame.Surface((WIDTH, HEIGHT))
    world.fill((20, 20, 30))

    p1.draw(world)
    p2.draw(world)

    for b in bullets:
        b.draw(world)

    # ---- FOG OF WAR ----
    fog = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    fog.fill((0, 0, 0, 220))

    # cut holes (vision circles)
    pygame.draw.circle(fog, (0, 0, 0, 0), (int(p1.x), int(p1.y)), VISION_RADIUS)
    pygame.draw.circle(fog, (0, 0, 0, 0), (int(p2.x), int(p2.y)), VISION_RADIUS)

    # Render
    screen.blit(world, (0, 0))
    screen.blit(fog, (0, 0))

    pygame.display.flip()
    clock.tick(60)

pygame.quit()