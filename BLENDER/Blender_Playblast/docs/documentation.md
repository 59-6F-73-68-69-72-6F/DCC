# Blender Playblast

Viewport playblast add-on for Blender. Renders the current 3D viewport as a PNG image sequence into a timestamped folder.

## Overview
- **Name:** Playblast (`__init__.py`)
- **Author:** Rudy Leti
- **Version:** 1.0.0
- **Blender:** 5.3.0+
- **Location:** `3D Viewport > Sidebar > Animation`
- **Category:** Animation

## Features
- Renders an OpenGL viewport playblast frame-by-frame (`render.opengl`, still images).
- Saves PNG frames to a user-selected output directory.
- Creates a timestamped subfolder per run: `playblast_YYYY-MM-DD_HH-MM-SS/`.
- Frame naming: `playblast_####.png` (zero-padded frame number).
- Configurable frame range and resolution percentage.
- Syncs initial frame range from the active scene on first panel draw.
- Temporarily disables global undo during rendering to reduce memory pressure on long sequences.
- Clears unused, non-packed image datablocks after each frame (keeps `Render Result` and `Viewer Node`).
- Restores scene/render/undo settings after rendering.

## Project Structure
```text
Blender_Playblast/
├── __init__.py          # Add-on metadata and registration entry point
├── playblast_logic.py   # Rendering logic (UI-independent)
├── playblast_ui.py      # Blender UI: properties, operator, panel
└── docs/
    └── documentation.md # This documentation
```

## Installation
1. Copy the `Blender_Playblast` folder into your Blender add-ons directory (or install it as a compatible add-on package).
2. Enable **Playblast** in Blender's add-on preferences.
3. Open `3D Viewport > Sidebar (N) > Animation > Playblast`.

## Usage
1. Set **Folder** to an existing output directory.
2. Set **Resolution** (1-100%, viewport render resolution percentage).
3. Set **Start** / **End** frame range.
4. Click **Create Playblast**.

Output example:
```text
<output_dir>/
└── playblast_2026-12-30_12-34-56/
    ├── playblast_0001.png
    ├── playblast_0002.png
    └── ...
```

## Module Reference

### `__init__.py`
- Defines `bl_info` add-on metadata.
- Ensures the add-on directory is on `sys.path`.
- `register()` / `unregister()` delegate to `playblast_ui` (and removes the directory from `sys.path` on unregister).

### `playblast_ui.py`
Blender UI layer.

**WindowManager properties (registered on startup)**
- `playblast_output_path` (`StringProperty`, `DIR_PATH`): output directory.
- `playblast_resolution` (`IntProperty`, 1-100, default 100): render resolution percentage.
- `frame_start` / `frame_end` (`IntProperty`, default 1/250, min -100): playblast frame range.
- `playblast_range_synced` (`BoolProperty`): one-time flag used to sync range from the scene.

`register_properties()` registers all five properties on startup, and `unregister_properties()` deletes all five (including `playblast_resolution`) when the add-on is disabled.

**Operator**
- `PLAYBLAST_OT_Create` (`playblast.create`, "Create Playblast")
  - Validates that an output folder is selected and exists.
  - Calls `PlayblastLogic.make_playblast(output_path, frame_start, frame_end, resolution)`.
  - Reports success or an input error to the user.

**Panel**
- `PLAYBLAST_PT_Panel` (`VIEW_3D` sidebar, region `UI`, category `Animation`)
  - On first draw, copies `scene.frame_start` / `scene.frame_end` into window-manager properties.
  - Ensures `frame_end` is greater than `frame_start`.
  - Exposes Folder, Resolution, Start/End, and the Create Playblast button.

### `playblast_logic.py`
Core rendering logic.

**`PlayblastLogic`**
- `make_playblast(output_dir, start, end, percent=100)`
  - Raises `ValueError` if `start > end`.
  - Captures current state: render filepath, image format, scene frame range, global undo setting.
  - Applies playblast settings: target frame range, `PNG` format, selected resolution percentage, global undo disabled.
  - For each frame in range: sets scene frame, sets output path to `<output_dir>/<timestamp>/playblast_<frame:04d>.png`, runs `bpy.ops.render.opengl(write_still=True)`, then clears unused image cache.
  - Restores original render/scene/undo state in a `finally` block.
- `clear_image_cache()`
  - Removes `bpy.data.images` entries that are unused (`users == 0`), not packed, and not named `Render Result` or `Viewer Node`.

## Behavior Notes / Limitations
- The selected output folder must already exist; otherwise the operator cancels with an error.
- Frame range is initialized from the scene once per session (`playblast_range_synced`); adjust manually afterward if needed.
- After rendering, resolution percentage is reset to `100%` (not restored to the previous scene value).
- Rendering uses the current viewport/OpenGL render context, so results depend on current viewport shading/display settings.
- The add-on targets Blender 5.3.0 as declared in `bl_info`.
