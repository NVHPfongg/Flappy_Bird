import pygame
import random
import math

pygame.init()

# ================== SCREEN ==================
WIDTH, HEIGHT = 600, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Zombie Survival")

clock = pygame.time.Clock()

# ================== LOAD IMAGES ==================
player_img = pygame.image.load(r"C:\Users\PC\Downloads\game7\game7\hero.png")
zombie_img = pygame.image.load(r"C:\Users\PC\Downloads\game7\game7\zombe.png")

player_img = pygame.transform.scale(player_img, (40, 40))
zombie_img = pygame.transform.scale(zombie_img, (40, 40))

# ================== PLAYER ==================
player = pygame.Rect(300, 300, 40, 40)
player_speed = 5

# ================== BULLETS ==================
bullets = []
bullet_speed = 10

# ================== SKILLS ==================
multi_shot = False
speed_boost = False
piercing = False

# ================== MAZE ==================
def generate_maze(level):
    walls = []
    grid_size = 60
    cols = WIDTH // grid_size
    rows = HEIGHT // grid_size

    density = min(0.15 + level * 0.05, 0.45)

    for row in range(rows):
        for col in range(cols):
            if random.random() < density:
                x = col * grid_size
                y = row * grid_size

                if abs(x - player.x) < 80 and abs(y - player.y) < 80:
                    continue

                if random.random() < 0.5:
                    walls.append(pygame.Rect(x, y, grid_size, 10))
                else:
                    walls.append(pygame.Rect(x, y, 10, grid_size))
    return walls

# ================== ZOMBIES ==================
zombies = []

def spawn_zombie():
    while True:
        z = pygame.Rect(random.randint(0, WIDTH-40), random.randint(0, HEIGHT-40), 40, 40)
        if not any(z.colliderect(w) for w in walls):
            zombies.append(z)
            break

# ================== INIT ==================
level = 1
current_level = 1
walls = generate_maze(level)

spawn_zombie()

zombie_speed = 2

font = pygame.font.SysFont(None, 28)
start_time = pygame.time.get_ticks()
last_spawn_time = pygame.time.get_ticks()

# ================== GAME LOOP ==================
running = True
while running:
    clock.tick(30)
    screen.fill((30, 30, 30))

    # ================== EVENT ==================
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        # bắn đạn
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE and level >= 2:
                mouse_x, mouse_y = pygame.mouse.get_pos()
                dx = mouse_x - player.x
                dy = mouse_y - player.y
                dist = math.hypot(dx, dy)

                if dist != 0:
                    if multi_shot:
                        angles = [-0.2, 0, 0.2]
                        for a in angles:
                            new_dx = dx * math.cos(a) - dy * math.sin(a)
                            new_dy = dx * math.sin(a) + dy * math.cos(a)
                            d = math.hypot(new_dx, new_dy)
                            bullets.append([player.x, player.y, new_dx/d, new_dy/d])
                    else:
                        bullets.append([player.x, player.y, dx/dist, dy/dist])

    # ================== PLAYER MOVE ==================
    keys = pygame.key.get_pressed()
    old_pos = player.copy()

    if keys[pygame.K_LEFT]: player.x -= player_speed
    if keys[pygame.K_RIGHT]: player.x += player_speed
    if keys[pygame.K_UP]: player.y -= player_speed
    if keys[pygame.K_DOWN]: player.y += player_speed

    for w in walls:
        if player.colliderect(w):
            player = old_pos

    player.x = max(0, min(WIDTH - player.width, player.x))
    player.y = max(0, min(HEIGHT - player.height, player.y))

    # ================== TIME & LEVEL ==================
    time_alive = (pygame.time.get_ticks() - start_time) // 1000
    level = time_alive // 30 + 1   # mỗi màn 60s

    if level != current_level:
        current_level = level
        walls = generate_maze(level)
        zombies.clear()
        spawn_zombie()

        # ===== UNLOCK SKILLS =====
        if level == 2:
            print("Unlocked: Gun!")
        if level == 3:
            multi_shot = True
            print("Unlocked: Multi Shot!")
        if level == 4:
            speed_boost = True
            player_speed = 7
            print("Unlocked: Speed Boost!")
        if level == 5:
            piercing = True
            print("Unlocked: Piercing Bullets!")

    # ================== SPAWN ZOMBIE ==================
    current_time = pygame.time.get_ticks()
    if current_time - last_spawn_time > max(3000 - level*200, 800):
        spawn_zombie()
        last_spawn_time = current_time

    # ================== MOVE ZOMBIES ==================
    for z in zombies:
        dx = player.x - z.x
        dy = player.y - z.y
        dist = math.hypot(dx, dy)

        old_z = z.copy()

        if dist != 0:
            z.x += int(dx / dist * zombie_speed)
            z.y += int(dy / dist * zombie_speed)

        for w in walls:
            if z.colliderect(w):
                z.x, z.y = old_z.x, old_z.y
                break

        if z.colliderect(player):
            print("Game Over!")
            running = False

    # ================== MOVE BULLETS ==================
    for bullet in bullets[:]:
        bullet[0] += bullet[2] * bullet_speed
        bullet[1] += bullet[3] * bullet_speed

        bullet_rect = pygame.Rect(bullet[0], bullet[1], 5, 5)

        # va chạm tường
        if any(bullet_rect.colliderect(w) for w in walls):
            bullets.remove(bullet)
            continue

        # trúng zombie
        for z in zombies[:]:
            if bullet_rect.colliderect(z):
                zombies.remove(z)
                if not piercing:
                    if bullet in bullets:
                        bullets.remove(bullet)
                break

        # ra ngoài màn hình
        if not (0 <= bullet[0] <= WIDTH and 0 <= bullet[1] <= HEIGHT):
            bullets.remove(bullet)

    # ================== DRAW ==================
    for w in walls:
        pygame.draw.rect(screen, (100, 100, 100), w)

    screen.blit(player_img, (player.x, player.y))

    for z in zombies:
        screen.blit(zombie_img, (z.x, z.y))

    # vẽ đạn
    for bullet in bullets:
        pygame.draw.circle(screen, (255, 255, 0), (int(bullet[0]), int(bullet[1])), 3)

    # ================== UI ==================
    time_text = font.render(f"Time: {time_alive}s", True, (255,255,255))
    level_text = font.render(f"Level: {level}", True, (255,255,0))

    screen.blit(time_text, (10, 10))
    screen.blit(level_text, (10, 30))

    # skill UI
    skills = []
    if multi_shot: skills.append("Multi Shot")
    if speed_boost: skills.append("Speed Boost")
    if piercing: skills.append("Piercing")

    y = 50
    for s in skills:
        txt = font.render(s, True, (0,255,255))
        screen.blit(txt, (10, y))
        y += 20

    if level < 2:
        hint = font.render("Gun unlock at Level 2 (30s)", True, (255,100,100))
        screen.blit(hint, (150, 10))

    pygame.display.flip()

pygame.quit()