import pygame
import sys
import os
from player import Player
from floater import Floater
from corewound import Corewound
from background import Background

# Configuration
WIDTH, HEIGHT = 800, 600
FPS = 60
ASSETS_PATH = os.path.join(os.getcwd(), 'assets', 'mc')
FLOATER_ASSETS_PATH = os.path.join(os.getcwd(), 'assets', 'floater')
COREWOUND_ASSETS_PATH = os.path.join(os.getcwd(), 'assets', 'corewound')
BG_PATH = os.path.join(os.getcwd(), 'assets', 'Perpetual background.png')

def get_random_edge_pos(width, height, camera_offset_x, world_width=1440):
    # Determine which edge (0: top, 1: bottom, 2: left, 3: right)
    import random
    edge = random.randint(0, 3)
    margin = 80 # Increased margin
    
    if edge == 0: # Top - Can spawn anywhere across the world width
        x = random.randint(0, world_width)
        y = -margin
    elif edge == 1: # Bottom - Can spawn anywhere across the world width
        x = random.randint(0, world_width)
        y = height + margin
    elif edge == 2: # Left (relative to camera)
        x = max(0, camera_offset_x - margin)
        y = random.randint(0, height)
    else: # Right (relative to camera)
        x = min(world_width, camera_offset_x + width + margin)
        y = random.randint(0, height)
    return x, y

def start_new_wave(round_num, group, cam_x):
    """Spawns a new wave of enemies with scaling difficulty."""
    num_enemies = round_num
    num_corewounds = 0
    if round_num >= 5:
        num_corewounds = round_num // 5
        num_floaters = max(0, num_enemies - num_corewounds)
    else:
        num_floaters = num_enemies
        
    for _ in range(num_floaters):
        ex, ey = get_random_edge_pos(WIDTH, HEIGHT, cam_x)
        group.add(Floater(ex, ey, FLOATER_ASSETS_PATH))
    for _ in range(num_corewounds):
        ex, ey = get_random_edge_pos(WIDTH, HEIGHT, cam_x)
        group.add(Corewound(ex, ey, COREWOUND_ASSETS_PATH))

def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Perpetual")
    clock = pygame.time.Clock()

    background = Background(BG_PATH, WIDTH, HEIGHT)
    player = Player(WIDTH // 2, HEIGHT // 2, ASSETS_PATH)
    
    current_round = 0
    enemies = pygame.sprite.Group()
    camera_offset_x = 0
    wave_transition_timer = 0
    game_over = False
    
    running = True
    while running:
        dt = clock.tick(FPS) / 1000.0
        
        # Wave progression logic
        if len(enemies) == 0:
            if wave_transition_timer <= 0:
                current_round += 1
                start_new_wave(current_round, enemies, camera_offset_x)
                wave_transition_timer = 2.0 # 2 seconds between waves
            else:
                wave_transition_timer -= dt

        if not game_over and player.is_dead:
            game_over = True

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                if event.key == pygame.K_r and game_over:
                    # RESTART GAME
                    player.reset(WIDTH // 2, HEIGHT // 2)
                    enemies.empty()
                    current_round = 0
                    wave_transition_timer = 0
                    game_over = False
        
        # Update entities
        player.update(dt)
        if not game_over:
            enemies.update(dt, player)
            background.update(dt)
        
        # Smooth Camera Follow (Centers on the Visual Center)
        target_offset_x = player.rect.centerx - WIDTH // 2
        camera_offset_x = max(0, min(target_offset_x, 1440 - WIDTH))

        # Combat Detection
        if not game_over:
            if player.state == 'attack' and player.frame_index in [4, 5]:
                for enemy in enemies:
                    if enemy not in player.hit_enemies:
                        if player.rect.colliderect(enemy.rect) and player.is_target_in_front(enemy.rect):
                            enemy.take_damage(20, player.rect.center)
                            player.hit_enemies.append(enemy)

        # Rendering
        screen.fill((30, 30, 30))
        background.draw(screen, camera_offset_x)
        
        player.draw(screen, camera_offset_x)
        for enemy in enemies:
            enemy.draw(screen, camera_offset_x)
            
        player.draw_ui(screen)
        
        # UI Elements
        font = pygame.font.SysFont(None, 24)
        help_text = 'WASD: Move | Space: Attack | Esc: Exit'
        if game_over:
            help_text = 'PERISHED! Press R to Restart | Esc: Exit'
        
        img = font.render(help_text, True, (200, 200, 200))
        screen.blit(img, (20, 20))
        
        wave_text = f'WAVE: {current_round}'
        if wave_transition_timer > 0:
            wave_text = "PREPARING NEXT WAVE..."
        if game_over:
            wave_text = f"FINAL WAVE: {current_round}"
            
        wave_img = font.render(wave_text, True, (255, 255, 255))
        screen.blit(wave_img, (WIDTH - 200, 50))

        # Game Over Overlay
        if game_over:
            # Darken screen
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 150))
            screen.blit(overlay, (0, 0))
            
            big_font = pygame.font.SysFont(None, 74)
            go_img = big_font.render('GAME OVER', True, (255, 50, 50))
            go_rect = go_img.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 20))
            screen.blit(go_img, go_rect)
            
            sub_font = pygame.font.SysFont(None, 36)
            restart_img = sub_font.render('Press R to Restart', True, (200, 200, 200))
            res_rect = restart_img.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 40))
            screen.blit(restart_img, res_rect)

        pygame.display.flip()

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
