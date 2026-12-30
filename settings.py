import os
import sys

# Define fixed virtual constants (native 1:1 40px sprites, bigger scale!)
CELL_SIZE = 40
CELL_NUMBER = 14
FRAMERATE = 60

# Virtual dimensions the game logic thinks it has (560x560 -> 43% larger sprites!)
VIRTUAL_WIDTH = CELL_NUMBER * CELL_SIZE   # 560
VIRTUAL_HEIGHT = CELL_NUMBER * CELL_SIZE  # 560

# Responsive swipe threshold (in virtual board pixels)
SWIPE_THRESHOLD = 18

# Colors
COLOR_BG = (40, 40, 40)
COLOR_GRASS = (167, 209, 61)
COLOR_VIRTUAL = (175, 215, 70)
COLOR_SCORE_TEXT = (56, 74, 12)
COLOR_RED = (255, 60, 60)
COLOR_WHITE = (255, 255, 255)

def resource_path(relative_path):
    """Get absolute path to resource, works for dev and for PyInstaller / Buildozer."""
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base_path, relative_path)
