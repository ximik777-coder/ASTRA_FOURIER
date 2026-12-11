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
        self.sample_rate = 44100
        
        self.base_freq = 110.0 # A2
        self.pythagorean_ratios = [1.0, 9/8, 81/64, 4/3, 3/2, 27/16, 243/128, 2.0] 
        # ABC нотация: A, B, ^C, D, E, ^F, ^G, a (верхняя - маленькая a)
        self.notes_names = ["A", "B", "^C", "D", "E", "^F", "^G", "a"]

    def load_and_process_image(self, target_duration=180, target_width=300):
        print(f"[Шеннон] Загрузка и дискретизация: {self.image_path}")
        # Загружаем в RGB для чтения цвета!
        img = Image.open(self.image_path).convert('RGB') 
        img = img.resize((target_width, 100)) 
        img_array = np.array(img)
        
        # Нормализация для яркости
        brightness_array = np.mean(img_array, axis=2) / 255.0
        return img_array, brightness_array, target_duration

    def map_pixels_to_music(self, img_array, brightness_array, duration):
        height, width = brightness_array.shape
        time_per_column = duration / width
        events = []
        
        print(f"[Пифагор] Маппинг с учетом цвета и защитой от ошибок...")
        
        for x in range(width):
            current_time = x * time_per_column
            col = brightness_array[:, x]
            
            max_idx = np.argmax(col)
            max_brightness = col[max_idx]
            
            # ФИКС 1: Правильный отступ и защита
            if max_brightness > 0.6: 
                y_inverted = height - 1 - max_idx
                note_idx = int((y_inverted / height) * 7)
                note_idx = min(7, max(0, note_idx))
                
                freq = self.base_freq * self.pythagorean_ratios[note_idx]
                
                # ФИКС 4: Чтение цвета для тембра
                r, g, b = img_array[max_idx, x]
                timbre_mix = (int(r) - int(b)) / 255.0 
                
                events.append({
                    "time": current_time,
                    "freq": freq,
                    "amp": float(max_brightness),
                    "note": self.notes_names[note_idx],
                    "timbre": timbre_mix
                })
                
        print(f"Найдено {len(events)} нот.")
        return events

    def synthesize_audio(self, events, duration):
        print(f"[Фурье] Генерация с учетом тембра (красный=струнные, синий=синт)...")
        total_samples = int(self.sample_rate * duration)
        audio = np.zeros(total_samples)
        
        for ev in events:
            start_sample = int(ev["time"] * self.sample_rate)
            note_length = 5.0
            length_samples = int(note_length * self.sample_rate)
            
            if start_sample + length_samples < total_samples:
                t = np.linspace(0, note_length, length_samples)
                envelope = np.sin(np.pi * t / note_length)**2 
                
                # ФИКС 4: Синтез на основе цвета
                if ev["timbre"] > 0: 
                    wave = np.sin(2 * np.pi * ev["freq"] * t) + 0.5*np.sin(4 * np.pi * ev["freq"] * t)
                else: 
                    wave = np.sin(2 * np.pi * ev["freq"] * t) + 0.3*np.sin(2 * np.pi * ev["freq"] * 2.01 * t)
                
                audio[start_sample:start_sample+length_samples] += wave * envelope * (ev["amp"] * 0.3)

        # Улучшенный реверб
        delay1 = int(0.3 * self.sample_rate)
        delay2 = int(0.7 * self.sample_rate)
        audio[delay1:] += audio[:-delay1] * 0.4
        audio[delay2:] += audio[:-delay2] * 0.2

        max_val = np.max(np.abs(audio))
        if max_val > 0: audio = audio / max_val
        
        sf.write(self.output_wav, audio, self.sample_rate)
        print(f"✅ Сохранено аудио: {self.output_wav}")

    def export_to_abc(self, events, duration):
        print(f"[Гвидо д'Ареццо] Экспорт в валидную партитуру...")
        
        with open(self.output_abc, "w", encoding="utf-8") as f:
            f.write("X:1\nT:Astra Level 4\nM:4/4\nL:1/4\nK:A\n") 
            
            last_time = 0.0
            for ev in events:
                rest = int((ev["time"] - last_time) * 4)
                if rest > 0:
                    f.write(f"z{rest} ")
                
                note = ev["note"]
                # ФИКС 3: Нота остается как есть, без стирания апострофа
                f.write(f"{note}2 ") 
                last_time = ev["time"]
                
            # ФИКС 2: Правильное закрытие партитуры
            f.write("|]\n") 
            
        print(f"✅ Сохранено ABC: {self.output_abc}")

if __name__ == "__main__":
    IMAGE_PATH = "nasa.jpg" 
    if os.path.exists(IMAGE_PATH):
        engine = AstraEngine(IMAGE_PATH)
        img_array, brightness_array, duration = engine.load_and_process_image(target_duration=180, target_width=300)
        events = engine.map_pixels_to_music(img_array, brightness_array, duration)
        engine.synthesize_audio(events, duration)
        engine.export_to_abc(events, duration)
        print("\n🚀 ГОТОВО! Level 4 от Мистраля.")
