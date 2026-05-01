import pygame
import json
import os

pygame.init()
clock = pygame.time.Clock()

with open("level.json", "r") as f:
    level_data = json.load(f)

current_level_index = 0

def load_level(index):
    lvl = level_data["levels"][index]
    world_w = lvl["world_width"]
    world_h = lvl["world_height"]
    obstacles = [
        pygame.Rect(-20, 0, 20, world_h),
        pygame.Rect(world_w, 0, 20, world_h),
        pygame.Rect(0, -20, world_w, 20),
        pygame.Rect(0, world_h, world_w, 20),
    ]
    for obs in lvl["obstacles"]:
        obstacles.append(pygame.Rect(obs["x"], obs["y"], obs["w"], obs["h"]))
    return world_w, world_h, obstacles, lvl["name"]

WORLD_WIDTH, WORLD_HEIGHT, Obstacles, level_name = load_level(current_level_index)

scroll_x = 0
scroll_y = 0

WHITE = (240, 240, 240)
RED = (200, 70, 70)
BLUE = (80, 160, 255)
GREEN = (80, 220, 120)
GRAY = (100, 100, 100)
BLACK = (20, 20, 20)

player = pygame.Rect(640, 360, 40, 66)
cat = pygame.image.load("dante-removebg-preview.png")
cat.set_colorkey((62, 136, 183))
cat = pygame.transform.scale(cat, (int(cat.get_width()/6), int(cat.get_height()/6)))
player_spd = 5
player_hp = 100
portal = pygame.Rect(1000, 800, 50, 76)

screen = pygame.display.set_mode((1280, 720))
TOTAL_LEVELS = len(level_data["levels"])

run = True
while run:
    screen.fill((0, 0, 0))
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            run = False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_n:
                current_level_index = (current_level_index + 1) % TOTAL_LEVELS
                WORLD_WIDTH, WORLD_HEIGHT, Obstacles, level_name = load_level(current_level_index)
                player.topleft = (640, 360)
                scroll_x, scroll_y = 0, 0
            if event.key == pygame.K_b:
                current_level_index = (current_level_index - 1) % TOTAL_LEVELS
                WORLD_WIDTH, WORLD_HEIGHT, Obstacles, level_name = load_level(current_level_index)
                player.topleft = (640, 360)
                scroll_x, scroll_y = 0, 0

    keys = pygame.key.get_pressed()
    cx, cy = pygame.mouse.get_pos()
    portal_draw = pygame.draw.rect(screen, WHITE, (portal.x - scroll_x, portal.y - scroll_y, portal.width, portal.height))    
    player_scroll = pygame.Rect(player.x - scroll_x, player.y - scroll_y, player.width, player.height)
    
    mouse_offset_x = (cx - screen.get_width() / 2) * 0.5
    mouse_offset_y = (cy - screen.get_height() / 2) * 0.5
    scroll_x += (player.x - scroll_x - screen.get_width()/2 + player.width/2 + (mouse_offset_x/2)) / 15
    scroll_y += (player.y - scroll_y - screen.get_height()/2 + player.height/2 + (mouse_offset_y/2)) / 15

    flip_cat = cx < screen.get_width() / 2
    cat_display = pygame.transform.flip(cat, flip_cat, False)
    screen.blit(cat_display, (player_scroll.x - 22, player_scroll.y - 5))

    player.x += (keys[pygame.K_RIGHT] or keys[pygame.K_d]) * player_spd - (keys[pygame.K_LEFT] or keys[pygame.K_a]) * player_spd
    for obs in Obstacles:
        if player.colliderect(obs):
            if (keys[pygame.K_RIGHT] or keys[pygame.K_d]): player.right = obs.left
            if (keys[pygame.K_LEFT] or keys[pygame.K_a]): player.left = obs.right

    player.y += (keys[pygame.K_DOWN] or keys[pygame.K_s]) * player_spd - (keys[pygame.K_UP] or keys[pygame.K_w]) * player_spd
    for obs in Obstacles:
        if player.colliderect(obs):
            if (keys[pygame.K_DOWN] or keys[pygame.K_s]): player.bottom = obs.top
            if (keys[pygame.K_UP] or keys[pygame.K_w]): player.top = obs.bottom

    for obs in Obstacles:
        pygame.draw.rect(screen, (0, 255, 255), (obs.x - scroll_x, obs.y - scroll_y, obs.width, obs.height))

    if player.colliderect(portal_draw):
        current_level_index = (current_level_index + 1) % TOTAL_LEVELS
        WORLD_WIDTH, WORLD_HEIGHT, Obstacles, level_name = load_level(current_level_index)
        player.topleft = (640, 360)
        scroll_x, scroll_y = 0, 0

    pygame.draw.rect(screen, RED, (10, 10, 200, 20))
    pygame.draw.rect(screen, GREEN, (10, 10, int(2 * player_hp), 20))

    pygame.display.flip()
    clock.tick(60)

pygame.quit()