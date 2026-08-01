import tkinter as tk
import random
import json
import os
from PIL import Image, ImageTk

# --- Constants & Configuration Loading ---
CONFIG_FILE = "JSON_Config.json"
BASE_DIR = os.path.abspath(os.path.dirname(__file__))

def load_config():
    """Loads settings with robust error handling for missing, empty, or renamed JSON files."""
    fallback_config = {
        "spriteSettings": {"frameWidth": 128, "frameHeight": 128, "scaleFactor": 1.0, "chromaKey": "#00FF00"},
        "movement": {"runSpeed": 60, "idleDurationRange": [2000, 5000], "walkDurationRange": [3000, 6000]},
        "animations": {
            "idle": {"sheet": "idle_sheet.png", "frameCount": 16, "grid": [4, 4], "frameRate": 8},
            "run_right": {"sheet": "walk_sheet.png", "frameCount": 8, "grid": [1, 8], "frameRate": 10}
        }
    }
    
    # Check regular name and alternative name seen in logs
    possible_names = [CONFIG_FILE, "JSON_Config.json"]
    config_path = None
    
    for name in possible_names:
        p = os.path.join(BASE_DIR, name)
        if os.path.exists(p):
            config_path = p
            break
            
    if not config_path:
        print("Notice: Configuration file not found. Using default standard settings.")
        return fallback_config

    try:
        with open(config_path, 'r') as f:
            return json.load(f)
    except (json.JSONDecodeError, PermissionError):
        print("Notice: Configuration file is empty or invalid. Bypassing and using default standard settings.")
        return fallback_config

CONFIG = load_config()
SPRITE_W = CONFIG['spriteSettings']['frameWidth']
SPRITE_H = CONFIG['spriteSettings']['frameHeight']
SCALE = CONFIG['spriteSettings']['scaleFactor']
CHROMA_KEY = CONFIG['spriteSettings']['chromaKey']

# --- Pet State Machine ---
STATE_IDLE = 0
STATE_RUN_RIGHT = 1
STATE_RUN_LEFT = 2

class DesktopPet:
    def __init__(self):
        self.window = tk.Tk()
        
        # Configure window: borderless, always on top
        self.window.overrideredirect(True)
        self.window.attributes('-topmost', True)
        self.window.wm_attributes('-transparentcolor', CHROMA_KEY)

        self.state = STATE_IDLE
        self.config = CONFIG
        
        self.canvas = tk.Canvas(self.window, width=SPRITE_W * SCALE, height=SPRITE_H * SCALE, 
                                bg=CHROMA_KEY, highlightthickness=0)
        self.canvas.pack()

        self.animation_db = {}
        self.load_all_animations()

        # Center the pet initially
        screen_width = self.window.winfo_screenwidth()
        screen_height = self.window.winfo_screenheight()
        self.x = screen_width // 2
        self.y = screen_height - int(SPRITE_H * SCALE) - 50 # Sits near bottom taskbar
        self.target_x = self.x
        self.run_speed = CONFIG['movement']['runSpeed']

        # Setup initial state
        self.current_animation = self.animation_db['idle']
        self.frame_index = 0
        self.sprite_id = self.canvas.create_image(0, 0, image=self.current_animation[0], anchor='nw')

        # Start loops
        self.window.after(0, self.update_animation)
        self.window.after(1000, self.update_state_machine)
        self.window.mainloop()

    def find_asset_path(self, sheet_path):
        """Checks root directory and ASSETS subfolders for the image file."""
        # Try root
        path = os.path.join(BASE_DIR, sheet_path)
        if os.path.exists(path):
            return path
        # Try uppercase ASSETS folder
        path = os.path.join(BASE_DIR, "ASSETS", sheet_path)
        if os.path.exists(path):
            return path
        # Try lowercase assets folder
        path = os.path.join(BASE_DIR, "assets", sheet_path)
        if os.path.exists(path):
            return path
        return None

    def load_animation_sheet(self, sheet_path, frame_count, grid_layout, flip_horizontal=False):
        full_path = self.find_asset_path(sheet_path)
        
        # Fallback placeholder if image completely missing
        if not full_path:
            print(f"Warning: Missing sprite sheet '{sheet_path}' in root or ASSETS folder. Creating a placeholder.")
            img = Image.new('RGBA', (SPRITE_W * grid_layout[1], SPRITE_H * grid_layout[0]), (0, 255, 0, 255))
        else:
            img = Image.open(full_path).convert('RGBA')

        rows, cols = grid_layout
        frames = []
        for r in range(rows):
            for c in range(cols):
                if len(frames) >= frame_count: break
                left = c * SPRITE_W
                top = r * SPRITE_H
                right = left + SPRITE_W
                bottom = top + SPRITE_H
                
                frame = img.crop((left, top, right, bottom))
                if flip_horizontal:
                    frame = frame.transpose(Image.FLIP_LEFT_RIGHT)
                frame = frame.resize((int(SPRITE_W * SCALE), int(SPRITE_H * SCALE)), Image.NEAREST)
                frames.append(ImageTk.PhotoImage(frame))
        return frames

    def load_all_animations(self):
        # Load regular idle and right animations
        if 'idle' in self.config['animations']:
            anim = self.config['animations']['idle']
            self.animation_db['idle'] = self.load_animation_sheet(anim['sheet'], anim['frameCount'], anim['grid'])
            
        if 'run_right' in self.config['animations']:
            anim = self.config['animations']['run_right']
            self.animation_db['run_right'] = self.load_animation_sheet(anim['sheet'], anim['frameCount'], anim['grid'])
            # Generate the left animation automatically by flipping the right one
            self.animation_db['run_left'] = self.load_animation_sheet(anim['sheet'], anim['frameCount'], anim['grid'], flip_horizontal=True)

    def update_animation(self):
        # Prevent crash if an animation fails to load properly
        if not self.current_animation:
            return

        self.frame_index = (self.frame_index + 1) % len(self.current_animation)
        self.canvas.itemconfig(self.sprite_id, image=self.current_animation[self.frame_index])
        
        fps_key = 'idle' if self.state == STATE_IDLE else 'run_right'
        frame_delay = int(1000 / self.config['animations'][fps_key]['frameRate'])
        
        # Movement physics updates
        if self.state == STATE_RUN_RIGHT:
            if self.x < self.target_x:
                self.x += (self.run_speed / (1000 / frame_delay))
                if self.x > self.target_x: self.x = self.target_x
            else:
                self.state = STATE_IDLE
                self.current_animation = self.animation_db['idle']
                
        elif self.state == STATE_RUN_LEFT:
            if self.x > self.target_x:
                self.x -= (self.run_speed / (1000 / frame_delay))
                if self.x < self.target_x: self.x = self.target_x
            else:
                self.state = STATE_IDLE
                self.current_animation = self.animation_db['idle']

        self.window.geometry(f"+{int(self.x)}+{int(self.y)}")
        self.window.after(frame_delay, self.update_animation)

    def update_state_machine(self):
        screen_width = self.window.winfo_screenwidth()
        max_bounds = int(screen_width - (SPRITE_W * SCALE))
        
        if self.state == STATE_IDLE:
            if random.random() < 0.40: # 40% chance to move
                # Safely select ANY spot across the entire screen width
                if max_bounds > 0:
                    self.target_x = random.randint(0, max_bounds)
                    
                    # Set walking state and direction sprite based on target destination
                    if self.target_x > self.x:
                        self.state = STATE_RUN_RIGHT
                        self.current_animation = self.animation_db['run_right']
                    else:
                        self.state = STATE_RUN_LEFT
                        self.current_animation = self.animation_db['run_left']
                        
                    self.frame_index = 0
                next_check_delay = random.randint(*self.config['movement']['walkDurationRange'])
            else:
                self.state = STATE_IDLE
                self.current_animation = self.animation_db['idle']
                next_check_delay = random.randint(*self.config['movement']['idleDurationRange'])
        else:
            # If already moving, check back soon to see if state needs to change
            next_check_delay = 500 

        self.window.after(next_check_delay, self.update_state_machine)

if __name__ == "__main__":
    DesktopPet()