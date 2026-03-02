import pygame
import os
from utils import load_sprite_sheet

class Player(pygame.sprite.Sprite):
    def __init__(self, x, y, assets_path):
        super().__init__()
        self.assets_path = assets_path
        self.animations = {
            'idle_down': load_sprite_sheet(os.path.join(assets_path, 'mc_idle_down.png'), 180),
            'idle_up': load_sprite_sheet(os.path.join(assets_path, 'mc_idle_up.png'), 180),
            'idle_left': load_sprite_sheet(os.path.join(assets_path, 'mc_Idle_left.png'), 180),
            'idle_right': load_sprite_sheet(os.path.join(assets_path, 'mc_Idle_right.png'), 180),
            'walk_down': load_sprite_sheet(os.path.join(assets_path, 'mc_down_walk.png'), 180),
            'walk_up': load_sprite_sheet(os.path.join(assets_path, 'mc_up_walk.png'), 180),
            'walk_left': load_sprite_sheet(os.path.join(assets_path, 'mc_walk_left.png'), 180),
            'walk_right': load_sprite_sheet(os.path.join(assets_path, 'mc_walk_right.png'), 180),
            'attack_down': load_sprite_sheet(os.path.join(assets_path, 'mc_down_attack.png'), 180),
            'attack_up': load_sprite_sheet(os.path.join(assets_path, 'mc_up_attack.png'), 180),
            'attack_left': load_sprite_sheet(os.path.join(assets_path, 'mc_left_attack.png'), 180),
            'attack_right': load_sprite_sheet(os.path.join(assets_path, 'mc_right_attack.png'), 180),
        }
        
        # Pre-calculate all frame centers for alignment
        self.all_frame_centers = {}
        for anim_name, frames in self.animations.items():
            self.all_frame_centers[anim_name] = [self._get_anim_center(f) for f in frames]
        
        self.state = 'idle'
        self.direction = 'down'
        self.current_animation = self.animations[f'{self.state}_{self.direction}']
        self.frame_index = 0
        self.image = self.current_animation[self.frame_index]
        
        # LOGICAL POSITION = VISUAL CENTER
        self.pos_x = float(x)
        self.pos_y = float(y)
        
        # Physics rect centered on visual position (body width 40px)
        self.rect = pygame.Rect(0, 0, 40, 180)
        self.rect.center = (int(self.pos_x), int(self.pos_y + 90))
        
        self.animation_speed = 0.15
        self.animation_timer = 0
        
        self.speed = 5
        self.is_attacking = False
        self.hit_enemies = [] # List to track enemies hit in current attack
        self.max_health = 100
        self.health = self.max_health
        self.is_dead = False
        self.knockback_vector = pygame.Vector2(0, 0)
        self.knockback_friction = 0.9

    def _get_anim_center(self, image):
        """Calculates the horizontal center of the non-transparent bounding box."""
        w, h = image.get_size()
        min_x, max_x = w, 0
        has_pixels = False
        # Sample for performance (every 2nd pixel)
        for x in range(0, w, 2):
            for y in range(0, h, 2):
                if image.get_at((x, y)).a > 20:
                    if x < min_x: min_x = x
                    if x > max_x: max_x = x
                    has_pixels = True
        return (min_x + max_x) / 2 if has_pixels else w // 2
        
    def take_damage(self, amount, source_pos):
        if self.is_dead: return
        self.health -= amount
        if self.health <= 0:
            self.health = 0
            self.is_dead = True
            
        # Calculate knockback direction from source to player
        direction = pygame.Vector2(self.rect.center) - pygame.Vector2(source_pos)
        if direction.length() > 0:
            direction = direction.normalize()
        self.apply_knockback(direction * 15) # Force of 15

    def reset(self, x, y):
        """Resets player to starting conditions."""
        self.pos_x = float(x)
        self.pos_y = float(y)
        self.health = self.max_health
        self.is_dead = False
        self.state = 'idle'
        self.direction = 'down'
        self.frame_index = 0
        self.is_attacking = False
        self.knockback_vector = pygame.Vector2(0, 0)
        self.rect.center = (int(self.pos_x), int(self.pos_y + 90))

    def apply_knockback(self, vector):
        self.knockback_vector = pygame.Vector2(vector)

    def update(self, dt):
        # Handle knockback recovery
        if self.knockback_vector.length() > 0.1:
            self.pos_x += self.knockback_vector.x
            self.pos_y += self.knockback_vector.y
            self.rect.centerx = int(self.pos_x)
            self.rect.centery = int(self.pos_y + 90)
            self.knockback_vector *= self.knockback_friction
        else:
            self.knockback_vector = pygame.Vector2(0, 0)

        keys = pygame.key.get_pressed()
        moving = False
        
        if not self.is_dead and not self.is_attacking:
            dx, dy = 0, 0
            if keys[pygame.K_w] or keys[pygame.K_UP]:
                dy -= 1
                self.direction = 'up'
                moving = True
            elif keys[pygame.K_s] or keys[pygame.K_DOWN]:
                dy += 1
                self.direction = 'down'
                moving = True
            
            if keys[pygame.K_a] or keys[pygame.K_LEFT]:
                dx -= 1
                self.direction = 'left'
                moving = True
            elif keys[pygame.K_d] or keys[pygame.K_RIGHT]:
                dx += 1
                self.direction = 'right'
                moving = True
                
            if moving:
                if self.state != 'walk':
                    self.state = 'walk'
                    self.frame_index = 0
                    self.current_animation = self.animations[f'{self.state}_{self.direction}']
                    self.image = self.current_animation[self.frame_index]
                
                # SIMPLE INDEPENDENT MOVEMENT (180 px/s each axis)
                # User preferred speed over complex normalization
                move_speed = 180
                self.pos_x += dx * move_speed * dt
                self.pos_y += dy * move_speed * dt
                
                # Vertical Constraints
                if self.pos_y < 150: self.pos_y = 150 
                if self.pos_y > 420: self.pos_y = 420 
            else:
                if self.state != 'idle' and not self.is_attacking:
                    self.state = 'idle'
                    self.frame_index = 0
                    self.current_animation = self.animations[f'{self.state}_{self.direction}']
                    self.image = self.current_animation[self.frame_index]
            
            # World boundaries (based on visual center)
            if self.pos_x < 20: self.pos_x = 20
            if self.pos_x > 1420: self.pos_x = 1420

            # SYNC RECT TO VISUAL CENTER
            self.rect.centerx = int(self.pos_x)
            self.rect.centery = int(self.pos_y + 90)
                
            if keys[pygame.K_SPACE]:
                if self.state != 'attack':
                    self.is_attacking = True
                    self.state = 'attack'
                    self.frame_index = 0
                    self.hit_enemies = []
                    # IMMEDIATE SYNC FOR ATTACK START
                    self.current_animation = self.animations[f'{self.state}_{self.direction}']
                    self.image = self.current_animation[self.frame_index]
        self.animate(dt)

    def is_target_in_front(self, target_rect):
        """Checks if a target is in front of the player based on direction."""
        player_center = pygame.Vector2(self.rect.center)
        target_center = pygame.Vector2(target_rect.center)
        diff = target_center - player_center
        
        if self.direction == 'right' and diff.x > 0: return True
        if self.direction == 'left' and diff.x < 0: return True
        if self.direction == 'up' and diff.y < 0: return True
        if self.direction == 'down' and diff.y > 0: return True
        return False

    def draw_ui(self, surface):
        """Draws the player's health bar in the top-right corner."""
        bar_width = 200
        bar_height = 20
        x = surface.get_width() - bar_width - 20
        y = 20
        
        # Background (red)
        pygame.draw.rect(surface, (100, 0, 0), (x, y, bar_width, bar_height))
        # Health (green)
        health_width = (self.health / 100) * bar_width
        if health_width > 0:
            pygame.draw.rect(surface, (0, 200, 0), (x, y, health_width, bar_height))
        # Border
        pygame.draw.rect(surface, (200, 200, 200), (x, y, bar_width, bar_height), 2)

    def animate(self, dt):
        self.current_animation = self.animations[f'{self.state}_{self.direction}']
        
        self.animation_timer += dt
        if self.animation_timer >= self.animation_speed:
            self.animation_timer = 0
            self.frame_index += 1
            
            if self.frame_index >= len(self.current_animation):
                if self.is_attacking:
                    self.is_attacking = False
                    self.state = 'idle' # Revert to idle after attack
                    self.current_animation = self.animations[f'{self.state}_{self.direction}']
                self.frame_index = 0
                
            self.image = self.current_animation[self.frame_index]

    def draw(self, surface, camera_offset_x):
        if self.is_dead:
            return
            
        # Frame-Zero Anchoring: Use the first frame's center as a stable anchor for the entire action
        # This guarantees zero-snap transitions between any state (idle, walk, attack)
        anim_key = f'{self.state}_{self.direction}'
        centers = self.all_frame_centers.get(anim_key, [])
        anchor = centers[0] if centers else 90
        
        # Draw frame at logical pos_x minus stable anchor
        draw_x = (self.pos_x - anchor) - camera_offset_x
        draw_y = self.pos_y 
        
        surface.blit(self.image, (int(draw_x), int(draw_y)))
