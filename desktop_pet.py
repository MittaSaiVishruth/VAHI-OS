import tkinter as tk
from PIL import Image, ImageTk
import random
import os
import pyttsx3
import threading # Used so audio doesn't freeze the animation frames


class DesktopPet:
    def __init__(self):
        self.window = tk.Tk()
        
        # 1. Force borderless layout & highest layering window system
        self.window.overrideredirect(True)
        self.window.wm_attributes('-topmost', True)
        
        # 2. Strict window background keying setup for Windows OS
        self.TRANS_COLOR = '#00ff00'
        self.window.config(bg=self.TRANS_COLOR)
        self.window.wm_attributes('-transparentcolor', self.TRANS_COLOR)

        # Sprite sheet metrics
        self.COLS = 6
        self.ROWS = 2
        
        # 3. SET DESIRED SIZE HERE (Shrunk down to 75x75 pixels)
        self.TARGET_WIDTH = 60
        self.TARGET_HEIGHT = 81

        # Asset mappings
        self.animations = {
            "IDLE": "idle.png",
            "WALK": "walk.png",
            "SLEEPING": "sleeping.png",
            "LAPTOP": "laptop.png"
        }
        self.frames = {state: [] for state in self.animations}
        self.load_all_sprite_sheets()

        # State configurations
        self.current_state = "IDLE"
        self.frame_index = 0
        self.direction = 1
        
        # Centered floor positioning setup
        self.x = 500
        self.y = self.window.winfo_screenheight() - self.TARGET_HEIGHT - 50
        
        # Build UI displaying panel
        self.label = tk.Label(self.window, bd=0, bg=self.TRANS_COLOR)
        self.label.pack()

        # Mouse event triggers
        self.label.bind("<Button-1>", self.start_drag)
        self.label.bind("<B1-Motion>", self.drag)
        self.label.bind("<ButtonRelease-1>", self.stop_drag)

        # Loop startups
        self.update_position()
        self.update_animation()
        self.change_state()

    def load_all_sprite_sheets(self):
        for state, filename in self.animations.items():
            if not os.path.exists(filename):
                print(f"Error: Missing image file '{filename}' in folder!")
                continue
                
            sheet = Image.open(filename).convert("RGBA")
            sheet_w, sheet_h = sheet.size
            
            # Slice frame size configurations
            orig_frame_width = sheet_w // self.COLS
            orig_frame_height = sheet_h // self.ROWS
            
            for row in range(self.ROWS):
                for col in range(self.COLS):
                    left = col * orig_frame_width
                    top = row * orig_frame_height
                    right = left + orig_frame_width
                    bottom = top + orig_frame_height
                    
                    # Crop out frame
                    frame_img = sheet.crop((left, top, right, bottom))
                    
                    # 4. FIXING RESIZING & TRANSPARENCY
                    # Shrink image frame cleanly down to size bounds
                    frame_img = frame_img.resize((self.TARGET_WIDTH, self.TARGET_HEIGHT), Image.Resampling.NEAREST)
                    
                    # Force all variations of dirty green background pixels to be #00FF00
                    # This completely cleans up any anti-aliased green edge halo bleeding!
                    data = frame_img.getdata()
                    new_data = []
                    for item in data:
                        # If a pixel looks mostly green, force it to absolute transparent key color
                        if item[1] > 180 and item[0] < 100 and item[2] < 100:
                            new_data.append((0, 255, 0, 255))
                        else:
                            new_data.append(item)
                    frame_img.putdata(new_data)
                    
                    self.frames[state].append(ImageTk.PhotoImage(frame_img))

    def update_animation(self):
        state_frames = self.frames[self.current_state]
        if state_frames:
            self.frame_index = (self.frame_index + 1) % len(state_frames)
            self.label.configure(image=state_frames[self.frame_index])
        self.window.after(150, self.update_animation)

    def apply_gravity(self):
        screen_height = self.window.winfo_screenheight()
        floor_level = screen_height - self.TARGET_HEIGHT - 50 # 50px offset taskbar padding
        
        if not hasattr(self, 'is_dragging') or not self.is_dragging:
            if self.y < floor_level:
                self.y += 10
                if self.y > floor_level:
                    self.y = floor_level

    def update_position(self):
        self.apply_gravity()
        screen_width = self.window.winfo_screenwidth()
        
        if self.current_state == "WALK":
            self.x += (2 * self.direction)
            if self.x > (screen_width - self.TARGET_WIDTH):
                self.direction = -1
            elif self.x < 0:
                self.direction = 1
                
        self.window.geometry(f"{self.TARGET_WIDTH}x{self.TARGET_HEIGHT}+{self.x}+{self.y}")
        self.window.after(50, self.update_position)

    def change_state(self):
        states = ["IDLE", "WALK", "SLEEPING", "LAPTOP"]
        self.current_state = random.choice(states)
        self.frame_index = 0
        self.window.after(random.randint(3000, 7000), self.change_state)

    def start_drag(self, event):
        self.is_dragging = True
        self.drag_x = event.x
        self.drag_y = event.y

    def drag(self, event):
        self.x = self.window.winfo_x() + (event.x - self.drag_x)
        self.y = self.window.winfo_y() + (event.y - self.drag_y)
        self.window.geometry(f"+{self.x}+{self.y}")
        
    def stop_drag(self, event):
        self.is_dragging = False

    def run(self):
        self.window.mainloop()

if __name__ == "__main__":
    pet = DesktopPet()
    pet.run()
