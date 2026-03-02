import pygame
import os
import math
from enemy_base import Enemy
from utils import load_sprite_sheet

class Floater(Enemy):
    def __init__(self, x, y, assets_path):
        animations = {
            'idle_right': load_sprite_sheet(os.path.join(assets_path, 'floater_idle_right.png'), 180),
            'idle_left': [pygame.transform.flip(f, True, False) for f in load_sprite_sheet(os.path.join(assets_path, 'floater_idle_right.png'), 180)],
            'attack_right': load_sprite_sheet(os.path.join(assets_path, 'floater_attack_right.png'), 180),
            'attack_left': [pygame.transform.flip(f, True, False) for f in load_sprite_sheet(os.path.join(assets_path, 'floater_attack_right.png'), 180)],
        }
        super().__init__(x, y, animations)
        self.attack_range = 60
        self.smear_frames = [4, 5]
        self.has_hit_this_attack = False

    def update(self, dt, player):
        self.update_base(dt)

        if self.state != 'attack':
            dx = player.rect.centerx - self.rect.centerx
            dy = player.rect.centery - self.rect.centery
            dist = math.sqrt(dx**2 + dy**2)
            
            if dist < self.attack_range and self.attack_cooldown <= 0:
                if self.is_target_in_front(player.rect):
                    self.state = 'attack'
                    self.frame_index = 0
                    self.has_hit_this_attack = False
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
        
        if self.state == 'attack' and self.frame_index in self.smear_frames and not self.has_hit_this_attack:
            if self.rect.colliderect(player.rect) and self.is_target_in_front(player.rect):
                player.take_damage(10, self.rect.center)
                self.has_hit_this_attack = True

        self.animate(dt)

    def on_animation_end(self):
        if self.state == 'attack':
            self.state = 'idle'
            self.attack_cooldown = 1.0
        self.frame_index = 0
