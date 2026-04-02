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
BG = (20, 20, 30)

# Vision settings
VISION_DISTANCE = 180
FOV_ANGLE = math.radians(60)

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

# Vision cone function
def draw_vision_cone(surface, x, y, angle):
    points = [(x, y)]

    steps = 40  # smoother cone
    start_angle = angle - FOV_ANGLE / 2
    end_angle = angle + FOV_ANGLE / 2

    for i in range(steps + 1):
        a = start_angle + (end_angle - start_angle) * i / steps
        px = x + math.cos(a) * VISION_DISTANCE
        py = y + math.sin(a) * VISION_DISTANCE
        points.append((px, py))

    pygame.draw.polygon(surface, (0, 0, 0, 0), points)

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

# Create players
p1 = Ship(200, 300, BLUE, p1_controls)
p2 = Ship(600, 300, RED, p2_controls)

bullets = []

running = True
while running:
    screen.fill(BG)
    keys = pygame.key.get_pressed()

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:
            if event.key == p1_controls["shoot"]:
                bullets.append(Bullet(p1.x, p1.y, p1.angle))
            if event.key == p2_controls["shoot"]:
                bullets.append(Bullet(p2.x, p2.y, p2.angle))

    # Update ships
    p1.update(keys)
    p2.update(keys)

    # Update bullets
    for b in bullets[:]:
        b.update()
        if b.life <= 0:
            bullets.remove(b)

    # Draw world
    world = pygame.Surface((WIDTH, HEIGHT))
    world.fill(BG)

    p1.draw(world)
    p2.draw(world)

    for b in bullets:
        b.draw(world)

    # ---- FOG OF WAR (VISION CONES) ----
    fog = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    fog.fill((0, 0, 0, 220))

    # cut vision cones
    draw_vision_cone(fog, p1.x, p1.y, p1.angle)
    draw_vision_cone(fog, p2.x, p2.y, p2.angle)

    # Render
    screen.blit(world, (0, 0))
    screen.blit(fog, (0, 0))

    pygame.display.flip()
    clock.tick(60)

pygame.quit()