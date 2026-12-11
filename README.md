# ASTRA_FOURIER 🌌🎵

**ASTRA_FOURIER** — это open-source движок для сонификации космических данных (Data Sonification). Он берет снимки глубокого космоса (NASA Hubble, James Webb, Roman) и преобразует их в математически точные музыкальные партитуры, которые затем можно воспроизвести через AI-музыкальные движки (ACE-Step, Suno Local).

Проект основан на научно-философском трактате **«2500 лет звука: От монохорда Пифагора до локальной студии»**, связывая воедино математику Пифагора, преобразования Фурье, теорему Котельникова-Шеннона и современные нейросети.

---

## 🔄 Пайплайн проекта (Data Pipeline)

```mermaid
graph TD
    A[📸 Снимок NASA] --> B(⚙️ ASTRA_FOURIER: Python Engine)
    B -->|Анализ яркости & Цвета| C[🎼 ABC-Партитура]
    B -->|Синтез по Фурье| D[🔊 Raw WAV (Сырой звук)]
    C --> E(🤖 AI Music Model: ACE-Step / YuE2)
    E --> F[🎻 Финальный трек (Symphony)]
    D --> F
    
    style A fill:#1f2937,stroke:#3b82f6,stroke-width:2px,color:#fff
    style B fill:#111827,stroke:#f59e0b,stroke-width:2px,color:#fff
    style E fill:#111827,stroke:#10b981,stroke-width:2px,color:#fff
    style F fill:#3b82f6,stroke:#fff,stroke-width:2px,color:#fff
