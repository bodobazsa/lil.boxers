import pygame
import random

pygame.init()

# --- FULLSCREEN ---
screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
WIDTH, HEIGHT = screen.get_size()
pygame.display.set_caption("Lil Boxers")
clock = pygame.time.Clock()

RED   = (255, 0, 0)
GREEN = (0, 255, 0)
WHITE = (255, 255, 255)

# --- Load images ---
player_img = pygame.image.load("assets/player_idle.png").convert_alpha()
background_img = pygame.image.load("assets/boxing_ring.png").convert_alpha()

# --- Enemy sprites list ---
enemy_sprites = [
    "assets/enemy1.png",
    "assets/enemy2.png",
]
current_enemy_index = 0
enemy_img = pygame.image.load(enemy_sprites[current_enemy_index]).convert_alpha()

# --- Scale sprites ---
SPRITE_W, SPRITE_H = WIDTH // 10, HEIGHT // 6
player_img = pygame.transform.scale(player_img, (SPRITE_W, SPRITE_H))
enemy_img = pygame.transform.scale(enemy_img,  (SPRITE_W, SPRITE_H))
background_img = pygame.transform.scale(background_img, (WIDTH, HEIGHT))

# --- Initial positions ---
player_pos = [WIDTH // 8, HEIGHT - SPRITE_H - 20]
enemy_pos  = [WIDTH - WIDTH // 4, HEIGHT - SPRITE_H - 20]

player_rect = pygame.Rect(*player_pos, SPRITE_W, SPRITE_H)
enemy_rect  = pygame.Rect(*enemy_pos,  SPRITE_W, SPRITE_H)

# --- Game variables ---
player_hp = 100
enemy_hp = 100
player_speed = 10
punch_range = 70
punch_cooldown = 0
enemy_cooldown = 0
level = 1
score = 0  # 💰 Pontszámláló

player_facing_right = True
base_enemy_speed = 4
base_enemy_damage = 5

font = pygame.font.SysFont(None, 40)

# --- Hitbox function ---
def get_hitbox(rect):
    hitbox = rect.copy()
    hitbox.height = rect.height // 2
    hitbox.top += rect.height // 2
    return hitbox

running = True
while running:
    clock.tick(60)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    keys = pygame.key.get_pressed()

    # --- Player movement + screen bounds ---
    if keys[pygame.K_a]:
        player_pos[0] = max(0, player_pos[0] - player_speed)
        player_facing_right = False
    if keys[pygame.K_d]:
        player_pos[0] = min(WIDTH - SPRITE_W, player_pos[0] + player_speed)
        player_facing_right = True
    if keys[pygame.K_w]:
        player_pos[1] = max(0, player_pos[1] - player_speed)
    if keys[pygame.K_s]:
        player_pos[1] = min(HEIGHT - SPRITE_H, player_pos[1] + player_speed)

    # --- Player punch ---
    if punch_cooldown > 0:
        punch_cooldown -= 1
    if keys[pygame.K_SPACE] and punch_cooldown == 0:
        punch_cooldown = 30
        punch_hitbox = player_rect.inflate(punch_range, punch_range)
        if punch_hitbox.colliderect(get_hitbox(enemy_rect)):
            enemy_hp -= 10

    # --- Enemy AI: follow player ---
    enemy_speed = base_enemy_speed + level * 0.5
    enemy_damage = base_enemy_damage + level

    if enemy_cooldown > 0:
        enemy_cooldown -= 1
    else:
        # X irány
        if enemy_pos[0] < player_pos[0]:
            enemy_pos[0] = min(WIDTH - SPRITE_W, enemy_pos[0] + enemy_speed)
        elif enemy_pos[0] > player_pos[0]:
            enemy_pos[0] = max(0, enemy_pos[0] - enemy_speed)
        # Y irány
        if enemy_pos[1] < player_pos[1]:
            enemy_pos[1] = min(HEIGHT - SPRITE_H, enemy_pos[1] + enemy_speed)
        elif enemy_pos[1] > player_pos[1]:
            enemy_pos[1] = max(0, enemy_pos[1] - enemy_speed)

        # Sebzés csak ha közel van a player és nincs cooldown
        if get_hitbox(player_rect).colliderect(get_hitbox(enemy_rect)):
            player_hp -= enemy_damage
            enemy_cooldown = 60

    player_rect.topleft = player_pos
    enemy_rect.topleft = enemy_pos

    # --- Draw everything ---
    screen.blit(background_img, (0, 0))

    p_img = player_img if player_facing_right else pygame.transform.flip(player_img, True, False)
    e_img = enemy_img if enemy_pos[0] > player_pos[0] else pygame.transform.flip(enemy_img, True, False)

    screen.blit(p_img, player_pos)
    screen.blit(e_img, enemy_pos)

    # --- Draw HP bars ---
    bar_w = WIDTH // 4
    pygame.draw.rect(screen, RED, (50, 40, bar_w, 20))
    pygame.draw.rect(screen, GREEN, (50, 40, bar_w * player_hp / 100, 20))
    pygame.draw.rect(screen, RED, (WIDTH - bar_w - 50, 40, bar_w, 20))
    pygame.draw.rect(screen, GREEN, (WIDTH - bar_w - 50, 40, bar_w * enemy_hp / 100, 20))

    # --- Draw score ---
    score_text = font.render(f"Score: {score}", True, WHITE)
    screen.blit(score_text, (WIDTH // 2 - score_text.get_width() // 2, 40))

    # --- Level up / next enemy ---
    if enemy_hp <= 0:
        level += 1
        score += 1  # 🔥 Pontszám növelése
        player_hp = min(100, player_hp + 20)
        # Következő ellenség
        current_enemy_index = (current_enemy_index + 1) % len(enemy_sprites)
        enemy_img = pygame.image.load(enemy_sprites[current_enemy_index]).convert_alpha()
        enemy_img = pygame.transform.scale(enemy_img, (SPRITE_W, SPRITE_H))
        enemy_hp = 100 + level * 10
        enemy_pos = [WIDTH - WIDTH // 4, HEIGHT - SPRITE_H - 20]

    if player_hp <= 0:
        running = False

    pygame.display.flip()

pygame.quit()
