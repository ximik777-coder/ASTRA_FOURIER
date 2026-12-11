import numpy as np
import soundfile as sf
from PIL import Image
import os

class AstraEngine:
    def __init__(self, image_path, output_wav="astra_preview.wav", output_abc="astra_melody.abc"):
        self.image_path = image_path
        self.output_wav = output_wav
        self.output_abc = output_abc
        self.output_structure = "astra_structure.txt"
        self.sample_rate = 44100 # Теорема Найквиста-Шеннона
        
        # Пифагорейский строй
        self.base_freq = 110.0 # A2 (Глубокий, но чистый бас)
        self.pythagorean_ratios = [1.0, 9/8, 81/64, 4/3, 3/2, 27/16, 243/128, 2.0] 
        self.notes_names = ["A", "B", "^C", "D", "E", "^F", "^G", "A'"]

    def load_and_process_image(self, target_duration=180, target_width=300):
        """Загрузка фото NASA, 3 минуты, 300 колонок"""
        print(f"[Шеннон] Загрузка и дискретизация: {self.image_path}")
        img = Image.open(self.image_path).convert('L') 
        img = img.resize((target_width, 100)) 
        img_array = np.array(img)
        
        img_array = (img_array - np.min(img_array)) / (np.max(img_array) - np.min(img_array))
        return img_array, target_duration

    def map_pixels_to_music(self, img_array, duration):
        """МОНОФОНИЧЕСКИЙ маппинг: только 1 нота за раз"""
        height, width = img_array.shape
        time_per_column = duration / width
        events = []
        
        print(f"[Пифагор] Монофонический маппинг (поиск одной яркой звезды)...")
        
        for x in range(width):
            current_time = x * time_per_column
            col = img_array[:, x]
            
            # Находим ИНДЕКС самого яркого пикселя в колонке
            max_idx = np.argmax(col)
            max_brightness = col[max_idx]
            
            # Если звезда достаточно яркая
            if max_brightness > 0.6: 
                y_inverted = height - 1 - max_idx
                note_idx = int((y_inverted / height) * 7)
                note_idx = min(7, max(0, note_idx))
                
                freq = self.base_freq * self.pythagorean_ratios[note_idx]
                
                events.append({
                    "time": current_time,
                    "freq": freq,
                    "amp": float(max_brightness),
                    "note": self.notes_names[note_idx]
                })
                
        print(f"Найдено {len(events)} нот.")
        return events

    def synthesize_audio(self, events, duration):
        """Синтез чистого дрона (без гармоник, чтобы не бесить AI)"""
        print(f"[Фурье] Генерация плавного аудио...")
        total_samples = int(self.sample_rate * duration)
        audio = np.zeros(total_samples)
        
        for ev in events:
            start_sample = int(ev["time"] * self.sample_rate)
            note_length = 5.0 # Нота тянется 5 секунд
            length_samples = int(note_length * self.sample_rate)
            
            if start_sample + length_samples < total_samples:
                t = np.linspace(0, note_length, length_samples)
                
                # Очень плавная огибающая (без щелчков)
                envelope = np.sin(np.pi * t / note_length)**2 
                
                # Чистая синусоида (без примесей, чтобы YuE2 не думал, что это гитара)
                wave = np.sin(2 * np.pi * ev["freq"] * t)
                
                audio[start_sample:start_sample+length_samples] += wave * envelope * (ev["amp"] * 0.3)

        # Мягкое эхо
        print(f"[Витрувий] Реверберация...")
        delay1 = int(0.5 * self.sample_rate)
        audio[delay1:] += audio[:-delay1] * 0.4

        # Нормализация
        max_val = np.max(np.abs(audio))
        if max_val > 0:
            audio = audio / max_val
        
        sf.write(self.output_wav, audio, self.sample_rate)
        print(f"✅ Сохранено аудио: {self.output_wav}")

    def export_to_abc(self, events, duration):
        """Экспорт одиночных нот (без скобок)"""
        print(f"[Гвидо д'Ареццо] Экспорт в партитуру...")
        
        with open(self.output_abc, "w", encoding="utf-8") as f:
            f.write("X:1\nT:Astra Level 3 Monophonic\nM:4/4\nL:1/8\nK:A\n")
            
            last_time = 0.0
            for ev in events:
                rest = int((ev["time"] - last_time) * 8)
                if rest > 0:
                    f.write(f"z{rest} ")
                
                note = ev["note"]
                if "'" in note: note = note.replace("'", "")
                
                # Пишем ОДНУ ноту (без квадратных скобок!)
                f.write(f"{note}12 ") 
                last_time = ev["time"]
                
            f.write("]\n")
        print(f"✅ Сохранено ABC: {self.output_abc}")
        
        # Карта структуры
        total_events = len(events)
        structure = "[Intro]\n[Instrumental]\n\n[Verse 1]\n\n[Chorus]\n\n[Outro]\n"
        with open(self.output_structure, "w", encoding="utf-8") as f:
            f.write(structure)
        print(f"✅ Сохранена структура: {self.output_structure}")

if __name__ == "__main__":
    IMAGE_PATH = "nasa.jpg" 
    
    if os.path.exists(IMAGE_PATH):
        engine = AstraEngine(IMAGE_PATH)
        # 3 МИНУТЫ = 180 СЕКУНД
        img_array, duration = engine.load_and_process_image(target_duration=180, target_width=300)
        events = engine.map_pixels_to_music(img_array, duration)
        engine.synthesize_audio(events, duration)
        engine.export_to_abc(events, duration)
        print("\n🚀 ГОТОВО! 3-минутный трек сгенерирован.")
    else:
        print(f"❌ ОШИБКА: Положите фото NASA в папку D:\\ASTRA_FOURIER и назовите его {IMAGE_PATH}")