# Desktop Pet Application

This is a desktop pet application written in Python using Tkinter. It displays an animated cat pet on your desktop that can be dragged around, auto-moves horizontally with vertical oscillation, and has idle, walking, and grabbed animations.

## Features

- Animated GIF display with multiple animations:
  - Banana Cat (pet_1)
  - Apple Cat (pet_2)
  - Maxwell Cat (pet_3)
- Drag and drop support with grabbed animation
- Auto-movement horizontally with vertical oscillation
- Random pauses with idle animation
- Always-on-top, transparent window
- Quick access via desktop icon and executable script

## Requirements

- Python 3.x
- Tkinter (usually included with Python)

## Usage

Run the application with:

```bash
python3 pet.py
```

To stop the application, use:

```bash
pkill -f "python3 pet.py"
```

## License

This project is licensed under the MIT License. See the LICENSE file for details.
