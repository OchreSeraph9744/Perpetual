import pygame
import math

class Enemy(pygame.sprite.Sprite):
    def __init__(self, x, y, animations):
        super().__init__()
        self.animations = animations
        self.state = 'idle'
        self.direction = 'right'
        
        
        # Calculate centers for each animation to prevent "snapping"
        self.anim_centers = {}
        for name, frames in self.animations.items():
            if frames:
                self.anim_centers[name] = self._get_anim_center(frames[0])
                
        # Initial image and rect
        self.state = 'idle'
        self.direction = 'right'
        self.current_animation = self.animations[f'idle_{self.direction}']
        self.frame_index = 0
        self.image = self.current_animation[self.frame_index]
        self.rect = self.image.get_rect(topleft=(x, y))
        
        # Float positions for smooth movement
        self.pos_x = float(self.rect.x)
        self.pos_y = float(self.rect.y)
        
        self.animation_speed = 0.1
        self.animation_timer = 0
        self.speed = 100 
        self.max_health = 100
        self.health = self.max_health
        self.knockback_vector = pygame.Vector2(0, 0)
        self.knockback_friction = 0.9
        self.attack_cooldown = 0

    def _get_anim_center(self, image):
        """Calculates the average horizontal center of non-transparent pixels."""
        w, h = image.get_size()
        pixel_count = 0
        sum_x = 0
        # Sample for performance (every 2nd pixel)
        for x in range(0, w, 2):
            for y in range(0, h, 2):
                if image.get_at((x, y)).a > 20:
                    sum_x += x
                    pixel_count += 1
        return sum_x / pixel_count if pixel_count > 0 else w // 2

    def take_damage(self, amount, source_pos):
        self.health -= amount
        # Interrupt attack on damage
        self.state = 'idle'
        self.frame_index = 0
        
        direction = pygame.Vector2(self.rect.center) - pygame.Vector2(source_pos)
        if direction.length() > 0:
            direction = direction.normalize()
        self.apply_knockback(direction * 20)
        if self.health <= 0:
            self.kill()

    def apply_knockback(self, vector):
        self.knockback_vector = pygame.Vector2(vector)

    def update_base(self, dt):
        # Handle knockback
        if self.knockback_vector.length() > 0.1:
            self.pos_x += self.knockback_vector.x
            self.pos_y += self.knockback_vector.y
            
            # Constrain to ground (feet safe from sky)
            if self.pos_y < 150: self.pos_y = 150
            if self.pos_y > 600 - self.rect.height: self.pos_y = 600 - self.rect.height
            
            self.rect.x = int(self.pos_x)
            self.rect.y = int(self.pos_y)
            self.knockback_vector *= self.knockback_friction
        else:
            self.knockback_vector = pygame.Vector2(0, 0)

        if self.attack_cooldown > 0:
            self.attack_cooldown -= dt

    def animate(self, dt):
        anim_key = f'{self.state}_{self.direction}'
        if anim_key not in self.animations:
            anim_key = f'idle_right' # Fallback
            
        self.current_animation = self.animations[anim_key]
        
        self.animation_timer += dt
        if self.animation_timer >= self.animation_speed:
            self.animation_timer = 0
            self.frame_index += 1
            if self.frame_index >= len(self.current_animation):
                self.on_animation_end()
            else:
                self.image = self.current_animation[self.frame_index]

    def on_animation_end(self):
        self.frame_index = 0
        self.image = self.current_animation[self.frame_index]

    def draw(self, surface, camera_offset_x):
        screen_x = self.pos_x - camera_offset_x
        
        # Apply alignment offset
        anim_key = f'{self.state}_{self.direction}'
        if anim_key not in self.anim_centers: anim_key = 'idle_right'
        current_center = self.anim_centers.get(anim_key, 90)
        alignment_offset = 90 - current_center
        
        surface.blit(self.image, (int(screen_x + alignment_offset), int(self.pos_y)))
        
        # Health bar
        bar_width = 50
        bar_height = 6
        x = screen_x + self.rect.width // 2 - bar_width // 2
        y = self.rect.top - 10
        pygame.draw.rect(surface, (100, 0, 0), (x, y, bar_width, bar_height))
        health_ratio = max(0, self.health / self.max_health)
        pygame.draw.rect(surface, (0, 200, 0), (x, y, int(health_ratio * bar_width), bar_height))
        pygame.draw.rect(surface, (200, 200, 200), (x, y, bar_width, bar_height), 1)

    def is_target_in_front(self, target_rect):
        diff_x = target_rect.centerx - self.rect.centerx
        if self.direction == 'right' and diff_x > 0: return True
        if self.direction == 'left' and diff_x < 0: return True
        return False
