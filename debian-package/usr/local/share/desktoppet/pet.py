#!/usr/bin/env python3
"""
Desktop pet application using Tkinter.
"""

import argparse
import random
import sys
import tkinter as tk
from tkinter import messagebox

# Pet configurations
PETS = {
    'pet_1': {
        'idle': 'pet_1.gif',
        'walk': 'pet_1_walk.gif',
        'name': 'Pet 1'
    },
    'pet_2': {
        'idle': 'pet_2.gif',
        'walk': 'pet_2_walk.gif',
        'name': 'Pet 2'
    },
    'pet_3': {
        'idle': 'pet_3.gif',
        'walk': 'pet_3_walk.gif',
        'name': 'Pet 3'
    }
}

class DesktopPet(tk.Tk):  # pylint: disable=too-many-instance-attributes
    """
    A desktop pet window that displays an animated GIF and can be dragged around.
    """

    def __init__(self, pet_type='pet_1'):
        super().__init__()

        # Store pet type and configuration
        if pet_type not in PETS:
            messagebox.showerror("Error", f"Invalid pet type: {pet_type}")
            sys.exit(1)
        
        self.pet_type = pet_type
        self.pet_config = PETS[pet_type]

        self.title(self.pet_config['name'])
        self.overrideredirect(True)  # Remove window decorations
        self.wm_attributes("-topmost", True)  # Always on top

        # Load animated GIF frames for idle and walking
        try:
            self.idle_frames = []
            self.load_frames(self.pet_config['idle'], self.idle_frames)
            self.walk_frames = []
            self.load_frames(self.pet_config['walk'], self.walk_frames)
            self.frame_index = 0
            self.current_frames = self.idle_frames
        except (tk.TclError, ValueError) as exc:
            messagebox.showerror("Error", f"Unable to load animation file: {exc}")
            sys.exit(1)

        # Create label to display animation
        self.label = tk.Label(self, bg="white", bd=0)
        self.label.pack()

        # Get screen dimensions
        self.screen_width = self.winfo_screenwidth()
        self.screen_height = self.winfo_screenheight()

        # Get screen dimensions for calculating scale
        self.screen_width = self.winfo_screenwidth()
        self.screen_height = self.winfo_screenheight()

        # Pet dimensions from first frame of idle animation
        original_width = self.idle_frames[0].width()
        original_height = self.idle_frames[0].height()

        # Calculate scale factor based on screen size
        # Aim for pet to be at most 1/6 of screen height or width
        width_scale = self.screen_width / (original_width * 6)
        height_scale = self.screen_height / (original_height * 6)
        self.scale_factor = min(width_scale, height_scale)

        # Apply the scaling
        self.pet_width = int(original_width * self.scale_factor)
        self.pet_height = int(original_height * self.scale_factor)

        # Resize frames accordingly
        if self.scale_factor < 1:
            subsample_factor = int(1 / self.scale_factor)
            self.idle_frames = [
                frame.subsample(subsample_factor)
                for frame in self.idle_frames
            ]
            self.walk_frames = [
                frame.subsample(subsample_factor)
                for frame in self.walk_frames
            ]
        elif self.scale_factor > 1:
            zoom_factor = int(self.scale_factor)
            self.idle_frames = [
                frame.zoom(zoom_factor)
                for frame in self.idle_frames
            ]
            self.walk_frames = [
                frame.zoom(zoom_factor)
                for frame in self.walk_frames
            ]

        # Initial position at bottom with random x and y movement range
        self.pet_x = random.randint(0, max(0, self.screen_width - self.pet_width))
        self.pet_y = random.randint(self.screen_height - self.pet_height - 50, self.screen_height - self.pet_height)
        self.fixed_y = self.pet_y
        self.geometry(f"{self.pet_width}x{self.pet_height}+{self.pet_x}+{self.pet_y}")

        # Dragging variables
        self.dragging = False
        self.offset_x = 0
        self.offset_y = 0

        # Movement variables
        self.step = 3
        self.delta_x = self.step if random.choice([True, False]) else -self.step
        self.delta_y = 1  # small vertical movement step
        self.delta_y_direction = 1  # 1 for down, -1 for up
        self.pause_counter = 0
        self.saved_delta_x = self.delta_x
        self.saved_delta_y = self.delta_y * self.delta_y_direction

        # Create context menu
        self.context_menu = tk.Menu(self, tearoff=0)
        
        # Create pet selection submenu
        self.pet_menu = tk.Menu(self.context_menu, tearoff=0)
        for pet_id, pet_info in PETS.items():
            self.pet_menu.add_command(
                label=pet_info['name'],
                command=lambda p=pet_id: self.change_pet(p)
            )
        
        self.context_menu.add_cascade(label="Change Pet", menu=self.pet_menu)
        self.movement_index = self.context_menu.index("end") + 1
        self.context_menu.add_command(label="Stay Still", command=self.toggle_movement)
        self.context_menu.add_separator()
        self.context_menu.add_command(label="Close", command=self.quit)

        # Movement state
        self.is_moving = True

        # Bind mouse events for dragging and context menu
        self.label.bind("<ButtonPress-1>", self.on_button_press)
        self.label.bind("<B1-Motion>", self.on_motion_notify)
        self.label.bind("<ButtonRelease-1>", self.on_button_release)
        self.label.bind("<Button-3>", self.show_context_menu)

        # Start animation and movement loops
        self.animate()
        self.move_pet()

    def load_frames(self, gif_path, frames_list):
        """
        Load all frames of the animated GIF into the provided list.
        """
        frame_index = 0
        while True:
            try:
                format_str = f"gif -index {frame_index}"
                frame = tk.PhotoImage(file=gif_path, format=format_str)
                frames_list.append(frame)
                frame_index += 1
            except tk.TclError:
                break
        if not frames_list:
            raise ValueError(f"No frames loaded from {gif_path}")

    def animate(self):
        """
        Update the label image to the next frame in the animation.
        """
        if self.current_frames:
            self.label.config(image=self.current_frames[self.frame_index])
            self.frame_index = (self.frame_index + 1) % len(self.current_frames)
        self.after(50, self.animate)  # 50 ms delay between frames

    def on_button_press(self, event):
        """
        Handle mouse button press event to start dragging.
        """
        self.dragging = True
        self.offset_x = event.x_root - self.winfo_x()
        self.offset_y = event.y_root - self.winfo_y()

    def on_motion_notify(self, event):
        """
        Handle mouse motion event to drag the window.
        """
        if self.dragging:
            new_x = event.x_root - self.offset_x
            new_x = max(0, min(self.screen_width - self.pet_width, new_x))
            self.pet_x = new_x
            new_y = event.y_root - self.offset_y
            new_y = max(0, min(self.screen_height - self.pet_height, new_y))
            self.pet_y = new_y
            self.geometry(f"+{self.pet_x}+{self.pet_y}")

    def on_button_release(self, _event):
        """
        Handle button release event to stop dragging.
        """
        self.dragging = False
        # Resume movement with the saved direction if movement is enabled
        if self.is_moving:
            self.delta_x = self.saved_delta_x
            self.delta_y = self.saved_delta_y

    def show_context_menu(self, event):
        """
        Display the context menu at the current mouse position.
        """
        try:
            # Update the "Stay Still" menu item text based on current state
            self.context_menu.entryconfigure(
                self.movement_index,
                label="Start Moving" if not self.is_moving else "Stay Still"
            )
            self.context_menu.tk_popup(event.x_root, event.y_root)
        finally:
            self.context_menu.grab_release()

    def change_pet(self, new_pet_type):
        """
        Change the current pet's appearance to a different pet type.
        """
        if new_pet_type == self.pet_type:
            return

        old_frames = self.current_frames  # Remember which animation was playing
        
        self.pet_type = new_pet_type
        self.pet_config = PETS[new_pet_type]
        
        # Load new animations
        try:
            # Load new frames
            new_idle_frames = []
            self.load_frames(self.pet_config['idle'], new_idle_frames)
            new_walk_frames = []
            self.load_frames(self.pet_config['walk'], new_walk_frames)
            
            # Calculate new dimensions and scale factor
            original_width = new_idle_frames[0].width()
            original_height = new_idle_frames[0].height()

            # Calculate scale factor based on screen size
            width_scale = self.screen_width / (original_width * 6)
            height_scale = self.screen_height / (original_height * 6)
            new_scale = min(width_scale, height_scale)

            # Update window dimensions
            self.pet_width = int(original_width * new_scale)
            self.pet_height = int(original_height * new_scale)
            self.scale_factor = new_scale

            # Scale the new frames
            if new_scale < 1:
                subsample_factor = int(1 / new_scale)
                new_idle_frames = [frame.subsample(subsample_factor) for frame in new_idle_frames]
                new_walk_frames = [frame.subsample(subsample_factor) for frame in new_walk_frames]
            elif new_scale > 1:
                zoom_factor = int(new_scale)
                new_idle_frames = [frame.zoom(zoom_factor) for frame in new_idle_frames]
                new_walk_frames = [frame.zoom(zoom_factor) for frame in new_walk_frames]

            # Update the frames
            self.idle_frames = new_idle_frames
            self.walk_frames = new_walk_frames
            
            # Update window size
            self.geometry(f"{self.pet_width}x{self.pet_height}+{self.pet_x}+{self.pet_y}")
            
            # Set current animation based on previous state
            self.current_frames = self.walk_frames if old_frames == self.walk_frames else self.idle_frames
            self.frame_index = 0
            
            # Update window title
            self.title(self.pet_config['name'])
            
            # Update the label with the new frame
            self.label.config(image=self.current_frames[self.frame_index])
            
        except (tk.TclError, ValueError) as exc:
            messagebox.showerror("Error", f"Unable to load animation file for {self.pet_config['name']}: {exc}")
            return

    def toggle_movement(self):
        """
        Toggle between moving and staying still.
        """
        self.is_moving = not self.is_moving
        if not self.is_moving:
            # Save current movement values and stop movement
            self.saved_delta_x = self.delta_x
            self.saved_delta_y = self.delta_y
            self.delta_x = 0
            self.delta_y = 0
        else:
            # Restore movement
            self.delta_x = self.saved_delta_x
            self.delta_y = self.saved_delta_y

    def move_pet(self):  # pylint: disable=too-many-branches
        """
        Automatically move the pet horizontally and vertically if not dragging.
        Includes random pausing where the pet stops and switches to idle animation.
        """
        if not self.dragging and self.is_moving:
            if self.pause_counter > 0:
                # Pausing: stop movement and show idle animation
                self.pause_counter -= 1
                self.delta_x = 0
                self.delta_y = 0
                if self.current_frames != self.idle_frames:
                    self.current_frames = self.idle_frames
                    self.frame_index = 0  # Reset animation
                if self.pause_counter == 0:
                    # Resume movement
                    self.delta_x = self.saved_delta_x
                    self.delta_y = abs(self.saved_delta_y)
                    self.delta_y_direction = 1 if self.saved_delta_y > 0 else -1
                self.geometry(f"+{self.pet_x}+{self.pet_y}")
            else:
                # Normal movement
                # Horizontal movement
                new_x = self.pet_x + self.delta_x
                if new_x < 0:
                    new_x = 0
                    self.delta_x = -self.delta_x
                elif new_x > self.screen_width - self.pet_width:
                    new_x = self.screen_width - self.pet_width
                    self.delta_x = -self.delta_x
                self.pet_x = new_x

                # Vertical movement (small up and down, clamped to screen)
                new_y = self.pet_y + self.delta_y * self.delta_y_direction
                if new_y < 0:
                    new_y = 0
                    self.delta_y_direction = 1
                elif new_y > self.screen_height - self.pet_height:
                    new_y = self.screen_height - self.pet_height
                    self.delta_y_direction = -1
                self.pet_y = new_y

                # Switch to walk animation if moving horizontally
                if self.delta_x != 0:
                    if self.current_frames != self.walk_frames:
                        self.current_frames = self.walk_frames
                        self.frame_index = 0  # Reset animation
                else:
                    if self.current_frames != self.idle_frames:
                        self.current_frames = self.idle_frames
                        self.frame_index = 0  # Reset animation

                self.geometry(f"+{self.pet_x}+{self.pet_y}")

                # Randomly decide to pause (1% chance per move)
                if random.random() < 0.01:
                    self.pause_counter = random.randint(40, 160)  # 2 to 8 seconds at 50ms intervals
                    self.saved_delta_x = self.delta_x
                    self.saved_delta_y = self.delta_y * self.delta_y_direction
                    self.delta_x = 0
                    self.delta_y = 0
                    self.current_frames = self.idle_frames
                    self.frame_index = 0  # Reset animation
                else:
                    # Resume if pause just ended (but since pause_counter == 0, this is normal)
                    pass
        self.after(50, self.move_pet)  # Repeat every 50 ms

def main():
    """
    Run the application main loop with command line arguments.
    """
    parser = argparse.ArgumentParser(description='Desktop Pet Application')
    parser.add_argument('--pet', type=str, choices=list(PETS.keys()),
                      default='pet_1', help='Choose which pet to display')
    args = parser.parse_args()

    try:
        pet = DesktopPet(pet_type=args.pet)
        pet.mainloop()
    except KeyboardInterrupt:
        print("\nProgram interrupted by user")
    except Exception as exc:  # pylint: disable=broad-exception-caught
        print(f"Error occurred during runtime: {exc}")

if __name__ == "__main__":
    main()