import pygame

def load_sprite_sheet(filename, frame_height, frame_width=180):
    """
    Loads a vertical sprite sheet and splits it into individual frames.
    """
    try:
        sheet = pygame.image.load(filename).convert_alpha()
    except pygame.error as e:
        print(f"Unable to load image: {filename}")
        raise SystemExit(e)
    
    sheet_rect = sheet.get_rect()
    frames = []
    for y in range(0, sheet_rect.height, frame_height):
        rect = pygame.Rect(0, y, frame_width, frame_height)
        image = pygame.Surface(rect.size, pygame.SRCALPHA).convert_alpha()
        image.blit(sheet, (0, 0), rect)
        frames.append(image)
    return frames

def load_grid_sprite_sheet(filename, rows, cols, frame_width, frame_height):
    """
    Loads a grid-based sprite sheet and splits it into individual frames.
    """
    try:
        sheet = pygame.image.load(filename).convert_alpha()
    except pygame.error as e:
        print(f"Unable to load image: {filename}")
        raise SystemExit(e)
    
    frames = []
    for r in range(rows):
        for c in range(cols):
            rect = pygame.Rect(c * frame_width, r * frame_height, frame_width, frame_height)
            image = pygame.Surface(rect.size, pygame.SRCALPHA).convert_alpha()
            image.blit(sheet, (0, 0), rect)
            frames.append(image)
    return frames
