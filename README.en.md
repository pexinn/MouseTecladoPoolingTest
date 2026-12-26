**Idioma / Language:** [🇧🇷 Português](README.md) | [🇺🇸 English](README.en.md)

# Polling Rate Benchmark (Windows)

A lightweight, **zero-dependency pure Python** tool to measure the real-world impact of mouse and keyboard **polling rates** (`1000 Hz`, `2000 Hz`, `4000 Hz`, `8000 Hz`) on Windows 10/11 — featuring a **live bilingual UI (`PT-BR` / `English`)** and an **automatic recommendation engine**.

![Polling Rate Benchmark (EN)](assets/screenshot-en.png)

---

## Why Test? (The Hidden Stutter)

Using a **higher polling rate** (`2000 Hz`, `4000 Hz`, `8000 Hz`) doubles or multiplies the number of USB/HID interrupts Windows has to process every second. On many PCs — especially with peripheral software or browser WebHID tabs left open — this can cause **micro-stutters, frame-time spikes, and 1% Low drops** that people often blame on their GPU, drivers, or game optimization **without ever suspecting their mouse or keyboard**.

This tool lets you test and compare your own peripherals side by side in under a minute (and even **isolate mouse vs. keyboard**).

---

## How to Download & Run (Step by Step)

### Option 1 — Ready-to-Run `.exe` (Easiest — No Python Required!)

1. Go to **[Releases](https://github.com/pexinn/MouseTecladoPoolingTest/releases/latest)**.
2. Download **`PollingRateBenchmark-v1.0.0-win64.exe`**.
3. **Double-click** to launch!
   - *Note:* because it is not digitally signed with a paid certificate, Windows SmartScreen may show a blue warning. Click *More info* → *Run anyway* (source code is open, `SHA256` checksums are listed on the Release, and the build workflow is in `.github/workflows/build-release.yml`).

### Option 2 — Python Version (Lightweight `.zip` with Assisted Installer)

1. Download **`PollingRateBenchmark-v1.0.0-python.zip`** from **[Releases](https://github.com/pexinn/MouseTecladoPoolingTest/releases/latest)** (or click **`<> Code`** → **`Download ZIP`**).
2. Extract the `.zip` (right-click → **`Extract All...`**).
3. **Double-click `run.bat`**:
   - If you **already have** Python 3.10+, it launches immediately.
   - If you **don't have** Python, `run.bat` shows a guided menu: **`[1]` auto-install Python 3.12 via `winget`** or **`[2]` open `python.org/downloads`** (remember to check **`"Add python.exe to PATH"`**).
   - Zero `pip install` needed!

### Option 3 — With Git (Terminal)

```powershell
git clone https://github.com/pexinn/MouseTecladoPoolingTest.git
cd MouseTecladoPoolingTest
python polling_bench.py
```

---

## How to Run a Test Inside the App

1. **Language:** the app starts in **PT-BR** by default. Click **`EN`** in the top-right corner at any time to switch to English.
2. **Close peripheral software / WebHID tabs** (e.g., Chrome configurator pages) before measuring — they significantly inflate USB/HID overhead.
3. **Baseline profile:** set both mouse and keyboard to **`1000 Hz`** and click **`1. 1000 Hz (Ref)`**.
4. **Follow the large color-coded banner + countdown + audio beeps:**
   - **Amber (`3..2..1`):** let go of mouse and keyboard.
   - **Red (`IDLE`):** do not touch anything for 10s (profile baseline).
   - **Blue (`4..3..2..1`):** get your hand ready and keep the window focused.
   - **Green (`ACTIVE`):** move the mouse in continuous circles and alternate `W/A/S/D` for 10s.
5. **Comparison profile:** switch to **`2000 Hz`** (or `4000 / 8000 Hz`), close the configurator software, and click the matching button.
   - *Tip:* to find out whether the overhead comes from the **mouse** or the **keyboard**, also run **`3. Mouse 2k + KB 1k`** and **`4. Mouse 1k + KB 2k`**.
6. Read the **Automatic Recommendation** and percentage deltas in the table. Click **`Copy Report`** to share your results!

---

## What It Measures

- **True Mouse Hz (avg / 1s peak)** via foreground *Win32 Raw Input* (bypasses Windows 11's 125 Hz background coalescing).
- **Total CPU usage (%)**, **Interrupts/s**, and **DPC Time (%)** via Windows PDH (`PdhAddEnglishCounterW`, works on any Windows locale).
- **Multi-core throughput (`ticks/s`)** and **1% worst stability (`p99 ms`)** under full load (`BELOW_NORMAL_PRIORITY_CLASS`).

---

## How to Interpret the Recommendation

- **Low impact (`> -2.5%` throughput and `< +12%` p99):** safe to use the higher polling rate.
- **Moderate impact (`-2.5%` to `-5%` throughput or `+12%` to `+25%` p99):** viable for competitive play; for efficiency/battery life, `1000 Hz` (or `Keyboard 2000 Hz + Mouse 1000 Hz`) is usually better.
- **High impact (`<= -5%` throughput or `>= +25%` p99):** recommended to stay on `1000 Hz` (especially for the mouse).

> **Technical note:** because the Python listener processes every `WM_INPUT` message on the main thread, real FPS loss in native C++ games is typically **even smaller** than shown in this synthetic benchmark. Use it as a controlled A/B comparison for your own PC.

---

## Quick FAQ

- **Windows SmartScreen warning when opening `run.bat`?** Click *More info* → *Run anyway* (normal for any downloaded `.bat` script; the source code is completely open for review).
- **Any `pip` dependencies?** None! Pure Python stdlib (including Tkinter).
- **Where are results saved?** Locally in `polling_results.json` in the same folder (ignored by `.gitignore`).
- **Headless self-test:** run `python polling_bench.py --selftest`.

---

## License

MIT — see [LICENSE](LICENSE).

---

## ☕ Buy Me a Coffee (Pix)

If this tool helped you track down hidden stutters or tune your setup, feel free to support with a coffee via Pix (Brazil):

![Buy me a coffee via Pix](assets/pix-qr.png)

- **Pix Key (random):** `3182d0f3-1261-48ad-ad30-cddce89f49f7`
- **Pix Copy & Paste:**

```text
00020126580014br.gov.bcb.pix01363182d0f3-1261-48ad-ad30-cddce89f49f75204000053039865802BR5922Polling Rate Benchmark6006BRASIL62070503***63044CB4
```
