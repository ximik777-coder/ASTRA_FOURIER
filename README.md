# 🌌 ASTRA_FOURIER: Сонификация Вселенной

> *«Сорок тысяч лет назад в тишине пещер прозвучал из кости первый чистый звук...»*

**ASTRA_FOURIER** — это не просто скрипт на Python. Это мост между светом далеких галактик и музыкой, которую мы слышим. Это open-source движок для **Data Sonification** (перевода данных в звук), который берет реальные снимки телескопов NASA (Hubble, James Webb, Roman) и преобразует их в математически выверенные музыкальные партитуры.

Проект является практической реализацией научно-философского трактата **«2500 лет звука»**, объединяя античную математику, физику волн, теорию информации и современные нейросети в единый пайплайн.

---

## 🔄 Пайплайн: От фотона до симфонии

```mermaid
graph TD
    A[📸 Снимок NASA] --> B(⚙️ ASTRA_FOURIER: Python Engine)
    B -->|Анализ яркости & Цвета| C[🎼 ABC-Партитура]
    B -->|Аддитивный синтез| D[🔊 Raw WAV (Сырой звук)]
    C --> E(🤖 AI Music Model: ACE-Step / Suno Local)
    E --> F[🎻 Финальный трек (Symphony)]
    D --> F
    
    style A fill:#1f2937,stroke:#3b82f6,stroke-width:2px,color:#fff
    style B fill:#111827,stroke:#f59e0b,stroke-width:2px,color:#fff
    style E fill:#111827,stroke:#10b981,stroke-width:2px,color:#fff
    style F fill:#3b82f6,stroke:#fff,stroke-width:2px,color:#fff
