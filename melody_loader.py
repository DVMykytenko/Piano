import json
import os
from pathlib import Path

class Melody:
    def __init__(self, name, level, notes, tempo=120):
        self.name = name
        self.level = level
        self.notes = notes
        self.tempo = tempo

class MelodyLoader:
    def __init__(self, melodies_dir="melodies"):
        self.melodies_dir = Path(melodies_dir)
        self.melodies = []
        self.load_melodies()
    
    def load_melodies(self):
        if not self.melodies_dir.exists():
            self.melodies_dir.mkdir(parents=True)
            return
        
        for file in self.melodies_dir.glob("*.json"):
            try:
                with open(file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    melody = Melody(
                        name=data['name'],
                        level=data['level'],
                        notes=data['notes'],
                        tempo=data.get('tempo', 120)
                    )
                    self.melodies.append(melody)
            except Exception as e:
                print(f"Error loading {file}: {e}")
    
    def get_melodies_by_level(self, level):
        return [m for m in self.melodies if m.level == level]
    
    def get_all_melodies(self):
        return self.melodies
    
    def get_melody_by_name(self, name):
        for melody in self.melodies:
            if melody.name == name:
                return melody
        return None
