# Perpetual

**Perpetual** is an action-packed 2D side-scrolling survival game built with Python and Pygame. Take control of the Stickman and survive endless waves of enemies in a dynamic, parallax-scrolling world.

## 🎮 Key Features

- **Wave Survival System**: Face increasingly difficult rounds of enemies.
- **Dynamic Enemy AI**:
  - **Floater**: Aggressive flying enemies that chase the player.
  - **Corewound**: Explosive enemies that join the fray from Wave 5 onwards.
- **Survival Mechanics**: Death system with health management and "Game Over" screen.
- **Restart System**: Quick restart functionality (press 'R') to keep the action going.
- **Parallax Scrolling**: Immersive background movement that follows the action.
- **Tactical Combat**: Directional attacks with knockback and smear-frame effects.

## ⌨️ Controls

- **WASD**: Movement
- **SPACE**: Attack
- **R**: Restart (after death)
- **ESC**: Exit Game

## 🛠️ Installation & Running

1. **Prerequisites**:
   - Python 3.x
   - Pygame library

2. **Install Dependencies**:
   ```bash
   pip install pygame
   ```

3. **Run the Game**:
   ```bash
   python main.py
   ```

## 📁 Project Structure

- `main.py`: Entry point and game loop.
- `player.py`: Player logic and animations.
- `enemy_base.py`: Shared enemy behavior.
- `floater.py`: Floater enemy implementation.
- `corewound.py`: Corewound (explosive) enemy implementation.
- `background.py`: Parallax background system.
- `utils.py`: Asset loading and sprite processing.
- `assets/`: Directory containing game sprites and backgrounds.

---
