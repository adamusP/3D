# Tkinter 3D Prototype

A small first-person 3D rendering experiment built with Python and Tkinter.

The project renders simple box geometry onto a `Canvas`, supports mouse-look camera control, basic WASD movement, jumping, crouching, collision against boxes, fullscreen toggling, and near-plane polygon clipping.

## Requirements

- Python 3
- Tkinter, included with most standard Python installs

## Run

```powershell
python main.py
```

On systems that use the Python launcher:

```powershell
py main.py
```

## Controls

- `W`, `A`, `S`, `D`: move
- Mouse: look around
- `Space`: jump
- `Left Shift`: crouch
- `F`: toggle fullscreen
- `Escape`: quit

## Files

- `main.py`: game loop, player movement, rendering, clipping, input handling
- `objects.py`: geometry primitives for dots, polygons, and boxes

## Current Limitations

- Rendering uses painter-style polygon sorting, so some overlapping faces can still draw in the wrong order.
- There is no depth buffer.
- Only box objects are supported.
- Physics and collision are prototype-level and not frame-time independent.
