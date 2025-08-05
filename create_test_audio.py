import wave
import numpy as np

# Create a simple sine wave
sample_rate = 44100
duration = 3  # seconds
frequency = 440  # Hz (A4 note)

# Generate the sine wave
t = np.linspace(0, duration, int(sample_rate * duration), endpoint=False)
audio = np.sin(2 * np.pi * frequency * t)

# Convert to 16-bit PCM
audio = (audio * 32767).astype(np.int16)

# Save as WAV file
with wave.open('test_audio.wav', 'wb') as wav_file:
    wav_file.setnchannels(1)  # Mono
    wav_file.setsampwidth(2)  # 2 bytes per sample (16 bits)
    wav_file.setframerate(sample_rate)
    wav_file.writeframes(audio.tobytes())

print('Created test_audio.wav')