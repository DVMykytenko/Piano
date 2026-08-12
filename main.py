import pygame
import sys
from piano import Piano
from melody_loader import MelodyLoader

class PianoTrainer:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((1200, 600))
        pygame.display.set_caption("Піаніно Тренажер")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 36)
        self.title_font = pygame.font.Font(None, 48)
        
        self.piano = Piano()
        self.melody_loader = MelodyLoader()
        
        self.state = 'menu'  # menu, learning, playing
        self.current_melody = None
        self.current_note_index = 0
        self.user_notes = []
        self.score = 0
        self.message = ""
        self.message_timer = 0
        
        # Colors
        self.bg_color = (50, 50, 70)
        self.text_color = (255, 255, 255)
        self.button_color = (100, 100, 150)
        self.button_hover_color = (150, 150, 200)
    
    def draw_text(self, text, x, y, font=None, color=None):
        if font is None:
            font = self.font
        if color is None:
            color = self.text_color
        text_surface = font.render(text, True, color)
        self.screen.blit(text_surface, (x, y))
    
    def draw_button(self, text, x, y, width, height, mouse_pos, callback):
        rect = pygame.Rect(x, y, width, height)
        if rect.collidepoint(mouse_pos):
            color = self.button_hover_color
            if pygame.mouse.get_pressed()[0]:
                callback()
        else:
            color = self.button_color
        
        pygame.draw.rect(self.screen, color, rect)
        pygame.draw.rect(self.screen, (255, 255, 255), rect, 2)
        
        text_surface = self.font.render(text, True, (255, 255, 255))
        text_rect = text_surface.get_rect(center=rect.center)
        self.screen.blit(text_surface, text_rect)
        
        return rect
    
    def show_message(self, message, duration=120):
        self.message = message
        self.message_timer = duration
    
    def start_melody(self, melody):
        self.current_melody = melody
        self.current_note_index = 0
        self.user_notes = []
        self.score = 0
        self.state = 'learning'
        self.show_message(f"Мелодія: {melody.name}")
    
    def check_user_input(self, note):
        if self.state != 'learning' or not self.current_melody:
            return
        
        expected_note = self.current_melody.notes[self.current_note_index]
        
        if note == expected_note:
            self.user_notes.append(note)
            self.current_note_index += 1
            self.score += 1
            
            if self.current_note_index >= len(self.current_melody.notes):
                self.show_message("Чудово! Мелодію виконано!", 180)
                self.state = 'menu'
                self.current_melody = None
                self.piano.clear_highlights()
        else:
            self.show_message("Спробуй ще раз!", 60)
            self.current_note_index = 0
            self.user_notes = []
    
    def update_highlights(self):
        if self.state == 'learning' and self.current_melody:
            self.piano.clear_highlights()
            if self.current_note_index < len(self.current_melody.notes):
                note = self.current_melody.notes[self.current_note_index]
                self.piano.highlight_note(note, True)
    
    def draw_menu(self):
        self.draw_text("Піаніно Тренажер", 450, 50, self.title_font)
        self.draw_text("Оберіть рівень складності:", 420, 120)
        
        levels = ['beginner', 'intermediate', 'advanced']
        level_names = ['Початківець', 'Середній', 'Складний']
        
        mouse_pos = pygame.mouse.get_pos()
        
        for i, (level, name) in enumerate(zip(levels, level_names)):
            melodies = self.melody_loader.get_melodies_by_level(level)
            if melodies:
                y_pos = 180 + i * 80
                self.draw_button(f"{name} ({len(melodies)} мелодій)", 400, y_pos, 400, 50, mouse_pos, 
                                lambda l=level: self.draw_melody_selection(l))
        
        if not self.melody_loader.get_all_melodies():
            self.draw_text("Немає доступних мелодій. Додайте файли у папку melodies/", 300, 300)
    
    def draw_melody_selection(self, level):
        melodies = self.melody_loader.get_melodies_by_level(level)
        if not melodies:
            self.state = 'menu'
            return
        
        self.screen.fill(self.bg_color)
        self.draw_text(f"Рівень: {level}", 450, 50, self.title_font)
        
        mouse_pos = pygame.mouse.get_pos()
        
        for i, melody in enumerate(melodies):
            y_pos = 120 + i * 80
            self.draw_button(f"{melody.name}", 400, y_pos, 400, 50, mouse_pos,
                            lambda m=melody: self.start_melody(m))
        
        self.draw_button("Назад", 50, 500, 150, 50, mouse_pos, lambda: setattr(self, 'state', 'menu'))
        
        pygame.display.flip()
        
        waiting = True
        while waiting:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                if event.type == pygame.MOUSEBUTTONDOWN:
                    mouse_pos = pygame.mouse.get_pos()
                    # Check buttons
                    for i, melody in enumerate(melodies):
                        y_pos = 120 + i * 80
                        if 400 <= mouse_pos[0] <= 800 and y_pos <= mouse_pos[1] <= y_pos + 50:
                            self.start_melody(melody)
                            waiting = False
                    
                    if 50 <= mouse_pos[0] <= 200 and 500 <= mouse_pos[1] <= 550:
                        self.state = 'menu'
                        waiting = False
    
    def draw_learning(self):
        if self.current_melody:
            self.draw_text(f"Мелодія: {self.current_melody.name}", 50, 50)
            self.draw_text(f"Рахунок: {self.score}/{len(self.current_melody.notes)}", 50, 100)
            self.draw_text("Натискай підсвічені клавіші!", 300, 80)
            
            # Show progress
            progress = (self.current_note_index / len(self.current_melody.notes)) * 100
            pygame.draw.rect(self.screen, (100, 100, 100), (50, 150, 1100, 20))
            pygame.draw.rect(self.screen, (0, 255, 0), (50, 150, progress * 11, 20))
        
        # Draw message
        if self.message_timer > 0:
            self.draw_text(self.message, 400, 200)
            self.message_timer -= 1
        
        # Back button
        mouse_pos = pygame.mouse.get_pos()
        self.draw_button("Назад", 50, 520, 150, 50, mouse_pos, 
                        lambda: setattr(self, 'state', 'menu') or self.piano.clear_highlights())
    
    def run(self):
        running = True
        while running:
            self.screen.fill(self.bg_color)
            mouse_pos = pygame.mouse.get_pos()
            
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        if self.state == 'learning':
                            self.state = 'menu'
                            self.piano.clear_highlights()
                        else:
                            running = False
                    else:
                        key = self.piano.handle_key_press(event.unicode)
                        if key:
                            self.check_user_input(key.note)
                
                elif event.type == pygame.KEYUP:
                    self.piano.handle_key_release(event.unicode)
            
            # Update highlights
            self.update_highlights()
            
            # Draw based on state
            if self.state == 'menu':
                self.draw_menu()
            elif self.state == 'learning':
                self.draw_learning()
            
            # Always draw piano
            self.piano.draw(self.screen)
            
            pygame.display.flip()
            self.clock.tick(60)
        
        pygame.quit()
        sys.exit()

if __name__ == "__main__":
    trainer = PianoTrainer()
    trainer.run()
