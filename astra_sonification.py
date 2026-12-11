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
        self.notes_names = ["A", "B", "^C", "D", "E", "^F", "^G", "a"]

    def load_and_process_image(self, target_duration=180, target_width=300):
        print(f"[Шеннон] Загрузка и дискретизация: {self.image_path}")
        img = Image.open(self.image_path).convert('RGB') 
        img = img.resize((target_width, 100)) 
        img_array = np.array(img)
        
        brightness_array = np.mean(img_array, axis=2) / 255.0
        return img_array, brightness_array, target_duration

    def map_pixels_to_music(self, img_array, brightness_array, duration):
        height, width = brightness_array.shape
        time_per_column = duration / width
        events = []
        
        # ФИКС 2: Адаптивный порог (берем 70-й процентиль яркости)
        threshold = np.percentile(np.max(brightness_array, axis=0), 70)
        print(f"[Пифагор] Адаптивный порог яркости: {threshold:.3f}")
        
        for x in range(width):
            current_time = x * time_per_column
            col = brightness_array[:, x]
            
            max_idx = np.argmax(col)
            max_brightness = col[max_idx]
            
            if max_brightness > threshold: 
                y_inverted = height - 1 - max_idx
                note_idx = int((y_inverted / height) * 7)
                note_idx = min(7, max(0, note_idx))
                
                freq = self.base_freq * self.pythagorean_ratios[note_idx]
                
                # ФИКС 1: Защита от переполнения uint8
                r, g, b = img_array[max_idx, x]
                timbre_mix = (int(r) - int(b)) / 255.0 
                
                # ФИКС 3: Стерео-панорама (от -1.0 до 1.0)
                pan = ((x / width) * 2.0) - 1.0
                
                events.append({
                    "time": current_time,
                    "freq": freq,
                    "amp": float(max_brightness),
                    "note": self.notes_names[note_idx],
                    "timbre": timbre_mix,
                    "pan": pan
                })
                
        print(f"Найдено {len(events)} нот.")
        return events

    def synthesize_audio(self, events, duration):
        print(f"[Фурье] Генерация стерео-аудио с учетом тембра...")
        total_samples = int(self.sample_rate * duration)
        # Создаем СТЕРЕО-массив (2 канала)
        audio = np.zeros((total_samples, 2))
        
        for ev in events:
            start_sample = int(ev["time"] * self.sample_rate)
            note_length = 5.0
            length_samples = int(note_length * self.sample_rate)
            
            if start_sample + length_samples < total_samples:
                t = np.linspace(0, note_length, length_samples)
                envelope = np.sin(np.pi * t / note_length)**2 
                
                # Синтез на основе цвета
                if ev["timbre"] > 0: 
                    wave = np.sin(2 * np.pi * ev["freq"] * t) + 0.5*np.sin(4 * np.pi * ev["freq"] * t)
                else: 
                    wave = np.sin(2 * np.pi * ev["freq"] * t) + 0.3*np.sin(2 * np.pi * ev["freq"] * 2.01 * t)
                
                wave = wave * envelope * (ev["amp"] * 0.3)
                
                # Распределение по стерео-каналам
                pan = ev["pan"]
                left_amp = (1.0 - pan) / 2.0
                right_amp = (1.0 + pan) / 2.0
                
                audio[start_sample:start_sample+length_samples, 0] += wave * left_amp
                audio[start_sample:start_sample+length_samples, 1] += wave * right_amp

        # Улучшенный реверб
        delay1 = int(0.3 * self.sample_rate)
        delay2 = int(0.7 * self.sample_rate)
        audio[delay1:, 0] += audio[:-delay1, 0] * 0.4
        audio[delay1:, 1] += audio[:-delay1, 1] * 0.4
        audio[delay2:, 0] += audio[:-delay2, 0] * 0.2
        audio[delay2:, 1] += audio[:-delay2, 1] * 0.2

        max_val = np.max(np.abs(audio))
        if max_val > 0: audio = audio / max_val
        
        sf.write(self.output_wav, audio, self.sample_rate)
        print(f"✅ Сохранено стерео-аудио: {self.output_wav}")

    def export_to_abc(self, events, duration):
        print(f"[Гвидо д'Ареццо] Экспорт в валидную партитуру...")
        
        with open(self.output_abc, "w", encoding="utf-8") as f:
            f.write("X:1\nT:Astra Level 5 (Google AI)\nM:4/4\nL:1/4\nK:A\n") 
            
            last_time = 0.0
            for ev in events:
                # ФИКС 3: Правильный расчет паузы (учитываем длительность предыдущей ноты 0.5 сек)
                # Время в четвертях = (время_события - время_предыдущего_события)
                # Вычитаем 0.5, так как нота длится 2 четверти (половину такта)
                time_diff = ev["time"] - last_time
                rest = int((time_diff - 0.5) * 4) # 4 четверти в секунду при 60 BPM (условно)
                
                if rest > 0:
                    f.write(f"z{rest} ")
                elif rest < 0:
                    pass # Если накладывается, просто пропускаем паузу
                
                note = ev["note"]
                f.write(f"{note}2 ") 
                last_time = ev["time"]
                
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
        print("\n🚀 ГОТОВО! Level 5 от Google AI.")
