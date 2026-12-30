"""Core playblast rendering logic, decoupled from the UI layer."""

import os
import datetime

import bpy


class PlayblastLogic:
    """Orchestrates an OpenGL viewport playblast, restoring scene state afterward."""

    def __init__(self):
        """Initialize placeholders for the scene state that will be saved and restored."""
        self._original_filepath: str
        self._original_file_format: str
        self._original_start: int
        self._original_end: int

    def make_playblast(self, output_dir: str, start: int, end: int, percent: int = 100) -> None:
        """
        Render a viewport playblast and save PNG frames into a timestamped folder.

        Temporarily sets the scene's frame range and render settings for the
        duration of the render, then restores their original values.

        Args:
            output_dir: Directory where the timestamped playblast subfolder is created.
            start: First frame of the playblast range.
            end: Last frame of the playblast range.
            percent: Resolution percentage for the playblast (default is 100%).

        """
        if start > end:
            raise ValueError("First Frame Higher than Last Frame")

        scene = bpy.context.scene
        render = scene.render
        stamped_time_folder = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M-%S")

        # Store Original Frame Range and Path
        self._original_filepath = render.filepath
        self._original_file_format = render.image_settings.file_format
        self._original_start = scene.frame_start
        self._original_end = scene.frame_end

        # Updated Frame Range and Path
        scene.frame_start = start
        scene.frame_end = end
        render.image_settings.file_format = 'PNG'
        render.filepath = os.path.join(output_dir + "/" + stamped_time_folder, "playblast_")
        render.resolution_percentage = percent

        try:
            # disable "undo" and the "Save Buffers" option to avoid memory issues on long sequences
            bpy.context.scene.render.use_save_buffers = False
            bpy.context.scene.render.use_undo = False

            # Playblast frame by frame, with deletation of the memory cache to avoid memory issues on long sequences.
            for frame in range(start, end + 1):
                scene.frame_set(frame)
                bpy.ops.render.opengl(animation=False, view_context=True)
                bpy.data.images.remove(bpy.data.images['Render Result'])
                bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)

        finally:
            # Restore Original Frame Range and Path
            scene.frame_start = self._original_start
            scene.frame_end = self._original_end
            render.filepath = self._original_filepath
            render.image_settings.file_format = self._original_file_format
            render.resolution_percentage = 100
            bpy.context.scene.render.use_save_buffers = True
            bpy.context.scene.render.use_undo = True
