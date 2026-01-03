import pygame
import random
import os

# --- STABIL MIXER INIT ---
pygame.mixer.pre_init(44100, -16, 2, 512)
pygame.init()

# --- SCREEN ---
screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
WIDTH, HEIGHT = screen.get_size()
pygame.display.set_caption("Lil Boxers")
clock = pygame.time.Clock()

# --- COLORS ---
RED = (255, 0, 0)
GREEN = (0, 255, 0)
WHITE = (255, 255, 255)

# --- LOAD IMAGES ---
player_img = pygame.image.load("assets/player_idle.png").convert_alpha()
background_img = pygame.image.load("assets/boxing_ring.png").convert_alpha()
enemy_sprites = ["assets/enemy1.png", "assets/enemy2.png"]
current_enemy_index = 0
enemy_img = pygame.image.load(enemy_sprites[current_enemy_index]).convert_alpha()

# --- SCALE SPRITES ---
SPRITE_W, SPRITE_H = WIDTH // 10, HEIGHT // 6
player_img = pygame.transform.scale(player_img, (SPRITE_W, SPRITE_H))
enemy_img = pygame.transform.scale(enemy_img, (SPRITE_W, SPRITE_H))
background_img = pygame.transform.scale(background_img, (WIDTH, HEIGHT))

# --- POSITIONS ---
player_pos = [WIDTH // 8, HEIGHT - SPRITE_H - 20]
enemy_pos = [WIDTH - WIDTH // 4, HEIGHT - SPRITE_H - 20]
player_rect = pygame.Rect(*player_pos, SPRITE_W, SPRITE_H)
enemy_rect = pygame.Rect(*enemy_pos, SPRITE_W, SPRITE_H)

# --- GAME VARIABLES ---
player_hp = 100
enemy_hp = 100
player_speed = 10
punch_range = 70
punch_cooldown = 0
enemy_cooldown = 0
level = 1
score = 0
player_facing_right = True
base_enemy_speed = 4
base_enemy_damage = 5
font = pygame.font.SysFont(None, 40)

# --- LOAD SOUNDS ---
def load_sound(path):
    if os.path.exists(path):
        return pygame.mixer.Sound(path)
    else:
        print(f"Hiba: nincs ilyen fájl: {path}")
        return None

punch_sound = load_sound("assets/punch.wav")  # minden ütés hangja
level_up_sound = load_sound("assets/level_up.wav")
game_over_sound = load_sound("assets/game_over.wav")
background_music_file = "assets/background_music.ogg"

# --- CREATE CHANNELS ---
punch_channel = pygame.mixer.Channel(0)  # minden ütés ide szól
levelup_channel = pygame.mixer.Channel(1)
gameover_channel = pygame.mixer.Channel(2)
bg_channel = pygame.mixer.Channel(3)

# --- BACKGROUND MUSIC ---
if os.path.exists(background_music_file):
    background_music = pygame.mixer.Sound(background_music_file)
    bg_channel.play(background_music, loops=-1)
    bg_channel.set_volume(0.3)
else:
    print("Hiba: háttérzene nincs meg!")

# --- HITBOX FUNCTION ---
def get_hitbox(rect):
    hitbox = rect.copy()
    hitbox.height = rect.height // 2
    hitbox.top += rect.height // 2
    return hitbox

# --- MAIN LOOP ---
running = True
while running:
    clock.tick(60)
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    keys = pygame.key.get_pressed()

    # --- PLAYER MOVEMENT ---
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

    # --- PLAYER PUNCH ---
    if punch_cooldown > 0:
        punch_cooldown -= 1
    if keys[pygame.K_SPACE] and punch_cooldown == 0:
        punch_cooldown = 30
        if punch_sound:
            punch_channel.play(punch_sound)
        punch_hitbox = player_rect.copy()
        if player_facing_right:
            punch_hitbox.width += punch_range
        else:
            punch_hitbox.width += punch_range
            punch_hitbox.left -= punch_range
        if punch_hitbox.colliderect(get_hitbox(enemy_rect)):
            enemy_hp -= 10

    # --- ENEMY AI ---
    enemy_speed = base_enemy_speed + level * 0.5
    enemy_damage = base_enemy_damage + level
    if enemy_cooldown > 0:
        enemy_cooldown -= 1
    else:
        # Move towards player
        if enemy_pos[0] < player_pos[0]:
            enemy_pos[0] = min(WIDTH - SPRITE_W, enemy_pos[0] + enemy_speed)
        elif enemy_pos[0] > player_pos[0]:
            enemy_pos[0] = max(0, enemy_pos[0] - enemy_speed)
        if enemy_pos[1] < player_pos[1]:
            enemy_pos[1] = min(HEIGHT - SPRITE_H, enemy_pos[1] + enemy_speed)
        elif enemy_pos[1] > player_pos[1]:
            enemy_pos[1] = max(0, enemy_pos[1] - enemy_speed)
        # Attack player
        if get_hitbox(player_rect).colliderect(get_hitbox(enemy_rect)):
            player_hp -= enemy_damage
            if punch_sound:  # enemy ütés is punch hang
                punch_channel.play(punch_sound)
            enemy_cooldown = 60

    player_rect.topleft = player_pos
    enemy_rect.topleft = enemy_pos

    # --- DRAW ---
    screen.blit(background_img, (0, 0))
    p_img = player_img if player_facing_right else pygame.transform.flip(player_img, True, False)
    e_img = enemy_img if enemy_pos[0] > player_pos[0] else pygame.transform.flip(enemy_img, True, False)
    screen.blit(p_img, player_pos)
    screen.blit(e_img, enemy_pos)

    # --- HP BARS ---
    bar_w = WIDTH // 4
    pygame.draw.rect(screen, RED, (50, 40, bar_w, 20))
    pygame.draw.rect(screen, GREEN, (50, 40, bar_w * player_hp / 100, 20))
    pygame.draw.rect(screen, RED, (WIDTH - bar_w - 50, 40, bar_w, 20))
    pygame.draw.rect(screen, GREEN, (WIDTH - bar_w - 50, 40, bar_w * enemy_hp / 100, 20))

    # --- SCORE ---
    score_text = font.render(f"Score: {score}", True, WHITE)
    screen.blit(score_text, (WIDTH // 2 - score_text.get_width() // 2, 40))

    # --- NEXT ENEMY / LEVEL UP ---
    if enemy_hp <= 0:
        level += 1
        score += 1
        player_hp = min(100, player_hp + 20)
        if level_up_sound:
            levelup_channel.play(level_up_sound)
        current_enemy_index = (current_enemy_index + 1) % len(enemy_sprites)
        enemy_img = pygame.image.load(enemy_sprites[current_enemy_index]).convert_alpha()
        enemy_img = pygame.transform.scale(enemy_img, (SPRITE_W, SPRITE_H))
        enemy_hp = 100 + level * 10
        enemy_pos = [WIDTH - WIDTH // 4, HEIGHT - SPRITE_H - 20]

    # --- GAME OVER ---
    if player_hp <= 0:
        if game_over_sound:
            gameover_channel.play(game_over_sound)
            pygame.time.delay(int(game_over_sound.get_length() * 1000))
        running = False

    pygame.display.flip()

pygame.quit()