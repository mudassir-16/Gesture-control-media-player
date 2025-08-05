import cv2
import mediapipe as mp
import pyautogui
import time
import math
import tkinter as tk
import customtkinter as ctk
import threading
import vlc
from PIL import Image, ImageTk
import os

class GestureMediaPlayer:
    def __init__(self):
        # Initialize MediaPipe Hands
        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(max_num_hands=1, min_detection_confidence=0.7, min_tracking_confidence=0.7)
        self.mp_drawing = mp.solutions.drawing_utils
        
        # Initialize variables for gesture detection
        self.prev_hand_position = None
        self.gesture_cooldown = 0
        self.cooldown_time = 1.0  # seconds
        self.volume_mode = False
        self.initial_volume_y = None
        
        # Media player state
        self.is_playing = False
        self.current_track_index = 0
        self.volume = 70  # Default volume (0-100)
        
        # VLC instance and player
        self.instance = vlc.Instance("--no-xlib")
        self.player = self.instance.media_player_new()
        self.player.audio_set_volume(self.volume)
        
        # Create the UI
        self.create_ui()
        
        # Start the gesture recognition in a separate thread
        self.running = True
        self.thread = threading.Thread(target=self.start_gesture_recognition)
        self.thread.daemon = True
        self.thread.start()
    
    def create_ui(self):
        # Set appearance mode and default color theme
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")
        
        # Create the main window
        self.root = ctk.CTk()
        self.root.title("Gesture Controlled Media Player")
        self.root.geometry("1000x600")
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        
        # Create frames
        self.left_frame = ctk.CTkFrame(self.root, width=500, corner_radius=10)
        self.left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        self.right_frame = ctk.CTkFrame(self.root, width=500, corner_radius=10)
        self.right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Camera feed frame
        self.camera_label = ctk.CTkLabel(self.left_frame, text="")
        self.camera_label.pack(pady=10)
        
        # Gesture instructions
        instructions = [
            "👋 Open Palm: Play/Pause",
            "👉 Swipe Left: Previous Track",
            "👈 Swipe Right: Next Track",
            "✊ Fist + Move Up/Down: Volume Control"
        ]
        
        instruction_frame = ctk.CTkFrame(self.left_frame, corner_radius=10)
        instruction_frame.pack(fill=tk.X, padx=20, pady=10)
        
        instruction_label = ctk.CTkLabel(instruction_frame, text="Gesture Controls", font=ctk.CTkFont(size=18, weight="bold"))
        instruction_label.pack(pady=10)
        
        for instruction in instructions:
            instr_label = ctk.CTkLabel(instruction_frame, text=instruction, font=ctk.CTkFont(size=14))
            instr_label.pack(pady=5, anchor="w", padx=20)
        
        # Media player controls
        self.media_frame = ctk.CTkFrame(self.right_frame, corner_radius=10)
        self.media_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        self.track_label = ctk.CTkLabel(self.media_frame, text="No Track Selected", font=ctk.CTkFont(size=18, weight="bold"))
        self.track_label.pack(pady=20)
        
        # Album art placeholder
        self.album_art_frame = ctk.CTkFrame(self.media_frame, width=250, height=250)
        self.album_art_frame.pack(pady=20)
        
        # Default album art
        self.default_art_label = ctk.CTkLabel(self.album_art_frame, text="🎵", font=ctk.CTkFont(size=100))
        self.default_art_label.pack(expand=True, fill=tk.BOTH)
        
        # Control buttons frame
        control_frame = ctk.CTkFrame(self.media_frame, corner_radius=10)
        control_frame.pack(fill=tk.X, pady=10)
        
        # Previous button
        self.prev_button = ctk.CTkButton(control_frame, text="⏮️ Previous", command=self.previous_track)
        self.prev_button.pack(side=tk.LEFT, padx=10, pady=10, expand=True)
        
        # Play/Pause button
        self.play_button = ctk.CTkButton(control_frame, text="▶️ Play", command=self.toggle_play)
        self.play_button.pack(side=tk.LEFT, padx=10, pady=10, expand=True)
        
        # Next button
        self.next_button = ctk.CTkButton(control_frame, text="⏭️ Next", command=self.next_track)
        self.next_button.pack(side=tk.LEFT, padx=10, pady=10, expand=True)
        
        # Volume slider
        volume_frame = ctk.CTkFrame(self.media_frame)
        volume_frame.pack(fill=tk.X, pady=10, padx=20)
        
        volume_label = ctk.CTkLabel(volume_frame, text="Volume:")
        volume_label.pack(side=tk.LEFT, padx=10)
        
        self.volume_slider = ctk.CTkSlider(volume_frame, from_=0, to=100, number_of_steps=100, command=self.set_volume)
        self.volume_slider.pack(side=tk.LEFT, padx=10, fill=tk.X, expand=True)
        self.volume_slider.set(self.volume)
        
        self.volume_value_label = ctk.CTkLabel(volume_frame, text=f"{self.volume}%")
        self.volume_value_label.pack(side=tk.LEFT, padx=10)
        
        # Track selection
        track_select_frame = ctk.CTkFrame(self.right_frame, corner_radius=10)
        track_select_frame.pack(fill=tk.X, padx=20, pady=10)
        
        track_select_label = ctk.CTkLabel(track_select_frame, text="Select Music Folder:")
        track_select_label.pack(side=tk.LEFT, padx=10, pady=10)
        
        self.select_folder_button = ctk.CTkButton(track_select_frame, text="Browse", command=self.select_music_folder)
        self.select_folder_button.pack(side=tk.LEFT, padx=10, pady=10)
        
        # Playlist frame
        playlist_frame = ctk.CTkFrame(self.right_frame, corner_radius=10)
        playlist_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        playlist_label = ctk.CTkLabel(playlist_frame, text="Playlist", font=ctk.CTkFont(size=16, weight="bold"))
        playlist_label.pack(pady=10)
        
        # Scrollable playlist
        playlist_container = ctk.CTkScrollableFrame(playlist_frame, height=150)
        playlist_container.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        self.playlist_container = playlist_container
        self.tracks = []
        self.track_buttons = []
        
        # Status bar
        self.status_var = tk.StringVar(value="Ready")
        self.status_bar = ctk.CTkLabel(self.root, textvariable=self.status_var, anchor="w")
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X, padx=10, pady=5)
    
    def select_music_folder(self):
        from tkinter import filedialog
        folder_path = filedialog.askdirectory(title="Select Music Folder")
        if folder_path:
            self.load_tracks_from_folder(folder_path)
    
    def load_tracks_from_folder(self, folder_path):
        # Clear existing tracks
        for button in self.track_buttons:
            button.destroy()
        
        self.tracks = []
        self.track_buttons = []
        
        # Find music files
        music_extensions = (".mp3", ".wav", ".ogg", ".flac", ".m4a")
        for file in os.listdir(folder_path):
            if file.lower().endswith(music_extensions):
                track_path = os.path.join(folder_path, file)
                self.tracks.append((file, track_path))
        
        # Add tracks to playlist
        for i, (track_name, track_path) in enumerate(self.tracks):
            track_button = ctk.CTkButton(
                self.playlist_container, 
                text=track_name,
                anchor="w",
                command=lambda idx=i: self.play_track(idx)
            )
            track_button.pack(fill=tk.X, pady=2)
            self.track_buttons.append(track_button)
        
        if self.tracks:
            self.current_track_index = 0
            self.load_track(0)
            self.status_var.set(f"Loaded {len(self.tracks)} tracks from {folder_path}")
        else:
            self.status_var.set(f"No music files found in {folder_path}")
    
    def load_track(self, index):
        if 0 <= index < len(self.tracks):
            track_name, track_path = self.tracks[index]
            self.track_label.configure(text=track_name)
            
            # Load the media
            media = self.instance.media_new(track_path)
            self.player.set_media(media)
            
            # Update current track index
            self.current_track_index = index
            
            # Highlight the current track in the playlist
            for i, button in enumerate(self.track_buttons):
                if i == index:
                    button.configure(fg_color="#1f538d")
                else:
                    button.configure(fg_color="#2B2B2B")
    
    def play_track(self, index):
        self.load_track(index)
        self.player.play()
        self.is_playing = True
        self.play_button.configure(text="⏸️ Pause")
    
    def toggle_play(self):
        if not self.tracks:
            self.status_var.set("No tracks loaded. Please select a music folder.")
            return
        
        if self.is_playing:
            self.player.pause()
            self.play_button.configure(text="▶️ Play")
        else:
            self.player.play()
            self.play_button.configure(text="⏸️ Pause")
        
        self.is_playing = not self.is_playing
    
    def next_track(self):
        if not self.tracks:
            return
        
        next_index = (self.current_track_index + 1) % len(self.tracks)
        self.play_track(next_index)
    
    def previous_track(self):
        if not self.tracks:
            return
        
        prev_index = (self.current_track_index - 1) % len(self.tracks)
        self.play_track(prev_index)
    
    def set_volume(self, value):
        self.volume = int(value)
        self.player.audio_set_volume(self.volume)
        self.volume_value_label.configure(text=f"{self.volume}%")
    
    def start_gesture_recognition(self):
        cap = cv2.VideoCapture(0)
        
        while self.running:
            ret, frame = cap.read()
            if not ret:
                break
            
            # Flip the frame horizontally for a more intuitive mirror view
            frame = cv2.flip(frame, 1)
            
            # Convert the BGR image to RGB
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            
            # Process the frame with MediaPipe Hands
            results = self.hands.process(rgb_frame)
            
            # Draw hand landmarks on the frame
            if results.multi_hand_landmarks:
                for hand_landmarks in results.multi_hand_landmarks:
                    self.mp_drawing.draw_landmarks(
                        frame, hand_landmarks, self.mp_hands.HAND_CONNECTIONS)
                    
                    # Get hand gesture
                    self.process_gesture(hand_landmarks, frame)
            
            # Update the cooldown timer
            if self.gesture_cooldown > 0:
                self.gesture_cooldown -= 0.03  # Approximate time between frames
            
            # Convert the frame to a format suitable for tkinter
            img = Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
            img = img.resize((480, 360))
            imgtk = ImageTk.PhotoImage(image=img)
            
            # Update the camera feed in the UI
            self.camera_label.imgtk = imgtk
            self.camera_label.configure(image=imgtk)
            
            # Process UI events
            self.root.update()
        
        cap.release()
    
    def process_gesture(self, hand_landmarks, frame):
        # Get hand landmarks
        thumb_tip = (hand_landmarks.landmark[self.mp_hands.HandLandmark.THUMB_TIP].x, 
                     hand_landmarks.landmark[self.mp_hands.HandLandmark.THUMB_TIP].y)
        index_tip = (hand_landmarks.landmark[self.mp_hands.HandLandmark.INDEX_FINGER_TIP].x, 
                     hand_landmarks.landmark[self.mp_hands.HandLandmark.INDEX_FINGER_TIP].y)
        middle_tip = (hand_landmarks.landmark[self.mp_hands.HandLandmark.MIDDLE_FINGER_TIP].x, 
                      hand_landmarks.landmark[self.mp_hands.HandLandmark.MIDDLE_FINGER_TIP].y)
        ring_tip = (hand_landmarks.landmark[self.mp_hands.HandLandmark.RING_FINGER_TIP].x, 
                    hand_landmarks.landmark[self.mp_hands.HandLandmark.RING_FINGER_TIP].y)
        pinky_tip = (hand_landmarks.landmark[self.mp_hands.HandLandmark.PINKY_TIP].x, 
                     hand_landmarks.landmark[self.mp_hands.HandLandmark.PINKY_TIP].y)
        wrist = (hand_landmarks.landmark[self.mp_hands.HandLandmark.WRIST].x, 
                 hand_landmarks.landmark[self.mp_hands.HandLandmark.WRIST].y)
        
        # Calculate palm center
        palm_center = (wrist[0], wrist[1])
        
        # Check for gestures if cooldown is over
        if self.gesture_cooldown <= 0:
            # Open palm gesture (Play/Pause)
            if self.is_open_palm(thumb_tip, index_tip, middle_tip, ring_tip, pinky_tip, wrist):
                self.toggle_play()
                self.gesture_cooldown = self.cooldown_time
                self.status_var.set("Gesture: Play/Pause")
            
            # Fist gesture (Volume control)
            elif self.is_fist(thumb_tip, index_tip, middle_tip, ring_tip, pinky_tip, wrist):
                if not self.volume_mode:
                    self.volume_mode = True
                    self.initial_volume_y = wrist[1]
                    self.status_var.set("Gesture: Volume Control Mode")
                else:
                    # Calculate volume change based on hand movement
                    y_diff = self.initial_volume_y - wrist[1]
                    volume_change = int(y_diff * 100)  # Scale the movement
                    new_volume = max(0, min(100, self.volume + volume_change))
                    
                    if abs(volume_change) > 5:  # Only change if movement is significant
                        self.set_volume(new_volume)
                        self.volume_slider.set(new_volume)
                        self.initial_volume_y = wrist[1]  # Update reference point
                        self.status_var.set(f"Gesture: Volume {new_volume}%")
            else:
                self.volume_mode = False
            
            # Swipe gestures (Next/Previous track)
            if self.prev_hand_position is not None:
                # Calculate horizontal movement
                x_diff = palm_center[0] - self.prev_hand_position[0]
                
                # Swipe right (Next track)
                if x_diff > 0.15 and abs(x_diff) > 0.1:
                    self.next_track()
                    self.gesture_cooldown = self.cooldown_time
                    self.status_var.set("Gesture: Next Track")
                
                # Swipe left (Previous track)
                elif x_diff < -0.15 and abs(x_diff) > 0.1:
                    self.previous_track()
                    self.gesture_cooldown = self.cooldown_time
                    self.status_var.set("Gesture: Previous Track")
        
        # Update previous hand position
        self.prev_hand_position = palm_center
    
    def is_open_palm(self, thumb_tip, index_tip, middle_tip, ring_tip, pinky_tip, wrist):
        # Check if all fingers are extended
        fingers_extended = [
            self.is_finger_extended(wrist, thumb_tip),
            self.is_finger_extended(wrist, index_tip),
            self.is_finger_extended(wrist, middle_tip),
            self.is_finger_extended(wrist, ring_tip),
            self.is_finger_extended(wrist, pinky_tip)
        ]
        
        return all(fingers_extended)
    
    def is_fist(self, thumb_tip, index_tip, middle_tip, ring_tip, pinky_tip, wrist):
        # Check if all fingers are closed except thumb
        fingers_closed = [
            not self.is_finger_extended(wrist, index_tip),
            not self.is_finger_extended(wrist, middle_tip),
            not self.is_finger_extended(wrist, ring_tip),
            not self.is_finger_extended(wrist, pinky_tip)
        ]
        
        return all(fingers_closed)
    
    def is_finger_extended(self, wrist, finger_tip):
        # Calculate distance between wrist and finger tip
        distance = math.sqrt((finger_tip[0] - wrist[0])**2 + (finger_tip[1] - wrist[1])**2)
        
        # If distance is greater than a threshold, finger is extended
        return distance > 0.15
    
    def on_closing(self):
        self.running = False
        if self.player.is_playing():
            self.player.stop()
        self.root.destroy()
    
    def run(self):
        self.root.mainloop()

if __name__ == "__main__":
    app = GestureMediaPlayer()
    app.run()