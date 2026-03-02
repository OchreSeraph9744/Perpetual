import pygame
import os
import math
from enemy_base import Enemy
from utils import load_sprite_sheet

class Corewound(Enemy):
    def __init__(self, x, y, assets_path):
        animations = {
            'idle_right': load_sprite_sheet(os.path.join(assets_path, 'corewound.png'), 180),
            'idle_left': [pygame.transform.flip(f, True, False) for f in load_sprite_sheet(os.path.join(assets_path, 'corewound.png'), 180)],
            'attack_right': load_sprite_sheet(os.path.join(assets_path, 'corewound attack.png'), 180),
            'attack_left': [pygame.transform.flip(f, True, False) for f in load_sprite_sheet(os.path.join(assets_path, 'corewound attack.png'), 180)],
        }
        super().__init__(x, y, animations)
        self.speed = 120
        self.max_health = 80 # Increased from 40
        self.health = self.max_health
        self.explosion_range = 100
        self.explosion_damage = 30
        self.triggered = False
        self.animation_speed = 0.12

    def update(self, dt, player):
        # Handle knockback and interrupt explosion
        if self.knockback_vector.length() > 0.1:
            self.pos_x += self.knockback_vector.x
            self.pos_y += self.knockback_vector.y
            self.rect.x = int(self.pos_x)
            self.rect.y = int(self.pos_y)
            self.knockback_vector *= self.knockback_friction
            self.triggered = False # Cancel fuse on hit
            self.state = 'idle'
        else:
            self.knockback_vector = pygame.Vector2(0, 0)

        dx = player.rect.centerx - self.rect.centerx
        dy = player.rect.centery - self.rect.centery
        dist = math.sqrt(dx**2 + dy**2)

        if not self.triggered:
            if dist < 60:
                self.triggered = True
                self.state = 'attack'
                self.frame_index = 0
            elif dist > 5:
                dx /= dist
                dy /= dist
                self.pos_x += dx * self.speed * dt
                self.pos_y += dy * self.speed * dt
                
                # Constrain to ground
                if self.pos_y < 150: self.pos_y = 150
                if self.pos_y > 600 - self.rect.height: self.pos_y = 600 - self.rect.height
                if self.pos_x < 0: self.pos_x = 0
                if self.pos_x > 1440 - self.rect.width: self.pos_x = 1440 - self.rect.width
                
                self.rect.x = int(self.pos_x)
                self.rect.y = int(self.pos_y)
                self.direction = 'right' if dx > 0 else 'left'
        else:
            if self.state == 'attack' and self.frame_index == len(self.current_animation) - 1:
                self.explode(player)

        self.animate(dt)

    def explode(self, player):
        direction = pygame.Vector2(player.rect.center) - pygame.Vector2(self.rect.center)
        dist = direction.length()
        if dist < self.explosion_range:
            if dist > 0:
                direction = direction.normalize()
            else:
                direction = pygame.Vector2(0, -1)
            
            player.take_damage(self.explosion_damage, self.rect.center)
            player.apply_knockback(direction * 40) # Stronger knockback
            
        self.kill()
