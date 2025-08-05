# Gesture Controlled Media Player

A real-time hand gesture recognition system to control media playback using webcam input. This application allows you to control your media player with hand gestures, providing a touchless interface for playing, pausing, skipping tracks, and adjusting volume.

## Features

- **Intuitive Gesture Controls**:
  - Open Palm: Play/Pause
  - Swipe Left: Previous Track
  - Swipe Right: Next Track
  - Fist + Move Up/Down: Volume Control

- **Modern User Interface**:
  - Dark mode theme
  - Real-time webcam feed with hand tracking visualization
  - Music playlist management
  - Volume control slider

- **Media Playback**:
  - Support for various audio formats (.mp3, .wav, .ogg, .flac, .m4a)
  - Playlist navigation
  - Volume adjustment

## Technologies Used

- **MediaPipe Hands**: For real-time hand tracking and gesture recognition
- **OpenCV**: For webcam input and image processing
- **CustomTkinter**: For modern UI components
- **Python-VLC**: For media playback functionality
- **PyAutoGUI**: For system-level control

## Installation

1. Clone this repository or download the source code

2. Install the required dependencies:

```bash
pip install -r requirements.txt
```

3. Run the application:

```bash
python gesture_media_player.py
```

## Usage

1. Launch the application
2. Click the "Browse" button to select a folder containing music files
3. Position your hand in front of the webcam
4. Use the gestures to control media playback:
   - Show an open palm to play/pause
   - Make a fist and move up/down to adjust volume
   - Swipe left or right to navigate between tracks

## Requirements

- Python 3.7 or higher
- Webcam
- VLC Media Player installed (for the VLC backend)

## License

This project is open source and available under the MIT License.

## Acknowledgements

- MediaPipe for the hand tracking technology
- CustomTkinter for the modern UI components
- VLC for the media playback backend