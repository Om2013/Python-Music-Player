import tkinter as tk              # Import Tkinter for GUI creation
from tkinter import filedialog    # Import filedialog to select music files
import pygame                     # Import pygame for music playback
import os                         # Import os for file path handling
import random                     # Import random for shuffle functionality

# ---------------- INITIALIZE MIXER ---------------- #
pygame.mixer.init()  # Initialize pygame mixer before using any music functions

# ---------------- GLOBAL VARIABLES ---------------- #
playlist = []        # Stores full file paths of added songs
current_index = 0    # Tracks which song is currently selected
is_paused = False    # True if the current song is paused
is_looping = False   # True if looping of the current song is enabled
auto_next = True     # True if automatically play the next song is enabled
is_stopped = False   # True if Stop button is pressed (prevents auto-next)

# ---------------- FUNCTIONS ---------------- #

def add_songs():
    """Open file dialog to add one or multiple songs to playlist."""
    global playlist
    files = filedialog.askopenfilenames(
        title="Select Songs",
        filetypes=[("MP3 Files", "*.mp3")]  # Only show mp3 files
    )
    for file in files:
        playlist.append(file)                       # Add full path to playlist
        playlist_box.insert(tk.END, os.path.basename(file))  # Display only filename

def play_song():
    """Play or resume the current song."""
    global current_index, is_paused, is_stopped
    is_stopped = False  # Reset stop flag when starting a song
    if playlist and 0 <= current_index < len(playlist):  # Check playlist is not empty
        if is_paused:  # If song was paused
            pygame.mixer.music.unpause()  # Resume playback
            is_paused = False
            status_label.config(text="Resumed: " + os.path.basename(playlist[current_index]))
        else:
            song = playlist[current_index]  # Get current song
            pygame.mixer.music.load(song)   # Load song into mixer
            pygame.mixer.music.play()       # Start playing
            status_label.config(text="Playing: " + os.path.basename(song))

def play_selected(event=None):
    """Play song when user double-clicks on it in playlist box."""
    global current_index
    selection = playlist_box.curselection()  # Get index of clicked song
    if selection:
        current_index = selection[0]         # Update current song index
        play_song()                          # Play the selected song

def pause_song():
    """Pause the currently playing song."""
    global is_paused
    if pygame.mixer.music.get_busy():       # Only pause if a song is playing
        pygame.mixer.music.pause()          # Pause playback
        is_paused = True
        status_label.config(text="Paused")  # Update GUI status

def stop_song():
    """Stop the currently playing song completely."""
    global is_stopped
    pygame.mixer.music.stop()  # Stop playback immediately
    is_stopped = True           # Set flag to prevent auto-next/loop
    status_label.config(text="Stopped")  # Update GUI status

def next_song():
    """Play the next song in the playlist (wrap around at the end)."""
    global current_index
    if playlist:
        current_index = (current_index + 1) % len(playlist)  # Move to next song
        play_song()  # Play it

def prev_song():
    """Play the previous song in the playlist (wrap around at the start)."""
    global current_index
    if playlist:
        current_index = (current_index - 1) % len(playlist)  # Move to previous song
        play_song()  # Play it

def shuffle_song():
    """Play a random song from the playlist."""
    global current_index
    if playlist:
        current_index = random.randint(0, len(playlist) - 1)  # Pick random index
        play_song()  # Play the random song

def toggle_loop():
    """Toggle looping of the current song ON or OFF."""
    global is_looping
    is_looping = not is_looping
    loop_btn.config(text="Loop: ON" if is_looping else "Loop: OFF")  # Update button text

def toggle_auto_next():
    """Toggle automatic playing of the next song ON or OFF."""
    global auto_next
    auto_next = not auto_next
    auto_next_btn.config(text="Auto Next: ON" if auto_next else "Auto Next: OFF")  # Update button text

def check_song_end():
    """
    Check if the song has ended.
    If looping is on, replay the same song.
    If auto-next is on, play the next song.
    Do nothing if Stop was pressed or song is paused.
    """
    if playlist and not pygame.mixer.music.get_busy() and not is_paused and not is_stopped:
        if is_looping:
            play_song()  # Replay current song
        elif auto_next:
            next_song()  # Play next song automatically
    root.after(1000, check_song_end)  # Repeat check every second

# ---------------- GUI SETUP ---------------- #

root = tk.Tk()                        # Create main window
root.title("Python Music Player")     # Set window title
root.geometry("600x600")              # Set window size (width x height)

# Playlist box (shows song names)
playlist_box = tk.Listbox(root, width=60, height=10)
playlist_box.pack(pady=10)  # Add vertical padding
playlist_box.bind("<Double-Button-1>", play_selected)  # Double-click to play

# Frame to hold buttons in one row
btn_frame = tk.Frame(root)
btn_frame.pack(pady=5)  # Vertical padding around frame

# ---------------- BUTTONS ---------------- #

# General formula to create a button:
# tk.Button(parent, text="Button Text", command=function, width=width_value)
# Display using pack() or grid() with padding: padx (horizontal) & pady (vertical)

tk.Button(btn_frame, text="Add Songs", command=add_songs, width=10).grid(row=0, column=0, padx=2, pady=2)
tk.Button(btn_frame, text="Play", command=play_song, width=10).grid(row=0, column=1, padx=2, pady=2)
tk.Button(btn_frame, text="Pause", command=pause_song, width=10).grid(row=0, column=2, padx=2, pady=2)
tk.Button(btn_frame, text="Stop", command=stop_song, width=10).grid(row=0, column=3, padx=2, pady=2)
tk.Button(btn_frame, text="Prev", command=prev_song, width=10).grid(row=0, column=4, padx=2, pady=2)
tk.Button(btn_frame, text="Next", command=next_song, width=10).grid(row=0, column=5, padx=2, pady=2)
tk.Button(btn_frame, text="Shuffle", command=shuffle_song, width=10).grid(row=0, column=6, padx=2, pady=2)

# Loop button
loop_btn = tk.Button(root, text="Loop: OFF", width=15, command=toggle_loop)
loop_btn.pack(pady=5)  # Add vertical padding

# Auto Next button
auto_next_btn = tk.Button(root, text="Auto Next: ON", width=15, command=toggle_auto_next)
auto_next_btn.pack(pady=5)

# Volume slider
volume_slider = tk.Scale(
    root,
    from_=0, to=1, resolution=0.1,  # Volume range and step
    orient=tk.HORIZONTAL,
    label="Volume",
    command=lambda v: pygame.mixer.music.set_volume(float(v))  # Live volume update
)
volume_slider.set(0.5)  # Default 50% volume
volume_slider.pack(pady=10)

# Status label at bottom
status_label = tk.Label(
    root,
    text="Welcome to Music Player",
    relief=tk.SUNKEN,  # Sunken look like a status bar
    anchor="w"         # Align text to left
)
status_label.pack(fill=tk.X, pady=5)  # Stretch across width with vertical padding

# Start background song-end check
check_song_end()

# Start the GUI loop
root.mainloop()
