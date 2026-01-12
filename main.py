import json
import os
from pynput import keyboard
import pygame
from pathlib import Path

class KeyboardSoundPlayer:
    def __init__(self, config_file='config.json'):
        """Инициализация плеера звуков для клавиатуры"""
        self.config_file = config_file
        self.key_sounds = {}
        self.combo_sounds = {}
        self.current_combo = set()
        
        # Инициализация pygame для воспроизведения звуков
        pygame.mixer.init()
        
        # Загрузка конфигурации
        self.load_config()
        
        # Предзагрузка всех звуков
        self.preload_sounds()
        
    def load_config(self):
        """Загрузка конфигурации из JSON файла"""
        if os.path.exists(self.config_file):
            with open(self.config_file, 'r', encoding='utf-8') as f:
                config = json.load(f)
                self.key_sounds = config.get('key_sounds', {})
                self.combo_sounds = config.get('combo_sounds', {})
        else:
            # Создание конфигурации по умолчанию
            self.create_default_config()
    
    def create_default_config(self):
        """Создание конфигурации по умолчанию"""
        default_config = {
            "key_sounds": {
                "Key.enter": "sounds/gunshot.mp3"
            },
            "combo_sounds": {
                "Key.ctrl+Key.space": "sounds/combo_sound.mp3"
            }
        }
        
        with open(self.config_file, 'w', encoding='utf-8') as f:
            json.dump(default_config, f, indent=4, ensure_ascii=False)
        
        self.key_sounds = default_config['key_sounds']
        self.combo_sounds = default_config['combo_sounds']
        
        print(f"Создан файл конфигурации: {self.config_file}")
        print("Отредактируйте его для добавления своих звуков!")
    
    def preload_sounds(self):
        """Предзагрузка всех звуков для быстрого воспроизведения"""
        self.loaded_sounds = {}
        
        # Загружаем звуки для отдельных клавиш
        for key, sound_path in self.key_sounds.items():
            if os.path.exists(sound_path):
                self.loaded_sounds[key] = pygame.mixer.Sound(sound_path)
            else:
                print(f"Предупреждение: файл {sound_path} не найден!")
        
        # Загружаем звуки для комбинаций
        for combo, sound_path in self.combo_sounds.items():
            if os.path.exists(sound_path):
                self.loaded_sounds[combo] = pygame.mixer.Sound(sound_path)
            else:
                print(f"Предупреждение: файл {sound_path} не найден!")
    
    def normalize_key(self, key):
        """Нормализация названия клавиши для сравнения"""
        try:
            return str(key)
        except:
            return None
    
    def check_combo(self):
        """Проверка, была ли нажата комбинация клавиш"""
        # Сортируем клавиши для создания единообразного ключа
        combo_key = '+'.join(sorted(self.current_combo))
        
        # Проверяем все возможные комбинации в конфиге
        for config_combo in self.combo_sounds.keys():
            config_keys = set(config_combo.split('+'))
            if config_keys == self.current_combo:
                return config_combo
        return None
    
    def play_sound(self, sound_key):
        """Воспроизведение звука по ключу"""
        if sound_key in self.loaded_sounds:
            self.loaded_sounds[sound_key].play()
    
    def on_press(self, key):
        """Обработчик нажатия клавиши"""
        key_str = self.normalize_key(key)
        if key_str:
            self.current_combo.add(key_str)
            
            # Проверяем комбинацию
            combo = self.check_combo()
            if combo:
                self.play_sound(combo)
                return
            
            # Если не комбинация, проверяем одиночную клавишу
            if key_str in self.key_sounds:
                self.play_sound(key_str)
    
    def on_release(self, key):
        """Обработчик отпускания клавиши"""
        key_str = self.normalize_key(key)
        if key_str and key_str in self.current_combo:
            self.current_combo.remove(key_str)
        
        # Выход из программы по Esc
        if key == keyboard.Key.esc:
            print("\nОстановка программы...")
            return False
    
    def start(self):
        """Запуск отслеживания клавиатуры"""
        print("=" * 50)
        print("Программа запущена!")
        print("=" * 50)
        print("\nНастроенные клавиши:")
        for key, sound in self.key_sounds.items():
            print(f"  {key} -> {sound}")
        
        if self.combo_sounds:
            print("\nНастроенные комбинации:")
            for combo, sound in self.combo_sounds.items():
                print(f"  {combo} -> {sound}")
        
        print("\nНажмите ESC для выхода")
        print("=" * 50)
        
        # Запуск слушателя клавиатуры
        with keyboard.Listener(
            on_press=self.on_press,
            on_release=self.on_release) as listener:
            listener.join()


def main():
    """Главная функция"""
    # Создание папки для звуков, если её нет
    sounds_dir = Path('sounds')
    sounds_dir.mkdir(exist_ok=True)
    
    # Запуск плеера
    player = KeyboardSoundPlayer()
    player.start()


if __name__ == "__main__":
    main()