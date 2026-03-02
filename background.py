import pygame
import os

class Background:
    def __init__(self, filename, screen_width, screen_height):
        # Using .convert() instead of .convert_alpha() for background (faster blitting)
        self.full_sheet = pygame.image.load(filename).convert()
        self.sheet_width, self.sheet_height = self.full_sheet.get_size()
        
        # Asset is 1440x6480. 1080 periodicity found. 6 frames total.
        self.frame_height = 1080
        self.frame_width = 1440
        self.num_frames = self.sheet_height // self.frame_height
        
        self.frames = []
        for i in range(self.num_frames):
            rect = pygame.Rect(0, i * self.frame_height, self.frame_width, self.frame_height)
            frame = self.full_sheet.subsurface(rect)
            # Scale height to 600, keep width 1440
            scaled_frame = pygame.transform.smoothscale(frame, (1440, 600))
            self.frames.append(scaled_frame)
            
        self.frame_index = 0
        self.animation_timer = 0
        self.animation_speed = 0.15
        
        self.world_width = 1440
        self.screen_width = screen_width
        self.screen_height = screen_height

    def update(self, dt):
        self.animation_timer += dt
        if self.animation_timer >= self.animation_speed:
            self.animation_timer = 0
            self.frame_index = (self.frame_index + 1) % self.num_frames

    def draw(self, surface, camera_offset_x):
        # Fixed: Background must move 1:1 with camera to feel like ground level
        # If multiplier is < 1.0, it feels like the character is walking in mud (parallax effect)
        parallax_x = -camera_offset_x
        
        current_frame = self.frames[self.frame_index]
        surface.blit(current_frame, (int(parallax_x), 0))
        
        # If we scroll past the edge, we might need to wrap or cap it
        # For now, let's just draw it at the parallax position
