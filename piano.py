import pygame
import numpy as np

class PianoKey:
    def __init__(self, note, key_type, x, y, width, height, keyboard_key):
        self.note = note
        self.key_type = key_type  # 'white' or 'black'
        self.rect = pygame.Rect(x, y, width, height)
        self.keyboard_key = keyboard_key
        self.is_pressed = False
        self.highlighted = False
        
        # Colors
        if key_type == 'white':
            self.normal_color = (255, 255, 255)
            self.pressed_color = (200, 200, 200)
            self.highlight_color = (255, 255, 0)
        else:
            self.normal_color = (50, 50, 50)
            self.pressed_color = (80, 80, 80)
            self.highlight_color = (200, 200, 0)
    
    def draw(self, surface):
        if self.highlighted:
            color = self.highlight_color
        elif self.is_pressed:
            color = self.pressed_color
        else:
            color = self.normal_color
        
        pygame.draw.rect(surface, color, self.rect)
        pygame.draw.rect(surface, (0, 0, 0), self.rect, 2)
        
        # Draw note label
        font = pygame.font.Font(None, 24)
        text = font.render(self.note, True, (0, 0, 0) if self.key_type == 'white' else (255, 255, 255))
        text_rect = text.get_rect(center=self.rect.center)
        surface.blit(text, text_rect)

class Piano:
    def __init__(self):
        self.keys = []
        self.sample_rate = 44100
        pygame.mixer.init(frequency=self.sample_rate, size=-16, channels=1)
        self.setup_keys()
    
    def setup_keys(self):
        # Setup keyboard mapping for 2 octaves (C3 to B4)
        # White keys: C, D, E, F, G, A, B
        # Black keys: C#, D#, F#, G#, A#
        
        white_key_notes = ['C', 'D', 'E', 'F', 'G', 'A', 'B', 'C', 'D', 'E', 'F', 'G', 'A', 'B']
        black_key_notes = ['C#', 'D#', None, 'F#', 'G#', 'A#', None, 'C#', 'D#', None, 'F#', 'G#', 'A#']
        
        keyboard_mapping_white = ['a', 's', 'd', 'f', 'g', 'h', 'j', 'k', 'l', ';', "'", '\\', 'z', 'x']
        keyboard_mapping_black = ['w', 'e', None, 't', 'y', 'u', None, 'o', 'p', None, ']', 'c', 'v']
        
        key_width = 50
        key_height = 200
        black_key_width = 35
        black_key_height = 120
        
        start_x = 50
        start_y = 300
        
        # Create white keys
        for i, note in enumerate(white_key_notes):
            octave = 3 if i < 7 else 4
            full_note = f"{note}{octave}"
            key = PianoKey(
                note=full_note,
                key_type='white',
                x=start_x + i * key_width,
                y=start_y,
                width=key_width,
                height=key_height,
                keyboard_key=keyboard_mapping_white[i]
            )
            self.keys.append(key)
        
        # Create black keys
        black_key_positions = [0, 1, 3, 4, 5, 7, 8, 10, 11, 12]  # Positions relative to white keys
        for i, pos in enumerate(black_key_positions):
            if i < len(black_key_notes) and black_key_notes[i]:
                octave = 3 if pos < 7 else 4
                full_note = f"{black_key_notes[i]}{octave}"
                key = PianoKey(
                    note=full_note,
                    key_type='black',
                    x=start_x + pos * key_width + black_key_width // 2,
                    y=start_y,
                    width=black_key_width,
                    height=black_key_height,
                    keyboard_key=keyboard_mapping_black[i]
                )
                self.keys.append(key)
    
    def get_frequency(self, note):
        # Convert note name to frequency
        note_names = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
        note_name = note[:-1]
        octave = int(note[-1])
        
        note_index = note_names.index(note_name)
        # A4 = 440Hz, A4 is index 9 in octave 4
        semitones_from_a4 = (octave - 4) * 12 + (note_index - 9)
        frequency = 440.0 * (2 ** (semitones_from_a4 / 12.0))
        return frequency
    
    def generate_sound(self, frequency, duration=0.5):
        # Generate sine wave
        t = np.linspace(0, duration, int(self.sample_rate * duration), False)
        wave = np.sin(2 * np.pi * frequency * t)
        
        # Apply envelope to avoid clicking
        envelope = np.ones_like(wave)
        attack = int(self.sample_rate * 0.01)
        release = int(self.sample_rate * 0.1)
        envelope[:attack] = np.linspace(0, 1, attack)
        envelope[-release:] = np.linspace(1, 0, release)
        wave = wave * envelope
        
        # Convert to 16-bit signed integers
        wave = (wave * 32767).astype(np.int16)
        return pygame.sndarray.make_sound(wave)
    
    def play_note(self, note):
        frequency = self.get_frequency(note)
        sound = self.generate_sound(frequency)
        sound.play()
    
    def handle_key_press(self, keyboard_key):
        for key in self.keys:
            if key.keyboard_key == keyboard_key:
                key.is_pressed = True
                self.play_note(key.note)
                return key
        return None
    
    def handle_key_release(self, keyboard_key):
        for key in self.keys:
            if key.keyboard_key == keyboard_key:
                key.is_pressed = False
                return key
        return None
    
    def highlight_note(self, note, highlight=True):
        for key in self.keys:
            if key.note == note:
                key.highlighted = highlight
    
    def clear_highlights(self):
        for key in self.keys:
            key.highlighted = False
    
    def draw(self, surface):
        # Draw white keys first
        for key in self.keys:
            if key.key_type == 'white':
                key.draw(surface)
        # Draw black keys on top
        for key in self.keys:
            if key.key_type == 'black':
                key.draw(surface)
    
    def get_key_by_note(self, note):
        for key in self.keys:
            if key.note == note:
                return key
        return None
