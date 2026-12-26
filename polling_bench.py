"""
Polling Rate Benchmark for Windows (1000 Hz vs 2000 Hz vs 4000/8000 Hz)
-----------------------------------------------------------------------
Zero-dependency pure Python tool (stdlib only) to measure the real impact of
mouse and keyboard polling rates on Windows 10/11, with live bilingual UI
(PT-BR default / English) and an automatic recommendation engine.
"""

from __future__ import annotations

import ctypes
from ctypes import wintypes
import hashlib
import json
import multiprocessing
import os
import platform
import queue
import random
import statistics
import sys
import threading
import time
import winreg
import zlib
from pathlib import Path

try:
    import winsound
except ImportError:  # pragma: no cover
    winsound = None

APP_DIR = (
    Path(sys.executable).resolve().parent
    if getattr(sys, "frozen", False)
    else Path(__file__).resolve().parent
)
RESULTS_PATH = APP_DIR / "polling_results.json"

PIX_KEY = "3182d0f3-1261-48ad-ad30-cddce89f49f7"
PIX_BRCODE = (
    "00020126580014br.gov.bcb.pix01363182d0f3-1261-48ad-ad30-cddce89f49f7"
    "5204000053039865802BR5922Polling Rate Benchmark6006BRASIL62070503***63044CB4"
)
PIX_QR_SMALL_B64 = (
    "iVBORw0KGgoAAAANSUhEUgAAAG4AAABuAQAAAADuIBtWAAABtklEQVR42rVVywoYMQiU5ir4KwGv"
    "Qn5dyFXwVwSvQmqhh5b12AYWdhl8zDhm4f15Cv7hZwHRpuULRKF+wN+nnkFceILq9UXV+JaYcRhO"
    "qBOmRuWIOuv+VfxM6PN7xT2cprqA9vsMPTcrik1qaf06MBIMXWxJ6xvLwVfJ0GBCn9PjpFSnb1fP"
    "9kY/Wlk61N3wUlorIR1icefyx/je5S96oW5nDVsyaIUbwi7SOsu+6LqtcLUSzfyLSrfEcSyf5YCu"
    "rCrJihh09vNcs2xlDLHbXPphLPdvLHE9uY5gdr8oQOiDFdD4MP3yOK7YlCZvWDeF2iO0/c28K4Td"
    "PKSGGSG0vkqMCvqNjYwlco67DF3ZKnntOFAfUOfL7T0UzkErXAo3QGzdQefc7FvAspdtyEzJvYFH"
    "VG3wZE+pd6QZlw91McnxiYF+tSoq46plnGfQKm/dQyaxKL5o7RKyo6emPTr46GQG4sDorTSoeO+0"
    "qENXZrmVblvSpt1HPX6bTg06A3kE3jjNeLpz7JQrZEy+0rYxA7FM3mh0XWS6AGtE72GpwPPOVLfH"
    "0yucaeNdt4i1N2LHoNX/+i/8BJarTtBSKsoMAAAAAElFTkSuQmCC"
)
PIX_QR_LARGE_B64 = (
    "iVBORw0KGgoAAAANSUhEUgAAAR0AAAEdAQAAAAAZEY7WAAADMklEQVR42u1aMa6jUBAbluKVOQI3"
    "CRdDAikXS27yjpCSAmXW9pBfbLO/WvmvQhElQDEMfh7bL5F/P/b43PS56Uff9IyIIbdpv0ZMe1wO"
    "fmwR83PBlVhz/xXfOP7xTSx8zXyg+vaKJXZVOj9javdYJl21LXyJ9niOPe+XTPZ5qp94jikG+8KX"
    "aSde2utysPdr8tsPKDxv6HiMnaf4CLcec7oXToznEYDKLfEIxySUoPrDHONklUL2nx/erKIDNII+"
    "AyroMyG/djDNenKmNR2OSTx3kGDEfsW6xOLcyOi+hXNdstnA+MFRpCUJJoyaR2kNlQeY8HwE9DnF"
    "iXXOeHGyxVfBm2Q+E+NJjIsnrTEu9gbQX6DDr8mZtUytO76x42uXvhJe9qEI5eAyNcb4UdKqQauc"
    "AJFMCb4A68kZ7HipQ2hCLE6q3ADatxCZG09OTvsSJwK1jnYSvHHhI5fkmG8xO6rcLrrBFErrwqPg"
    "vbLPY6pcatvurVUOsneWRKyaaYjAjtnNO97LSMxf365Yoeg9rNvDeADJJ7PPoHByIl7AQAsqbXt3"
    "5vFNspvCEHjWuVdIo6t6azosWBShJCWiOLHWqnfhhAU858ppL+8cZYOoBZz1uOQgybyz46g5kz/Z"
    "cWd1GDQN5YCSDuhkFXqhwr2tkRBd91JVnKEU5WRCmn7rXIVKUCHWKU7ENBXBmRdOd0ztvZ3OYaAM"
    "uFIGWE9OYpw+OWI5KXyut3AKdWOM7/ScBDW5pMZO11swT2sZt2WvNIXaFouTwz8W78kp+1AS8ajM"
    "rb3JPNvDnMcZYinllE/eC+PouPXkZGwoTiyJSCleXgi0bp4d1mZEY8ystpPROY+YaXnvAQkRJJRJ"
    "8Scj/kpwzUPPLGQP+CbDRjJX8ulNh4xPtN8jQiE26mGKX7wDoZRNw2pUPj4R8hBeYe6A3jsS7f52"
    "QNrGkmrxdvlRcX4qSBGyaeLeZG6/6wYSrFFZ47OLCZv9znJtDUKmRDkgaRVzB1SFb0w+mZRz7Nwv"
    "23nVv/CDufINwlBLkjxO5Cibc8e4OHFXNKS0ltze/HeWI7SDn/c6DX7h9or3HtDnv0afm/7nm34D"
    "nuqPi+lDNJoAAAAASUVORK5CYII="
)

# (key, expected_mouse_hz)
PROFILE_KEYS: list[tuple[str, int]] = [
    ("1000_1000", 1000),
    ("2000_2000", 2000),
    ("m2000_k1000", 2000),
    ("m1000_k2000", 1000),
    ("4000_plus", 4000),
]
PROFILE_EXP_HZ: dict[str, int] = dict(PROFILE_KEYS)

# ---------------------------------------------------------------------------
# Localization (PT-BR default + English)
# ---------------------------------------------------------------------------
I18N: dict[str, dict[str, object]] = {
    "pt": {
        "window_title": "Polling Rate Benchmark — Teste de Desempenho (Windows)",
        "header_title": "Polling Rate Benchmark — Mouse & Teclado",
        "beep_label": "Avisos sonoros (Beep)",
        "raw_ok": "Raw Input Foreground OK (sem limite 125 Hz)",
        "raw_err": "ERRO Raw Input: {err}",
        "hero_ready_title": "Escolha um perfil abaixo para iniciar",
        "hero_ready_sub": "Cada perfil mede automaticamente PARADO (10s) + ATIVO (10s) com contagem e bipes sonoros.",
        "mouse_live": "MOUSE AO VIVO",
        "kbd_live": "TECLADO AO VIVO",
        "stutter_tip": (
            "💡 Polling rate alto (2000–8000 Hz) pode gerar micro-stutters e quedas no 1% Low que você "
            "nem desconfia serem do mouse ou do teclado — feche softwares/abas WebHID e teste abaixo."
        ),
        "cancel": "Cancelar",
        "cancelling": "Cancelando execução atual...",
        "profiles": {
            "1000_1000": ("1000 Hz (Ref)", "Mouse 1k + Tecl 1k"),
            "2000_2000": ("2000 Hz", "Mouse 2k + Tecl 2k"),
            "m2000_k1000": ("Mouse 2k + Tecl 1k", "Isolar Mouse"),
            "m1000_k2000": ("Mouse 1k + Tecl 2k", "Isolar Teclado"),
            "4000_plus": ("4000 / 8000 Hz", "Alto Polling"),
        },
        "tab_dash": "  Recomendação & Comparação (%)  ",
        "tab_report": "  Relatório Completo (Texto)  ",
        "rec_tag": "RECOMENDAÇÃO AUTOMÁTICA",
        "coffee_title": "☕ Me pague um café",
        "copy_pix": "Copiar Pix",
        "zoom_qr": "Ampliar QR",
        "compare_against": "Comparar perfis contra:",
        "cols": {
            "perfil": "Perfil",
            "modo": "Modo",
            "hz": "Mouse Hz (méd/pico)",
            "cpu": "CPU%",
            "ints": "Int/s",
            "dpc": "DPC%",
            "ticks": "Ticks/s",
            "dticks": "Δ Ticks/s",
            "p99": "p99 (ms)",
            "dp99": "Δ p99",
        },
        "mode_idle": "Parado",
        "mode_active": "Ativo",
        "foot_saved": "Resultados salvos automaticamente em: {name}",
        "copy_report": "Copiar Relatório",
        "finish_save": "Concluir e Salvar",
        "copied_report": "Relatório copiado para a área de transferência!",
        "copied_pix": "Chave Pix copiada: {key}",
        "copied_brcode": "Pix Copia e Cola copiado para a área de transferência!",
        "modal_title": "☕ Me pague um café (Pix)",
        "modal_head": "☕ Me pague um café via Pix",
        "modal_sub": "Escaneie o QR Code com o app do seu banco ou copie a chave abaixo:",
        "modal_key_label": "Chave Pix (aleatória):",
        "modal_copy_key": "Copiar Chave Pix",
        "modal_copy_brcode": "Copiar Copia e Cola",
        "cd_idle_title": "✋ PREPARE-SE: SOLTE MOUSE E TECLADO!",
        "cd_idle_sub": "[{nice}] Vamos medir o baseline parado deste perfil (10 segundos).",
        "cd_idle_prog": "[{nice}] Preparando etapa PARADO (3s)...",
        "run_idle_title": "🛑 PARADO! NÃO TOQUE EM NADA",
        "run_idle_sub": "[{nice}] Mantenha as mãos longe do mouse e do teclado.",
        "run_idle_alert": "⚠️ MOVIMENTO DETECTADO — SOLTE O MOUSE E O TECLADO!",
        "cd_active_title": "⚡ PREPARE A MÃO! MOVA EM...",
        "cd_active_sub": "[{nice}] Mantenha esta janela em foco — círculos com mouse + W/A/S/D!",
        "cd_active_prog": "[{nice}] Preparando etapa ATIVO (4s)...",
        "run_active_title": "🟢 MOVA O MOUSE EM CÍRCULOS + W/A/S/D AGORA!",
        "run_active_sub": "[{nice}] Movimento contínuo e constante até o cronômetro zerar.",
        "run_active_alert": "⚡ MEXA O MOUSE MAIS RÁPIDO E SEM PARAR! (círculos + W/A/S/D)",
        "stage_idle": "PARADO",
        "stage_active": "ATIVO",
        "phase_a": "[{nice}] {stage} — Fase A/2: Overhead no Windows...",
        "phase_b": "[{nice}] {stage} — Fase B/2: Carga máxima ({threads} threads)...",
        "done_title": "✅ {nice} CONCLUÍDO!",
        "done_sub": "Veja a recomendação e os percentuais na tabela abaixo. Meça outro perfil para comparar.",
        "done_prog": "Perfil '{nice}' salvo em {name}.",
        "cancel_title": "Teste '{nice}' cancelado",
        "cancel_sub": "Nenhum dado parcial foi salvo. Escolha um perfil abaixo quando quiser tentar novamente.",
        "ready_prog": "Pronto.",
        "err_raw_title": "Erro ao ativar captura Raw Input",
        "err_run_title": "Erro durante a medição",
        "err_run_msg": "Erro ao medir {nice}: {exc}",
        "rec_need_two": "Meça pelo menos 2 perfis (ex.: 1000 Hz e 2000 Hz) para receber uma recomendação personalizada.",
        "rec_need_two_b1": (
            "Atenção: polling rate alto (2000–8000 Hz) pode gerar micro-stutters e quedas no 1% Low "
            "que você muitas vezes culpa na GPU ou no jogo — sem desconfiar do mouse ou do teclado."
        ),
        "rec_need_two_b2": "Sugestão: comece por '1000 Hz (Ref)' e depois teste '2000 Hz' (ou '4000 / 8000 Hz').",
        "rec_need_two_b3": "Feche softwares de periféricos / abas WebHID no Chrome durante os testes para resultados mais limpos.",
        "rec_low_head": "Com base nos seus resultados, recomendo usar {prim}!",
        "rec_low_detail": "O impacto ativo de {prim} vs {ref} foi baixo ({dt} throughput | {dp} p99).",
        "rec_mod_kb_head": (
            "Com base nos seus resultados, recomendo Teclado em 2000 Hz + Mouse em 1000 Hz "
            "(ou ambos em 2000 Hz se o foco for competitivo)."
        ),
        "rec_mod_head": (
            "Com base nos seus resultados, {prim} é viável para competitivo "
            "(impacto moderado) — ou fique em {ref} para máxima eficiência/bateria."
        ),
        "rec_mod_detail": "{prim} vs {ref}: {dt} throughput | {dp} p99 | {di} interrupções/s.",
        "rec_high_kb_head": "Com base nos seus resultados, recomendo manter o Mouse em 1000 Hz e deixar apenas o Teclado em 2000 Hz.",
        "rec_high_head": "Com base nos seus resultados, recomendo ficar em {ref}!",
        "rec_high_detail": "{prim} teve alto impacto vs {ref} ({dt} throughput | {dp} p99).",
        "rec_idle_b": "Parado (idle): {prim} variou apenas {di} vs {ref} (o custo real acontece quando você movimenta o mouse).",
        "rec_iso_b": (
            "Isolamento Mouse vs Teclado: Teclado em 2000 Hz teve custo quase zero "
            "({mk_dt} ticks/s), enquanto o Mouse em 2000 Hz concentrou a perda ({mr_dt} ticks/s, {mr_di} interrupções/s)."
        ),
        "rec_extra_b": "{name}: {dt} throughput ativo | {dp} p99 ({cls}).",
        "cls_low": "baixo impacto",
        "cls_moderate": "impacto moderado",
        "cls_high": "alto impacto",
        "rec_quality_b": (
            "Aviso de qualidade: Hz medido abaixo do esperado em {list}. "
            "Refaça esses perfis mexendo o mouse continuamente com a janela em foco."
        ),
        "rec_tip_b": (
            "Dica: feche abas WebHID/softwares de periféricos antes de jogar; em jogos nativos (C++), "
            "a perda real de FPS costuma ser menor que neste teste sintético."
        ),
        "rep_title": "=== POLLING RATE BENCHMARK — RELATÓRIO ===",
        "rep_rec": "RECOMENDAÇÃO: {headline}",
        "rep_ref": "Referência: {name} ({key})",
        "rep_hz_note": "  (MouseHz = média / pico 1s capturado em foreground sem coalescing de 125 Hz)",
        "rep_move_hdr": "=== CUSTO INTERNO DO MOVIMENTO (Ativo vs Parado do próprio perfil) ===",
        "rep_active_hdr": "=== COMPARAÇÃO ATIVO vs ATIVO (contra {name}) ===",
    },
    "en": {
        "window_title": "Polling Rate Benchmark — Performance Test (Windows)",
        "header_title": "Polling Rate Benchmark — Mouse & Keyboard",
        "beep_label": "Audio cues (Beep)",
        "raw_ok": "Foreground Raw Input OK (no 125 Hz cap)",
        "raw_err": "Raw Input ERROR: {err}",
        "hero_ready_title": "Choose a profile below to start",
        "hero_ready_sub": "Each profile automatically measures IDLE (10s) + ACTIVE (10s) with countdown & audio beeps.",
        "mouse_live": "LIVE MOUSE",
        "kbd_live": "LIVE KEYBOARD",
        "stutter_tip": (
            "💡 High polling rates (2000–8000 Hz) can cause micro-stutters and 1% Low drops that you "
            "may never suspect come from your mouse or keyboard — close WebHID/peripheral apps and test below."
        ),
        "cancel": "Cancel",
        "cancelling": "Cancelling current run...",
        "profiles": {
            "1000_1000": ("1000 Hz (Ref)", "Mouse 1k + KB 1k"),
            "2000_2000": ("2000 Hz", "Mouse 2k + KB 2k"),
            "m2000_k1000": ("Mouse 2k + KB 1k", "Isolate Mouse"),
            "m1000_k2000": ("Mouse 1k + KB 2k", "Isolate Keyboard"),
            "4000_plus": ("4000 / 8000 Hz", "High Polling"),
        },
        "tab_dash": "  Recommendation & Comparison (%)  ",
        "tab_report": "  Full Report (Text)  ",
        "rec_tag": "AUTOMATIC RECOMMENDATION",
        "coffee_title": "☕ Buy me a coffee",
        "copy_pix": "Copy Pix",
        "zoom_qr": "Enlarge QR",
        "compare_against": "Compare profiles against:",
        "cols": {
            "perfil": "Profile",
            "modo": "Mode",
            "hz": "Mouse Hz (avg/peak)",
            "cpu": "CPU%",
            "ints": "Int/s",
            "dpc": "DPC%",
            "ticks": "Ticks/s",
            "dticks": "Δ Ticks/s",
            "p99": "p99 (ms)",
            "dp99": "Δ p99",
        },
        "mode_idle": "Idle",
        "mode_active": "Active",
        "foot_saved": "Results auto-saved to: {name}",
        "copy_report": "Copy Report",
        "finish_save": "Finish & Save",
        "copied_report": "Report copied to clipboard!",
        "copied_pix": "Pix key copied: {key}",
        "copied_brcode": "Pix Copy & Paste copied to clipboard!",
        "modal_title": "☕ Buy me a coffee (Pix)",
        "modal_head": "☕ Buy me a coffee via Pix",
        "modal_sub": "Scan the QR Code with your banking app (Brazil) or copy the key below:",
        "modal_key_label": "Pix Key (random):",
        "modal_copy_key": "Copy Pix Key",
        "modal_copy_brcode": "Copy Pix Code",
        "cd_idle_title": "✋ GET READY: RELEASE MOUSE & KEYBOARD!",
        "cd_idle_sub": "[{nice}] Measuring this profile's idle baseline (10 seconds).",
        "cd_idle_prog": "[{nice}] Preparing IDLE stage (3s)...",
        "run_idle_title": "🛑 IDLE! DO NOT TOUCH ANYTHING",
        "run_idle_sub": "[{nice}] Keep your hands off the mouse and keyboard.",
        "run_idle_alert": "⚠️ MOVEMENT DETECTED — RELEASE MOUSE & KEYBOARD!",
        "cd_active_title": "⚡ HAND READY! MOVE IN...",
        "cd_active_sub": "[{nice}] Keep this window focused — mouse circles + W/A/S/D!",
        "cd_active_prog": "[{nice}] Preparing ACTIVE stage (4s)...",
        "run_active_title": "🟢 MOVE MOUSE IN CIRCLES + W/A/S/D NOW!",
        "run_active_sub": "[{nice}] Continuous steady movement until the timer hits zero.",
        "run_active_alert": "⚡ MOVE THE MOUSE FASTER & NON-STOP! (circles + W/A/S/D)",
        "stage_idle": "IDLE",
        "stage_active": "ACTIVE",
        "phase_a": "[{nice}] {stage} — Phase A/2: Windows overhead...",
        "phase_b": "[{nice}] {stage} — Phase B/2: Full load ({threads} threads)...",
        "done_title": "✅ {nice} COMPLETE!",
        "done_sub": "Check the recommendation and percentages below. Run another profile to compare.",
        "done_prog": "Profile '{nice}' saved to {name}.",
        "cancel_title": "Test '{nice}' cancelled",
        "cancel_sub": "No partial data was saved. Pick a profile below whenever you want to retry.",
        "ready_prog": "Ready.",
        "err_raw_title": "Failed to enable Raw Input capture",
        "err_run_title": "Error during measurement",
        "err_run_msg": "Error measuring {nice}: {exc}",
        "rec_need_two": "Run at least 2 profiles (e.g., 1000 Hz and 2000 Hz) to get a personalized recommendation.",
        "rec_need_two_b1": (
            "Warning: high polling rates (2000–8000 Hz) can cause micro-stutters and 1% Low drops "
            "often blamed on your GPU or game — without suspecting your mouse or keyboard."
        ),
        "rec_need_two_b2": "Tip: start with '1000 Hz (Ref)', then test '2000 Hz' (or '4000 / 8000 Hz').",
        "rec_need_two_b3": "Close peripheral software / WebHID browser tabs during tests for cleaner results.",
        "rec_low_head": "Based on your results, I recommend using {prim}!",
        "rec_low_detail": "Active impact of {prim} vs {ref} was low ({dt} throughput | {dp} p99).",
        "rec_mod_kb_head": (
            "Based on your results, I recommend Keyboard at 2000 Hz + Mouse at 1000 Hz "
            "(or both at 2000 Hz if focused on competitive play)."
        ),
        "rec_mod_head": (
            "Based on your results, {prim} is viable for competitive play "
            "(moderate impact) — or stay on {ref} for maximum efficiency/battery life."
        ),
        "rec_mod_detail": "{prim} vs {ref}: {dt} throughput | {dp} p99 | {di} interrupts/s.",
        "rec_high_kb_head": "Based on your results, I recommend keeping the Mouse at 1000 Hz and only the Keyboard at 2000 Hz.",
        "rec_high_head": "Based on your results, I recommend staying on {ref}!",
        "rec_high_detail": "{prim} showed high impact vs {ref} ({dt} throughput | {dp} p99).",
        "rec_idle_b": "Idle: {prim} changed by only {di} vs {ref} (the real cost happens while moving the mouse).",
        "rec_iso_b": (
            "Mouse vs Keyboard isolation: Keyboard at 2000 Hz had near-zero cost "
            "({mk_dt} ticks/s), while Mouse at 2000 Hz caused the drop ({mr_dt} ticks/s, {mr_di} interrupts/s)."
        ),
        "rec_extra_b": "{name}: {dt} active throughput | {dp} p99 ({cls}).",
        "cls_low": "low impact",
        "cls_moderate": "moderate impact",
        "cls_high": "high impact",
        "rec_quality_b": (
            "Quality warning: measured Hz was lower than expected in {list}. "
            "Re-run those profiles moving the mouse continuously with this window focused."
        ),
        "rec_tip_b": (
            "Tip: close WebHID tabs/peripheral software before gaming; in native C++ games, "
            "real FPS loss is usually smaller than in this synthetic test."
        ),
        "rep_title": "=== POLLING RATE BENCHMARK — REPORT ===",
        "rep_rec": "RECOMMENDATION: {headline}",
        "rep_ref": "Reference: {name} ({key})",
        "rep_hz_note": "  (MouseHz = avg / 1s peak captured in foreground without 125 Hz coalescing)",
        "rep_move_hdr": "=== INTERNAL MOVEMENT COST (Active vs Idle within each profile) ===",
        "rep_active_hdr": "=== ACTIVE vs ACTIVE COMPARISON (against {name}) ===",
    },
}


def tr(lang: str, msg_key: str, **kwargs) -> str:
    table = I18N.get(lang, I18N["pt"])
    val = str(table.get(msg_key, I18N["pt"].get(msg_key, msg_key)))
    return val.format(**kwargs) if kwargs else val


def profile_label(lang: str, key: str) -> tuple[str, str]:
    profs = I18N.get(lang, I18N["pt"])["profiles"]
    assert isinstance(profs, dict)
    return profs.get(key, (key, ""))


def crc16_ccitt(data: bytes) -> str:
    crc = 0xFFFF
    for b in data:
        crc ^= b << 8
        for _ in range(8):
            if crc & 0x8000:
                crc = ((crc << 1) ^ 0x1021) & 0xFFFF
            else:
                crc = (crc << 1) & 0xFFFF
    return f"{crc:04X}"


# ---------------------------------------------------------------------------
# System Hardware Detection (generic for any Windows 10/11 PC)
# ---------------------------------------------------------------------------
def detect_system_info() -> dict[str, str | int]:
    cpu_name = ""
    try:
        with winreg.OpenKey(
            winreg.HKEY_LOCAL_MACHINE,
            r"HARDWARE\DESCRIPTION\System\CentralProcessor\0",
        ) as key:
            val, _ = winreg.QueryValueEx(key, "ProcessorNameString")
            cpu_name = " ".join(str(val).split())
    except OSError:
        cpu_name = platform.processor() or "Unknown CPU"

    threads = os.cpu_count() or 1
    os_label = f"Windows {platform.release()}"
    build = 0
    try:
        wv = sys.getwindowsversion()
        build = int(wv.build)
        os_name = "Windows 11" if build >= 22000 else "Windows 10"
        os_label = f"{os_name} (Build {build})"
    except Exception:
        pass

    return {
        "cpu_name": cpu_name,
        "threads": threads,
        "os_label": os_label,
        "build": build,
    }


# ---------------------------------------------------------------------------
# Win32 Constants & Types (explicit 64-bit safe definitions)
# ---------------------------------------------------------------------------
WPARAM = ctypes.c_size_t
LPARAM = ctypes.c_ssize_t
LRESULT = ctypes.c_ssize_t
HWND = wintypes.HWND
HANDLE = wintypes.HANDLE
DWORD = wintypes.DWORD
UINT = wintypes.UINT

WM_INPUT = 0x00FF
GWLP_WNDPROC = -4
RIDEV_REMOVE = 0x00000001
RIDEV_INPUTSINK = 0x00000100
RID_HEADER = 0x10000005
RIM_TYPEMOUSE = 0
RIM_TYPEKEYBOARD = 1

BELOW_NORMAL_PRIORITY_CLASS = 0x00004000
PDH_FMT_DOUBLE = 0x00000200
PDH_CSTATUS_VALID_DATA = 0x00000000
PDH_CSTATUS_NEW_DATA = 0x00000001

WNDPROC = ctypes.WINFUNCTYPE(LRESULT, HWND, UINT, WPARAM, LPARAM)


class RAWINPUTDEVICE(ctypes.Structure):
    _fields_ = [
        ("usUsagePage", ctypes.c_ushort),
        ("usUsage", ctypes.c_ushort),
        ("dwFlags", DWORD),
        ("hwndTarget", HWND),
    ]


class RAWINPUTHEADER(ctypes.Structure):
    _fields_ = [
        ("dwType", DWORD),
        ("dwSize", DWORD),
        ("hDevice", HANDLE),
        ("wParam", WPARAM),
    ]


class FILETIME(ctypes.Structure):
    _fields_ = [
        ("dwLowDateTime", DWORD),
        ("dwHighDateTime", DWORD),
    ]


class _PDH_VALUE_UNION(ctypes.Union):
    _fields_ = [
        ("longValue", ctypes.c_long),
        ("doubleValue", ctypes.c_double),
        ("largeValue", ctypes.c_longlong),
        ("AnsiStringValue", ctypes.c_char_p),
        ("WideStringValue", ctypes.c_wchar_p),
    ]


class PDH_FMT_COUNTERVALUE(ctypes.Structure):
    _fields_ = [
        ("CStatus", DWORD),
        ("value", _PDH_VALUE_UNION),
    ]


def _setup_win32_protos():
    user32 = ctypes.windll.user32
    kernel32 = ctypes.windll.kernel32

    kernel32.GetCurrentProcess.argtypes = []
    kernel32.GetCurrentProcess.restype = HANDLE

    kernel32.SetPriorityClass.argtypes = [HANDLE, DWORD]
    kernel32.SetPriorityClass.restype = wintypes.BOOL

    kernel32.GetProcessTimes.argtypes = [
        HANDLE,
        ctypes.POINTER(FILETIME),
        ctypes.POINTER(FILETIME),
        ctypes.POINTER(FILETIME),
        ctypes.POINTER(FILETIME),
    ]
    kernel32.GetProcessTimes.restype = wintypes.BOOL

    user32.GetParent.argtypes = [HWND]
    user32.GetParent.restype = HWND

    user32.SetWindowLongPtrW.argtypes = [HWND, ctypes.c_int, ctypes.c_void_p]
    user32.SetWindowLongPtrW.restype = ctypes.c_void_p

    user32.CallWindowProcW.argtypes = [ctypes.c_void_p, HWND, UINT, WPARAM, LPARAM]
    user32.CallWindowProcW.restype = LRESULT

    user32.RegisterRawInputDevices.argtypes = [
        ctypes.POINTER(RAWINPUTDEVICE),
        UINT,
        UINT,
    ]
    user32.RegisterRawInputDevices.restype = wintypes.BOOL

    user32.GetRawInputData.argtypes = [
        ctypes.c_void_p,
        UINT,
        ctypes.c_void_p,
        ctypes.POINTER(UINT),
        UINT,
    ]
    user32.GetRawInputData.restype = UINT

    return user32, kernel32


def _filetime_to_sec(ft: FILETIME) -> float:
    ticks = (ft.dwHighDateTime << 32) | ft.dwLowDateTime
    return ticks / 10_000_000.0


def _get_process_cpu_sec(kernel32) -> float:
    c_t, e_t, k_t, u_t = FILETIME(), FILETIME(), FILETIME(), FILETIME()
    if kernel32.GetProcessTimes(
        kernel32.GetCurrentProcess(),
        ctypes.byref(c_t),
        ctypes.byref(e_t),
        ctypes.byref(k_t),
        ctypes.byref(u_t),
    ):
        return _filetime_to_sec(k_t) + _filetime_to_sec(u_t)
    return 0.0


def _percentile(sorted_vals: list[float], pct: float) -> float:
    if not sorted_vals:
        return 0.0
    if len(sorted_vals) == 1:
        return sorted_vals[0]
    pos = (len(sorted_vals) - 1) * (pct / 100.0)
    lo = int(pos)
    hi = min(lo + 1, len(sorted_vals) - 1)
    frac = pos - lo
    return sorted_vals[lo] * (1.0 - frac) + sorted_vals[hi] * frac


def pct_change(new_val: float, ref_val: float) -> float | None:
    if ref_val is None or abs(ref_val) < 1e-9:
        return None
    return ((new_val - ref_val) / ref_val) * 100.0


def fmt_pct(val: float | None, plus: bool = True, decimals: int = 2) -> str:
    if val is None:
        return "n/a"
    sign = "+" if (plus and val > 0) else ""
    return f"{sign}{val:.{decimals}f}%"


def play_cue(kind: str, enabled: bool) -> None:
    if not enabled or winsound is None:
        return
    patterns: dict[str, list[tuple[int, int]]] = {
        "tick": [(650, 65)],
        "idle_start": [(440, 140)],
        "active_start": [(880, 90), (1320, 150)],
        "done": [(880, 80), (1175, 140)],
    }
    seq = patterns.get(kind)
    if not seq:
        return

    def _run() -> None:
        try:
            for freq, dur in seq:
                winsound.Beep(freq, dur)
        except Exception:
            pass

    threading.Thread(target=_run, daemon=True).start()


# ---------------------------------------------------------------------------
# 1. Foreground Win32 Raw Input Hook (unthrottled WM_INPUT on Tk top HWND)
# ---------------------------------------------------------------------------
class ForegroundRawInputHook:
    def __init__(self) -> None:
        self.user32, self.kernel32 = _setup_win32_protos()
        self.top_hwnd: int | None = None
        self._old_wndproc: int | None = None
        self._wndproc_cb = None
        self.installed = False
        self.error = ""

        self._lock = threading.Lock()
        self._hdr = RAWINPUTHEADER()
        self._hdr_size = ctypes.sizeof(RAWINPUTHEADER)
        self._cb_size = UINT(self._hdr_size)

        self._capturing = False
        self._cap_start_ns = 0
        self._cap_start_cpu_s = 0.0
        self._mouse_events = 0
        self._kbd_events = 0
        self._last_mouse_ns = 0
        self._mouse_intervals_ms: list[float] = []
        self._mouse_buckets: dict[int, int] = {}
        self._max_intervals = 40_000

        self._live_last_t = time.perf_counter()
        self._live_mouse_cnt = 0
        self._live_kbd_cnt = 0

    def install(self, root) -> bool:
        try:
            root.update_idletasks()
            tk_hwnd = int(root.winfo_id())
            parent = self.user32.GetParent(tk_hwnd)
            top_hwnd = int(parent) if parent else tk_hwnd
            self.top_hwnd = top_hwnd

            rids = (RAWINPUTDEVICE * 2)()
            rids[0].usUsagePage = 0x01
            rids[0].usUsage = 0x02
            rids[0].dwFlags = RIDEV_INPUTSINK
            rids[0].hwndTarget = top_hwnd
            rids[1].usUsagePage = 0x01
            rids[1].usUsage = 0x06
            rids[1].dwFlags = RIDEV_INPUTSINK
            rids[1].hwndTarget = top_hwnd

            ok = self.user32.RegisterRawInputDevices(rids, 2, ctypes.sizeof(RAWINPUTDEVICE))
            if not ok:
                err = ctypes.GetLastError()
                self.error = f"RegisterRawInputDevices failed (err={err})"
                return False

            self._wndproc_cb = WNDPROC(self._wnd_proc)
            cb_ptr = ctypes.cast(self._wndproc_cb, ctypes.c_void_p)
            old_ptr = self.user32.SetWindowLongPtrW(top_hwnd, GWLP_WNDPROC, cb_ptr)
            if not old_ptr:
                err = ctypes.GetLastError()
                self.error = f"SetWindowLongPtrW failed (err={err})"
                self._unregister_devices()
                return False

            self._old_wndproc = int(old_ptr)
            self.installed = True
            self.error = ""
            return True
        except Exception as exc:
            self.error = str(exc)
            return False

    def _wnd_proc(self, hwnd, msg, wparam, lparam):
        try:
            if msg == WM_INPUT:
                self._cb_size.value = self._hdr_size
                got = self.user32.GetRawInputData(
                    ctypes.c_void_p(lparam),
                    RID_HEADER,
                    ctypes.byref(self._hdr),
                    ctypes.byref(self._cb_size),
                    self._hdr_size,
                )
                if got == self._hdr_size:
                    dw_type = self._hdr.dwType
                    now_ns = time.perf_counter_ns()
                    with self._lock:
                        if dw_type == RIM_TYPEMOUSE:
                            self._live_mouse_cnt += 1
                            if self._capturing:
                                self._mouse_events += 1
                                if self._last_mouse_ns > 0:
                                    dt_ms = (now_ns - self._last_mouse_ns) / 1e6
                                    if 0.0 < dt_ms < 50.0 and len(self._mouse_intervals_ms) < self._max_intervals:
                                        self._mouse_intervals_ms.append(dt_ms)
                                self._last_mouse_ns = now_ns
                                bucket = (now_ns - self._cap_start_ns) // 100_000_000
                                self._mouse_buckets[bucket] = self._mouse_buckets.get(bucket, 0) + 1
                        elif dw_type == RIM_TYPEKEYBOARD:
                            self._live_kbd_cnt += 1
                            if self._capturing:
                                self._kbd_events += 1
                return 0
        except Exception:
            pass

        if self._old_wndproc:
            return self.user32.CallWindowProcW(self._old_wndproc, hwnd, msg, wparam, lparam)
        return 0

    def start_capture(self) -> None:
        now_ns = time.perf_counter_ns()
        cpu_s = _get_process_cpu_sec(self.kernel32)
        with self._lock:
            self._cap_start_ns = now_ns
            self._cap_start_cpu_s = cpu_s
            self._mouse_events = 0
            self._kbd_events = 0
            self._last_mouse_ns = 0
            self._mouse_intervals_ms = []
            self._mouse_buckets = {}
            self._capturing = True

    def stop_capture(self, tag: str = "") -> dict:
        end_ns = time.perf_counter_ns()
        end_cpu_s = _get_process_cpu_sec(self.kernel32)
        with self._lock:
            self._capturing = False
            start_ns = self._cap_start_ns
            start_cpu_s = self._cap_start_cpu_s
            mouse_events = self._mouse_events
            kbd_events = self._kbd_events
            intervals = list(self._mouse_intervals_ms)
            buckets = dict(self._mouse_buckets)

        dur_s = max((end_ns - start_ns) / 1e9, 1e-6)
        cpu_used_s = max(end_cpu_s - start_cpu_s, 0.0)
        listener_cpu_pct = (cpu_used_s / dur_s) * 100.0

        peak_1s = 0.0
        if buckets:
            min_b = min(buckets)
            max_b = max(buckets)
            if max_b - min_b < 9:
                peak_1s = sum(buckets.values()) / dur_s
            else:
                best = 0
                win_sum = 0
                for b in range(min_b, max_b + 1):
                    win_sum += buckets.get(b, 0)
                    if b - 10 >= min_b:
                        win_sum -= buckets.get(b - 10, 0)
                    if win_sum > best:
                        best = win_sum
                peak_1s = float(best)

        intervals.sort()
        median_ms = _percentile(intervals, 50.0) if intervals else 0.0
        p95_ms = _percentile(intervals, 95.0) if intervals else 0.0

        return {
            "tag": tag,
            "duration_s": round(dur_s, 3),
            "mouse_events": mouse_events,
            "mouse_hz_avg": round(mouse_events / dur_s, 1),
            "mouse_hz_peak_1s": round(peak_1s, 1),
            "mouse_interval_median_ms": round(median_ms, 3),
            "mouse_interval_p95_ms": round(p95_ms, 3),
            "kbd_events": kbd_events,
            "kbd_events_per_sec": round(kbd_events / dur_s, 1),
            "listener_cpu_pct": round(listener_cpu_pct, 3),
        }

    def read_live_rates(self) -> tuple[float, float]:
        now_t = time.perf_counter()
        with self._lock:
            dt = max(now_t - self._live_last_t, 1e-6)
            m_hz = self._live_mouse_cnt / dt
            k_hz = self._live_kbd_cnt / dt
            self._live_mouse_cnt = 0
            self._live_kbd_cnt = 0
            self._live_last_t = now_t
        return m_hz, k_hz

    def _unregister_devices(self) -> None:
        try:
            rids = (RAWINPUTDEVICE * 2)()
            rids[0].usUsagePage = 0x01
            rids[0].usUsage = 0x02
            rids[0].dwFlags = RIDEV_REMOVE
            rids[0].hwndTarget = None
            rids[1].usUsagePage = 0x01
            rids[1].usUsage = 0x06
            rids[1].dwFlags = RIDEV_REMOVE
            rids[1].hwndTarget = None
            self.user32.RegisterRawInputDevices(rids, 2, ctypes.sizeof(RAWINPUTDEVICE))
        except Exception:
            pass

    def uninstall(self) -> None:
        if self.installed and self.top_hwnd and self._old_wndproc:
            try:
                self.user32.SetWindowLongPtrW(
                    self.top_hwnd, GWLP_WNDPROC, ctypes.c_void_p(self._old_wndproc)
                )
            except Exception:
                pass
        self._unregister_devices()
        self.installed = False


# ---------------------------------------------------------------------------
# 2. PDH Kernel/CPU Performance Sampler (locale-independent English counters)
# ---------------------------------------------------------------------------
class PdhSampler:
    def __init__(self) -> None:
        self.pdh = ctypes.windll.pdh
        self.pdh.PdhOpenQueryW.argtypes = [
            wintypes.LPCWSTR,
            ctypes.c_size_t,
            ctypes.POINTER(ctypes.c_void_p),
        ]
        self.pdh.PdhOpenQueryW.restype = ctypes.c_long
        self.pdh.PdhAddEnglishCounterW.argtypes = [
            ctypes.c_void_p,
            wintypes.LPCWSTR,
            ctypes.c_size_t,
            ctypes.POINTER(ctypes.c_void_p),
        ]
        self.pdh.PdhAddEnglishCounterW.restype = ctypes.c_long
        self.pdh.PdhCollectQueryData.argtypes = [ctypes.c_void_p]
        self.pdh.PdhCollectQueryData.restype = ctypes.c_long
        self.pdh.PdhGetFormattedCounterValue.argtypes = [
            ctypes.c_void_p,
            DWORD,
            ctypes.POINTER(DWORD),
            ctypes.POINTER(PDH_FMT_COUNTERVALUE),
        ]
        self.pdh.PdhGetFormattedCounterValue.restype = ctypes.c_long
        self.pdh.PdhCloseQuery.argtypes = [ctypes.c_void_p]
        self.pdh.PdhCloseQuery.restype = ctypes.c_long

        self.query = ctypes.c_void_p()
        rc = self.pdh.PdhOpenQueryW(None, 0, ctypes.byref(self.query))
        if rc != 0:
            raise RuntimeError(f"PdhOpenQueryW failed: 0x{rc & 0xFFFFFFFF:X}")

        self.total_counters: dict[str, ctypes.c_void_p] = {}
        self.core_cpu_counters: list[ctypes.c_void_p] = []
        self.core_int_counters: list[ctypes.c_void_p] = []

        total_paths = {
            "cpu_total_pct": r"\Processor(_Total)\% Processor Time",
            "interrupt_pct": r"\Processor(_Total)\% Interrupt Time",
            "dpc_pct": r"\Processor(_Total)\% DPC Time",
            "interrupts_per_sec": r"\Processor(_Total)\Interrupts/sec",
            "dpcs_per_sec": r"\Processor(_Total)\DPCs Queued/sec",
        }
        for name, path in total_paths.items():
            h = ctypes.c_void_p()
            rc = self.pdh.PdhAddEnglishCounterW(self.query, path, 0, ctypes.byref(h))
            if rc != 0:
                self.close()
                raise RuntimeError(f"PdhAddEnglishCounterW({path}) failed: 0x{rc & 0xFFFFFFFF:X}")
            self.total_counters[name] = h

        n_cores = os.cpu_count() or 1
        for i in range(n_cores):
            hc = ctypes.c_void_p()
            hi = ctypes.c_void_p()
            rc1 = self.pdh.PdhAddEnglishCounterW(
                self.query, rf"\Processor({i})\% Processor Time", 0, ctypes.byref(hc)
            )
            rc2 = self.pdh.PdhAddEnglishCounterW(
                self.query, rf"\Processor({i})\Interrupts/sec", 0, ctypes.byref(hi)
            )
            if rc1 == 0:
                self.core_cpu_counters.append(hc)
            if rc2 == 0:
                self.core_int_counters.append(hi)

        self._last_prime = 0.0
        self.prime()

    def prime(self) -> None:
        self.pdh.PdhCollectQueryData(self.query)
        self._last_prime = time.perf_counter()

    def _read_double(self, handle: ctypes.c_void_p) -> float | None:
        fmt_val = PDH_FMT_COUNTERVALUE()
        rc = self.pdh.PdhGetFormattedCounterValue(handle, PDH_FMT_DOUBLE, None, ctypes.byref(fmt_val))
        if rc == 0 and fmt_val.CStatus in (PDH_CSTATUS_VALID_DATA, PDH_CSTATUS_NEW_DATA):
            return float(fmt_val.value.doubleValue)
        return None

    def sample(self) -> dict[str, float] | None:
        if time.perf_counter() - self._last_prime < 0.05:
            time.sleep(0.1)
        rc = self.pdh.PdhCollectQueryData(self.query)
        self._last_prime = time.perf_counter()
        if rc != 0:
            return None

        row: dict[str, float] = {}
        for name, h in self.total_counters.items():
            v = self._read_double(h)
            if v is not None:
                row[name] = v

        core_cpus = [v for h in self.core_cpu_counters if (v := self._read_double(h)) is not None]
        core_ints = [v for h in self.core_int_counters if (v := self._read_double(h)) is not None]
        if core_cpus:
            row["peak_core_cpu_pct"] = max(core_cpus)
        if core_ints:
            row["peak_core_interrupts_per_sec"] = max(core_ints)
        return row if row else None

    def collect_for(
        self,
        duration_s: float,
        interval_s: float = 0.25,
        stop_event: threading.Event | None = None,
        on_tick=None,
    ) -> dict:
        samples: list[dict[str, float]] = []
        self.prime()
        t_start = time.perf_counter()
        deadline = t_start + duration_s
        next_t = t_start + interval_s
        while True:
            if stop_event and stop_event.is_set():
                break
            now = time.perf_counter()
            if now >= deadline:
                break
            wait = min(next_t - now, deadline - now)
            if wait > 0:
                time.sleep(wait)
            s = self.sample()
            if s:
                samples.append(s)
            if on_tick is not None:
                on_tick(time.perf_counter() - t_start)
            next_t += interval_s

        keys = [
            "cpu_total_pct",
            "interrupt_pct",
            "dpc_pct",
            "interrupts_per_sec",
            "dpcs_per_sec",
            "peak_core_cpu_pct",
            "peak_core_interrupts_per_sec",
        ]
        summary: dict[str, float | int] = {"sample_count": len(samples)}
        for k in keys:
            vals = sorted(s[k] for s in samples if k in s)
            if vals:
                summary[f"{k}_mean"] = round(statistics.fmean(vals), 3)
                summary[f"{k}_p95"] = round(_percentile(vals, 95.0), 3)
            else:
                summary[f"{k}_mean"] = 0.0
                summary[f"{k}_p95"] = 0.0
        return summary

    def close(self) -> None:
        if self.query:
            self.pdh.PdhCloseQuery(self.query)
            self.query = ctypes.c_void_p()


# ---------------------------------------------------------------------------
# 3. Multi-Core CPU Throughput & Frame-Stability Microbenchmark
# ---------------------------------------------------------------------------
def cpu_load_worker(duration_s: float, start_barrier, out_q) -> None:
    kernel32 = ctypes.windll.kernel32
    kernel32.GetCurrentProcess.argtypes = []
    kernel32.GetCurrentProcess.restype = HANDLE
    kernel32.SetPriorityClass.argtypes = [HANDLE, DWORD]
    kernel32.SetPriorityClass.restype = wintypes.BOOL
    kernel32.SetPriorityClass(kernel32.GetCurrentProcess(), BELOW_NORMAL_PRIORITY_CLASS)

    buf = random.Random(42).randbytes(32768)
    times_ms: list[float] = []
    ticks = 0

    try:
        start_barrier.wait(timeout=15.0)
    except Exception:
        out_q.put((0, []))
        return

    t_end = time.perf_counter() + duration_s
    while True:
        t0 = time.perf_counter()
        if t0 >= t_end:
            break
        d = buf
        d = zlib.compress(d, level=1)
        d = zlib.compress(buf, level=1)
        d = zlib.compress(buf, level=1)
        d = zlib.compress(buf, level=1)
        hashlib.sha256(d).digest()
        t1 = time.perf_counter()
        times_ms.append((t1 - t0) * 1000.0)
        ticks += 1

    out_q.put((ticks, times_ms))


def run_cpu_load_benchmark(duration_s: float, n_workers: int | None = None) -> dict:
    if n_workers is None:
        n_workers = os.cpu_count() or 1
    barrier = multiprocessing.Barrier(n_workers)
    out_q = multiprocessing.Queue()
    procs = [
        multiprocessing.Process(target=cpu_load_worker, args=(duration_s, barrier, out_q), daemon=True)
        for _ in range(n_workers)
    ]
    t0 = time.perf_counter()
    for p in procs:
        p.start()

    total_ticks = 0
    all_times: list[float] = []
    for _ in range(n_workers):
        try:
            ticks, times_ms = out_q.get(timeout=duration_s + 20.0)
            total_ticks += ticks
            all_times.extend(times_ms)
        except queue.Empty:
            pass

    for p in procs:
        p.join(timeout=5.0)
        if p.is_alive():
            p.terminate()

    elapsed_wall = max(time.perf_counter() - t0, 1e-6)
    all_times.sort()
    return {
        "workers": n_workers,
        "target_duration_s": round(duration_s, 2),
        "wall_elapsed_s": round(elapsed_wall, 3),
        "total_ticks": total_ticks,
        "total_ticks_per_sec": round(total_ticks / duration_s, 2),
        "tick_mean_ms": round(statistics.fmean(all_times), 3) if all_times else 0.0,
        "tick_p95_ms": round(_percentile(all_times, 95.0), 3) if all_times else 0.0,
        "tick_p99_ms": round(_percentile(all_times, 99.0), 3) if all_times else 0.0,
    }


# ---------------------------------------------------------------------------
# 4. Comparison Engine & Automatic Recommendation Engine (Pure, Localized)
# ---------------------------------------------------------------------------
def compute_comparison_rows(results: dict[str, dict], ref_key: str, lang: str = "pt") -> list[dict]:
    ref = results.get(ref_key)
    ordered_keys = [k for k, _ in PROFILE_KEYS if k in results]
    for k in results:
        if k not in ordered_keys:
            ordered_keys.append(k)

    rows: list[dict] = []
    for k in ordered_keys:
        p = results[k]
        nice = profile_label(lang, k)[0] if k in PROFILE_EXP_HZ else p.get("nice_name", k)
        is_ref = k == ref_key

        for mode_key, mode_label in (
            ("idle", tr(lang, "mode_idle")),
            ("active", tr(lang, "mode_active")),
        ):
            dp = p.get(f"{mode_key}_desktop_pdh", {})
            di = p.get(f"{mode_key}_desktop_input", {})
            lb = p.get(f"{mode_key}_load_bench", {})

            ticks = lb.get("total_ticks_per_sec", 0.0)
            p99 = lb.get("tick_p99_ms", 0.0)
            cpu = dp.get("cpu_total_pct_mean", 0.0)
            ints = dp.get("interrupts_per_sec_mean", 0.0)
            dpc = dp.get("dpc_pct_mean", 0.0)
            hz_avg = di.get("mouse_hz_avg", 0.0)
            hz_peak = di.get("mouse_hz_peak_1s", 0.0)

            d_ticks = None
            d_p99 = None
            tag = "ref" if is_ref else "neutral"

            if ref and not is_ref:
                ref_lb = ref.get(f"{mode_key}_load_bench", {})
                d_ticks = pct_change(ticks, ref_lb.get("total_ticks_per_sec", 0.0))
                d_p99 = pct_change(p99, ref_lb.get("tick_p99_ms", 0.0))
                if d_ticks is not None:
                    if d_ticks <= -5.0 or (d_p99 is not None and d_p99 >= 25.0):
                        tag = "bad"
                    elif d_ticks <= -2.5 or (d_p99 is not None and d_p99 >= 12.0):
                        tag = "warn"
                    else:
                        tag = "good"

            rows.append(
                {
                    "profile_key": k,
                    "profile_name": f"{nice} (REF)" if is_ref else nice,
                    "mode": mode_label,
                    "mode_key": mode_key,
                    "hz_str": f"{hz_avg:.0f} / {hz_peak:.0f}",
                    "cpu_pct": cpu,
                    "int_s": ints,
                    "dpc_pct": dpc,
                    "ticks_s": ticks,
                    "d_ticks_pct": d_ticks,
                    "p99_ms": p99,
                    "d_p99_pct": d_p99,
                    "is_ref": is_ref,
                    "tag": tag,
                }
            )
    return rows


def generate_recommendation(results: dict[str, dict], ref_key: str = "1000_1000", lang: str = "pt") -> dict:
    if len(results) < 2 or ref_key not in results:
        return {
            "severity": "info",
            "headline": tr(lang, "rec_need_two"),
            "bullets": [
                tr(lang, "rec_need_two_b1"),
                tr(lang, "rec_need_two_b2"),
                tr(lang, "rec_need_two_b3"),
            ],
        }

    ref = results[ref_key]
    ref_name = profile_label(lang, ref_key)[0] if ref_key in PROFILE_EXP_HZ else ref.get("nice_name", ref_key)
    ref_idle_ticks = ref["idle_load_bench"]["total_ticks_per_sec"]
    ref_act_ticks = ref["active_load_bench"]["total_ticks_per_sec"]
    ref_act_p99 = ref["active_load_bench"]["tick_p99_ms"]

    def _stats(k: str) -> dict:
        p = results[k]
        return {
            "key": k,
            "name": profile_label(lang, k)[0] if k in PROFILE_EXP_HZ else p.get("nice_name", k),
            "exp_hz": PROFILE_EXP_HZ.get(k, 1000),
            "hz_avg": p["active_desktop_input"].get("mouse_hz_avg", 0.0),
            "d_ticks_idle": pct_change(p["idle_load_bench"]["total_ticks_per_sec"], ref_idle_ticks) or 0.0,
            "d_ticks_act": pct_change(p["active_load_bench"]["total_ticks_per_sec"], ref_act_ticks) or 0.0,
            "d_p99_act": pct_change(p["active_load_bench"]["tick_p99_ms"], ref_act_p99) or 0.0,
            "d_int_act": pct_change(
                p["active_desktop_pdh"]["interrupts_per_sec_mean"],
                ref["active_desktop_pdh"]["interrupts_per_sec_mean"],
            )
            or 0.0,
        }

    def _classify(st: dict) -> str:
        dt, dp = st["d_ticks_act"], st["d_p99_act"]
        if dt <= -5.0 or dp >= 25.0:
            return "high"
        if dt <= -2.5 or dp >= 12.0:
            return "moderate"
        return "low"

    others = [k for k, _ in PROFILE_KEYS if k in results and k != ref_key]
    for k in results:
        if k not in others and k != ref_key:
            others.append(k)
    stats_map = {k: _stats(k) for k in others}

    primary_key = (
        "2000_2000"
        if "2000_2000" in stats_map
        else ("4000_plus" if "4000_plus" in stats_map else others[0])
    )
    prim = stats_map[primary_key]
    prim_cls = _classify(prim)

    iso_bullet = None
    kb_free = False
    if "m1000_k2000" in stats_map and ("m2000_k1000" in stats_map or "2000_2000" in stats_map):
        mk = stats_map["m1000_k2000"]
        mouse_ref = stats_map.get("m2000_k1000") or stats_map["2000_2000"]
        if mk["d_ticks_act"] > -1.5 and mouse_ref["d_ticks_act"] < mk["d_ticks_act"] - 1.0:
            kb_free = True
            iso_bullet = tr(
                lang,
                "rec_iso_b",
                mk_dt=fmt_pct(mk["d_ticks_act"]),
                mr_dt=fmt_pct(mouse_ref["d_ticks_act"]),
                mr_di=fmt_pct(mouse_ref["d_int_act"], decimals=1),
            )

    if prim_cls == "low":
        severity = "good"
        headline = tr(lang, "rec_low_head", prim=prim["name"])
        verdict_detail = tr(
            lang,
            "rec_low_detail",
            prim=prim["name"],
            ref=ref_name,
            dt=fmt_pct(prim["d_ticks_act"]),
            dp=fmt_pct(prim["d_p99_act"], decimals=1),
        )
    elif prim_cls == "moderate":
        severity = "warn"
        headline = tr(lang, "rec_mod_kb_head") if kb_free else tr(lang, "rec_mod_head", prim=prim["name"], ref=ref_name)
        verdict_detail = tr(
            lang,
            "rec_mod_detail",
            prim=prim["name"],
            ref=ref_name,
            dt=fmt_pct(prim["d_ticks_act"]),
            dp=fmt_pct(prim["d_p99_act"], decimals=1),
            di=fmt_pct(prim["d_int_act"], decimals=1),
        )
    else:
        severity = "bad"
        headline = tr(lang, "rec_high_kb_head") if kb_free else tr(lang, "rec_high_head", ref=ref_name)
        verdict_detail = tr(
            lang,
            "rec_high_detail",
            prim=prim["name"],
            ref=ref_name,
            dt=fmt_pct(prim["d_ticks_act"]),
            dp=fmt_pct(prim["d_p99_act"], decimals=1),
        )

    bullets = [
        verdict_detail,
        tr(lang, "rec_idle_b", prim=prim["name"], di=fmt_pct(prim["d_ticks_idle"]), ref=ref_name),
    ]
    if iso_bullet:
        bullets.append(iso_bullet)

    for k, st in stats_map.items():
        if k == primary_key:
            continue
        cls_txt = tr(lang, f"cls_{_classify(st)}")
        bullets.append(
            tr(
                lang,
                "rec_extra_b",
                name=st["name"],
                dt=fmt_pct(st["d_ticks_act"]),
                dp=fmt_pct(st["d_p99_act"], decimals=1),
                cls=cls_txt,
            )
        )

    low_hz_profiles: list[str] = []
    for k in [ref_key] + others:
        p = results[k]
        exp_hz = PROFILE_EXP_HZ.get(k, 1000)
        hz_avg = p["active_desktop_input"].get("mouse_hz_avg", 0.0)
        if hz_avg < 400.0 or hz_avg < 0.65 * exp_hz:
            name = profile_label(lang, k)[0] if k in PROFILE_EXP_HZ else p.get("nice_name", k)
            low_hz_profiles.append(f"{name} ({hz_avg:.0f} Hz)")
    if low_hz_profiles:
        bullets.append(tr(lang, "rec_quality_b", list=", ".join(low_hz_profiles)))

    bullets.append(tr(lang, "rec_tip_b"))
    return {"severity": severity, "headline": headline, "bullets": bullets}


def build_text_report(
    results: dict[str, dict], ref_key: str, sys_info: dict | None = None, lang: str = "pt"
) -> str:
    sys_info = sys_info or detect_system_info()
    rec = generate_recommendation(results, ref_key, lang=lang)
    os_txt = "OS" if lang == "en" else "SO"
    lines: list[str] = [
        tr(lang, "rep_title"),
        f"CPU: {sys_info['cpu_name']} ({sys_info['threads']} threads) | {os_txt}: {sys_info['os_label']}",
        "",
        tr(lang, "rep_rec", headline=rec["headline"]),
    ]
    for b in rec["bullets"]:
        lines.append(f"  - {b}")

    if not results:
        return "\n".join(lines)

    ordered_keys = [k for k, _ in PROFILE_KEYS if k in results]
    for k in results:
        if k not in ordered_keys:
            ordered_keys.append(k)

    ref_name = profile_label(lang, ref_key)[0] if ref_key in PROFILE_EXP_HZ else ref_key
    lines.append("")
    lines.append(tr(lang, "rep_ref", name=ref_name, key=ref_key))
    lines.append("=" * 98)
    lines.append(
        f"{'Profile' if lang == 'en' else 'Perfil':<19} | "
        f"{'Mode' if lang == 'en' else 'Modo':<6} | {'MouseHz':>13} | {'Kbd':>5} | {'CPU%':>5} | "
        f"{'Int/s':>7} | {'DPC%':>5} | {'Ticks/s':>7} | {'p99 ms':>6}"
    )
    lines.append("-" * 98)
    for k in ordered_keys:
        p = results[k]
        nice = profile_label(lang, k)[0] if k in PROFILE_EXP_HZ else p.get("nice_name", k)
        for mk, ml in (("idle", tr(lang, "mode_idle")), ("active", tr(lang, "mode_active"))):
            dp = p[f"{mk}_desktop_pdh"]
            di = p[f"{mk}_desktop_input"]
            lb = p[f"{mk}_load_bench"]
            hz_str = f"{di['mouse_hz_avg']:>5.0f}/{di['mouse_hz_peak_1s']:<6.0f}"
            lines.append(
                f"{nice:<19} | {ml:<6} | {hz_str:>13} | {di['kbd_events_per_sec']:>5.1f} | "
                f"{dp['cpu_total_pct_mean']:>5.2f} | {dp['interrupts_per_sec_mean']:>7.0f} | "
                f"{dp['dpc_pct_mean']:>5.2f} | {lb['total_ticks_per_sec']:>7.1f} | "
                f"{lb['tick_p99_ms']:>6.2f}"
            )
    lines.append(tr(lang, "rep_hz_note"))

    lines.append("")
    lines.append(tr(lang, "rep_move_hdr"))
    for k in ordered_keys:
        p = results[k]
        nice = profile_label(lang, k)[0] if k in PROFILE_EXP_HZ else p.get("nice_name", k)
        i_dp, a_dp = p["idle_desktop_pdh"], p["active_desktop_pdh"]
        i_lb, a_lb = p["idle_load_bench"], p["active_load_bench"]
        d_cpu = a_dp["cpu_total_pct_mean"] - i_dp["cpu_total_pct_mean"]
        d_int = a_dp["interrupts_per_sec_mean"] - i_dp["interrupts_per_sec_mean"]
        d_ticks = pct_change(a_lb["total_ticks_per_sec"], i_lb["total_ticks_per_sec"])
        d_p99 = pct_change(a_lb["tick_p99_ms"], i_lb["tick_p99_ms"])
        d_int_p = pct_change(a_dp["interrupts_per_sec_mean"], i_dp["interrupts_per_sec_mean"])
        lines.append(
            f"  {nice:<19}: CPU {d_cpu:+5.2f} pp | Int/s {d_int:+8.0f} ({fmt_pct(d_int_p, decimals=1)}) | "
            f"Ticks/s {fmt_pct(d_ticks)} | p99 {fmt_pct(d_p99)}"
        )

    ref = results.get(ref_key)
    others = [k for k in ordered_keys if k != ref_key]
    if ref and others:
        lines.append("")
        lines.append(tr(lang, "rep_active_hdr", name=ref_name))
        for k in others:
            p = results[k]
            nice = profile_label(lang, k)[0] if k in PROFILE_EXP_HZ else p.get("nice_name", k)
            d_cpu = p["active_desktop_pdh"]["cpu_total_pct_mean"] - ref["active_desktop_pdh"]["cpu_total_pct_mean"]
            d_int = pct_change(
                p["active_desktop_pdh"]["interrupts_per_sec_mean"],
                ref["active_desktop_pdh"]["interrupts_per_sec_mean"],
            )
            d_ticks = pct_change(
                p["active_load_bench"]["total_ticks_per_sec"],
                ref["active_load_bench"]["total_ticks_per_sec"],
            )
            d_p99 = pct_change(
                p["active_load_bench"]["tick_p99_ms"],
                ref["active_load_bench"]["tick_p99_ms"],
            )
            lines.append(
                f"  {nice:<19}: CPU {d_cpu:+5.2f} pp | Int/s {fmt_pct(d_int, decimals=1)} | "
                f"Ticks/s {fmt_pct(d_ticks)} | p99 {fmt_pct(d_p99)}"
            )

    return "\n".join(lines)


def save_results(results: dict[str, dict], sys_info: dict | None = None, lang: str = "pt") -> None:
    payload = {
        "version": 3,
        "language": lang,
        "meta": {
            "system": sys_info or detect_system_info(),
            "saved_at": time.strftime("%Y-%m-%d %H:%M:%S"),
            "results_file": str(RESULTS_PATH),
        },
        "recommendation": generate_recommendation(results, "1000_1000", lang=lang),
        "profiles": results,
    }
    RESULTS_PATH.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")


# ---------------------------------------------------------------------------
# Headless --selftest Mode
# ---------------------------------------------------------------------------
def _make_mock_profile(
    key: str,
    cpu_i: float,
    int_i: float,
    ticks_i: float,
    p99_i: float,
    cpu_a: float,
    int_a: float,
    ticks_a: float,
    p99_a: float,
    hz: float,
) -> dict:
    def pdh(cpu, ints, dpc):
        return {
            "cpu_total_pct_mean": cpu,
            "interrupt_pct_mean": 0.6,
            "dpc_pct_mean": dpc,
            "interrupts_per_sec_mean": ints,
            "dpcs_per_sec_mean": 3000.0,
            "peak_core_cpu_pct_mean": cpu * 3.0,
            "peak_core_interrupts_per_sec_mean": ints / 4.0,
        }

    def inp(hz_val, kbd):
        return {
            "mouse_hz_avg": hz_val,
            "mouse_hz_peak_1s": hz_val * 1.02,
            "mouse_interval_median_ms": round(1000.0 / hz_val, 3) if hz_val else 0.0,
            "mouse_interval_p95_ms": round(1000.0 / hz_val, 3) if hz_val else 0.0,
            "kbd_events_per_sec": kbd,
        }

    def bench(t, p99):
        return {"total_ticks_per_sec": t, "tick_mean_ms": 3.6, "tick_p95_ms": p99 * 0.9, "tick_p99_ms": p99}

    return {
        "key": key,
        "nice_name": profile_label("pt", key)[0],
        "idle_desktop_pdh": pdh(cpu_i, int_i, 0.2),
        "idle_desktop_input": inp(0.0, 0.0),
        "idle_load_pdh": pdh(99.0, int_i + 10000, 0.2),
        "idle_load_input": inp(0.0, 0.0),
        "idle_load_bench": bench(ticks_i, p99_i),
        "active_desktop_pdh": pdh(cpu_a, int_a, 0.4),
        "active_desktop_input": inp(hz, 12.0),
        "active_load_pdh": pdh(99.2, int_a + 10000, 0.5),
        "active_load_input": inp(hz, 12.0),
        "active_load_bench": bench(ticks_a, p99_a),
    }


def _write_selftest_output(out_path: str | None, status: str, diag: dict, error: str | None = None) -> None:
    payload = {"status": status, **diag}
    if error:
        payload["error"] = error
    text = json.dumps(payload, indent=2, ensure_ascii=False)
    if out_path:
        Path(out_path).write_text(text, encoding="utf-8")
    stream = sys.stdout if status == "SELFTEST_V3_OK" else sys.stderr
    if stream is not None:
        stream.write(f"{status}{': ' + error if error else ''}\n{text}\n")
        stream.flush()


def run_selftest(out_path: str | None = None) -> int:
    import tkinter as tk

    diag: dict = {
        "version": 3,
        "frozen": bool(getattr(sys, "frozen", False)),
        "results_path": str(RESULTS_PATH),
    }
    sys_info = detect_system_info()
    diag["system_info"] = sys_info
    assert sys_info["cpu_name"], "CPU name empty"
    assert sys_info["threads"] >= 1, "Invalid thread count"

    hook = ForegroundRawInputHook()
    root = None
    try:
        root = tk.Tk()
        root.withdraw()
        ok = hook.install(root)
        diag["hook_installed"] = ok
        diag["old_wndproc_nonzero"] = bool(hook._old_wndproc)
        if not ok or not hook._old_wndproc:
            raise RuntimeError(f"ForegroundRawInputHook failed: {hook.error}")

        root.update()
        hook.start_capture()
        time.sleep(0.4)
        root.update()
        diag["raw_input_capture"] = hook.stop_capture("selftest")

        sampler = PdhSampler()
        try:
            time.sleep(0.25)
            samples = []
            for _ in range(2):
                time.sleep(0.25)
                s = sampler.sample()
                if s:
                    samples.append(s)
            if not samples:
                raise RuntimeError("PDH returned 0 samples")
            avg_int = statistics.fmean(s["interrupts_per_sec"] for s in samples)
            diag["pdh_interrupts_per_sec"] = round(avg_int, 1)
            diag["pdh_core_cpu_counters"] = len(sampler.core_cpu_counters)
            assert avg_int > 0, "Invalid interrupts/sec"
            assert len(sampler.core_cpu_counters) == os.cpu_count(), "Core counter mismatch"
        finally:
            sampler.close()

        load_res = run_cpu_load_benchmark(duration_s=1.0)
        diag["cpu_load_test"] = load_res
        assert load_res["total_ticks_per_sec"] > 0 and load_res["tick_p99_ms"] > 0

        # Validate both PT-BR and EN recommendation, table rows, and report
        base = _make_mock_profile("1000_1000", 5.5, 11000, 4500, 5.3, 6.8, 31000, 4300, 7.2, 995)
        iso_data = {
            "1000_1000": base,
            "2000_2000": _make_mock_profile("2000_2000", 5.8, 11500, 4490, 5.4, 8.2, 48000, 4140, 7.9, 900),
            "m2000_k1000": _make_mock_profile("m2000_k1000", 5.7, 11500, 4485, 5.4, 8.1, 49000, 4158, 7.8, 1995),
            "m1000_k2000": _make_mock_profile("m1000_k2000", 5.4, 11100, 4505, 5.2, 7.1, 32000, 4296, 7.0, 998),
        }

        rec_pt_low = generate_recommendation(
            {"1000_1000": base, "2000_2000": _make_mock_profile("2000_2000", 5.6, 11200, 4490, 5.3, 7.4, 48000, 4248, 7.6, 1990)},
            "1000_1000",
            lang="pt",
        )
        assert rec_pt_low["severity"] == "good" and "Com base nos seus resultados" in rec_pt_low["headline"]

        rec_en_low = generate_recommendation(
            {"1000_1000": base, "2000_2000": _make_mock_profile("2000_2000", 5.6, 11200, 4490, 5.3, 7.4, 48000, 4248, 7.6, 1990)},
            "1000_1000",
            lang="en",
        )
        assert rec_en_low["severity"] == "good" and "Based on your results" in rec_en_low["headline"]

        rec_pt_high = generate_recommendation(
            {"1000_1000": base, "2000_2000": _make_mock_profile("2000_2000", 5.8, 12000, 4470, 5.5, 12.0, 62000, 3965, 9.2, 1970)},
            "1000_1000",
            lang="pt",
        )
        assert rec_pt_high["severity"] == "bad"

        rec_pt_iso = generate_recommendation(iso_data, "1000_1000", lang="pt")
        rec_en_iso = generate_recommendation(iso_data, "1000_1000", lang="en")
        assert rec_pt_iso["severity"] == "warn" and rec_en_iso["severity"] == "warn"
        assert any("Isolamento Mouse vs Teclado" in b for b in rec_pt_iso["bullets"])
        assert any("Aviso de qualidade" in b for b in rec_pt_iso["bullets"])
        assert any("Mouse vs Keyboard isolation" in b for b in rec_en_iso["bullets"])
        assert any("Quality warning" in b for b in rec_en_iso["bullets"])

        rows_pt = compute_comparison_rows(iso_data, "1000_1000", lang="pt")
        rows_en = compute_comparison_rows(iso_data, "1000_1000", lang="en")
        assert rows_pt[0]["mode"] == "Parado" and rows_pt[1]["mode"] == "Ativo"
        assert rows_en[0]["mode"] == "Idle" and rows_en[1]["mode"] == "Active"

        rep_pt = build_text_report(iso_data, "1000_1000", sys_info, lang="pt")
        rep_en = build_text_report(iso_data, "1000_1000", sys_info, lang="en")
        assert "RECOMENDAÇÃO:" in rep_pt and "RECOMMENDATION:" in rep_en

        diag["i18n_check"] = {"pt": "OK", "en": "OK"}

        # Validate Pix BR Code CRC16-CCITT and embedded Tkinter QR images
        expected_crc = crc16_ccitt(PIX_BRCODE[:-4].encode("ascii"))
        assert expected_crc == PIX_BRCODE[-4:], f"Pix CRC mismatch: {expected_crc} vs {PIX_BRCODE[-4:]}"
        qr_small = tk.PhotoImage(data=PIX_QR_SMALL_B64)
        qr_large = tk.PhotoImage(data=PIX_QR_LARGE_B64)
        assert qr_small.width() >= 100 and qr_small.height() >= 100
        assert qr_large.width() >= 100 and qr_large.height() >= 100
        diag["pix_qr"] = {
            "crc_ok": True,
            "small_size": f"{qr_small.width()}x{qr_small.height()}",
            "large_size": f"{qr_large.width()}x{qr_large.height()}",
        }

        _write_selftest_output(out_path, "SELFTEST_V3_OK", diag)
        return 0
    except Exception as exc:
        _write_selftest_output(out_path, "SELFTEST_V3_FAIL", diag, error=str(exc))
        return 1
    finally:
        hook.uninstall()
        if root is not None:
            try:
                root.destroy()
            except Exception:
                pass


# ---------------------------------------------------------------------------
# 5. Interactive Bilingual Dark-Theme Tkinter GUI
# ---------------------------------------------------------------------------
class PollingBenchApp:
    BG = "#101216"
    CARD = "#1a1e26"
    SUBCARD = "#12151c"
    FG = "#eef0f5"
    MUTED = "#98a2b3"
    ACCENT = "#3b82f6"
    TEAL = "#0f766e"
    GREEN = "#22c55e"
    AMBER = "#f59e0b"
    RED = "#ef4444"
    BORDER = "#2a303c"

    def __init__(self, root) -> None:
        import tkinter as tk
        from tkinter import ttk

        self.tk = tk
        self.ttk = ttk
        self.root = root
        self.lang = "pt"  # Default: PT-BR
        self.sys_info = detect_system_info()

        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()
        w = min(1060, max(920, sw - 60))
        h = min(820, max(660, sh - 95))
        x = max(0, (sw - w) // 2)
        y = max(10, (sh - h) // 3)
        self.root.geometry(f"{w}x{h}+{x}+{y}")
        self.root.minsize(900, 640)
        self.root.configure(bg=self.BG)

        self.results: dict[str, dict] = {}
        self.running = False
        self.stop_event = threading.Event()
        self.ui_queue: queue.Queue = queue.Queue()
        self.ref_var = tk.StringVar(value="1000_1000")
        self.sound_var = tk.BooleanVar(value=True)
        self.profile_buttons: dict[str, tk.Button] = {}

        self._hero_mode = "ready"
        self._hero_base_sub = ""
        self._hero_border_a = self.BORDER
        self._hero_border_b = self.BORDER
        self._pulse_toggle = False
        self._last_done_key: str | None = None

        self.root.attributes("-topmost", True)
        self.root.after(700, lambda: self.root.attributes("-topmost", False))

        self.hook = ForegroundRawInputHook()
        self.hook.install(self.root)

        self._configure_styles()
        self._build_ui()
        self._apply_language()
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)
        self.root.after(180, self._poll_live_and_ui)

    def _t(self, msg_key: str, **kwargs) -> str:
        return tr(self.lang, msg_key, **kwargs)

    def _configure_styles(self) -> None:
        style = self.ttk.Style()
        try:
            style.theme_use("clam")
        except Exception:
            pass
        style.configure("TProgressbar", troughcolor="#252b36", background=self.ACCENT, thickness=12)
        style.configure("TNotebook", background=self.BG, borderwidth=0)
        style.configure(
            "TNotebook.Tab",
            background="#222732",
            foreground=self.MUTED,
            padding=(14, 6),
            font=("Segoe UI", 9, "bold"),
        )
        style.map(
            "TNotebook.Tab",
            background=[("selected", self.CARD)],
            foreground=[("selected", self.FG)],
        )
        style.configure(
            "Bench.Treeview",
            background="#111318",
            fieldbackground="#111318",
            foreground=self.FG,
            rowheight=25,
            borderwidth=0,
            font=("Consolas", 9),
        )
        style.configure(
            "Bench.Treeview.Heading",
            background="#222732",
            foreground=self.FG,
            font=("Segoe UI", 8, "bold"),
            relief="flat",
        )
        style.map("Bench.Treeview.Heading", background=[("active", "#2e3544")])

    def _build_ui(self) -> None:
        tk = self.tk
        ttk = self.ttk

        # --- Header ---
        hdr = tk.Frame(self.root, bg=self.BG)
        hdr.pack(fill="x", padx=18, pady=(12, 6))

        top_row = tk.Frame(hdr, bg=self.BG)
        top_row.pack(fill="x")
        self.lbl_header_title = tk.Label(
            top_row, text="", font=("Segoe UI", 15, "bold"), bg=self.BG, fg=self.FG
        )
        self.lbl_header_title.pack(side="left")

        # Right controls: Language switcher + Beep toggle
        right_ctrl = tk.Frame(top_row, bg=self.BG)
        right_ctrl.pack(side="right")

        lang_box = tk.Frame(right_ctrl, bg="#232833", highlightbackground=self.BORDER, highlightthickness=1)
        lang_box.pack(side="left", padx=(0, 12))
        self.btn_lang_pt = tk.Button(
            lang_box,
            text="PT-BR",
            font=("Segoe UI", 8, "bold"),
            relief="flat",
            padx=8,
            pady=2,
            cursor="hand2",
            command=lambda: self._set_language("pt"),
        )
        self.btn_lang_pt.pack(side="left")
        self.btn_lang_en = tk.Button(
            lang_box,
            text="EN",
            font=("Segoe UI", 8, "bold"),
            relief="flat",
            padx=8,
            pady=2,
            cursor="hand2",
            command=lambda: self._set_language("en"),
        )
        self.btn_lang_en.pack(side="left")

        self.chk_sound = tk.Checkbutton(
            right_ctrl,
            text="",
            variable=self.sound_var,
            bg=self.BG,
            fg=self.FG,
            selectcolor="#1f2430",
            activebackground=self.BG,
            activeforeground=self.FG,
            font=("Segoe UI", 9),
            cursor="hand2",
        )
        self.chk_sound.pack(side="left")

        sub = tk.Frame(hdr, bg=self.BG)
        sub.pack(fill="x", pady=(2, 0))
        tk.Label(
            sub,
            text=f"{self.sys_info['cpu_name']}  |  {self.sys_info['threads']} threads  |  {self.sys_info['os_label']}  |  ",
            font=("Segoe UI", 9),
            bg=self.BG,
            fg=self.MUTED,
        ).pack(side="left")
        self.lbl_raw_status = tk.Label(
            sub,
            text="",
            font=("Segoe UI", 9, "bold"),
            bg=self.BG,
            fg=self.GREEN if self.hook.installed else self.RED,
        )
        self.lbl_raw_status.pack(side="left")

        # --- HERO ACTION BANNER ---
        self.hero_frame = tk.Frame(
            self.root, bg="#1e2430", highlightbackground=self.BORDER, highlightthickness=3, height=88
        )
        self.hero_frame.pack(fill="x", padx=18, pady=(4, 6))
        self.hero_frame.pack_propagate(False)

        self.hero_inner = tk.Frame(self.hero_frame, bg="#1e2430")
        self.hero_inner.pack(fill="both", expand=True, padx=18, pady=8)

        self.hero_left = tk.Frame(self.hero_inner, bg="#1e2430")
        self.hero_left.pack(side="left", fill="both", expand=True)

        self.lbl_hero_title = tk.Label(
            self.hero_left, text="", font=("Segoe UI", 18, "bold"), bg="#1e2430", fg="#ffffff", anchor="w"
        )
        self.lbl_hero_title.pack(fill="x", anchor="w", pady=(2, 1))

        self.lbl_hero_sub = tk.Label(
            self.hero_left, text="", font=("Segoe UI", 10, "bold"), bg="#1e2430", fg="#cbd5e1", anchor="w"
        )
        self.lbl_hero_sub.pack(fill="x", anchor="w")

        self.lbl_hero_timer = tk.Label(
            self.hero_inner, text="--", font=("Segoe UI", 30, "bold"), bg="#1e2430", fg="#ffffff", width=4, anchor="e"
        )
        self.lbl_hero_timer.pack(side="right", padx=(12, 4))

        # --- Compact Telemetry Row + Stutter Tip + Progress + Cancel ---
        tele = tk.Frame(self.root, bg=self.CARD, highlightbackground=self.BORDER, highlightthickness=1)
        tele.pack(fill="x", padx=18, pady=(0, 6))

        m_box = tk.Frame(tele, bg=self.SUBCARD, padx=12, pady=5)
        m_box.pack(side="left", padx=(10, 6), pady=7)
        self.lbl_mouse_cap = tk.Label(m_box, text="", font=("Segoe UI", 7, "bold"), bg=self.SUBCARD, fg=self.MUTED)
        self.lbl_mouse_cap.pack()
        self.lbl_mouse_hz = tk.Label(
            m_box, text="0 Hz", font=("Segoe UI", 16, "bold"), bg=self.SUBCARD, fg=self.GREEN, width=9
        )
        self.lbl_mouse_hz.pack()

        k_box = tk.Frame(tele, bg=self.SUBCARD, padx=12, pady=5)
        k_box.pack(side="left", padx=6, pady=7)
        self.lbl_kbd_cap = tk.Label(k_box, text="", font=("Segoe UI", 7, "bold"), bg=self.SUBCARD, fg=self.MUTED)
        self.lbl_kbd_cap.pack()
        self.lbl_kbd_hz = tk.Label(
            k_box, text="0 ev/s", font=("Segoe UI", 16, "bold"), bg=self.SUBCARD, fg=self.AMBER, width=9
        )
        self.lbl_kbd_hz.pack()

        prog_wrap = tk.Frame(tele, bg=self.CARD)
        prog_wrap.pack(side="left", fill="x", expand=True, padx=12, pady=7)
        self.lbl_prog_text = tk.Label(
            prog_wrap,
            text="",
            font=("Segoe UI", 8, "bold"),
            bg=self.CARD,
            fg="#fbbf24",
            wraplength=560,
            justify="left",
            anchor="w",
        )
        self.lbl_prog_text.pack(fill="x", pady=(0, 4))
        self.progress = ttk.Progressbar(prog_wrap, mode="determinate", maximum=100)
        self.progress.pack(fill="x")

        self.btn_cancel = tk.Button(
            tele,
            text="",
            font=("Segoe UI", 9, "bold"),
            bg="#3f1d24",
            fg="#fca5a5",
            disabledforeground="#8c5a60",
            activebackground="#7f1d1d",
            activeforeground="#ffffff",
            relief="flat",
            padx=12,
            pady=8,
            cursor="hand2",
            state="disabled",
            command=self._cancel_run,
        )
        self.btn_cancel.pack(side="right", padx=(4, 10), pady=7)

        # --- 5 Profile Buttons ---
        btn_frame = tk.Frame(self.root, bg=self.BG)
        btn_frame.pack(fill="x", padx=18, pady=(0, 6))
        colors = {
            "1000_1000": (self.TEAL, "#0d9488"),
            "2000_2000": (self.ACCENT, "#2563eb"),
            "m2000_k1000": ("#6d28d9", "#7c3aed"),
            "m1000_k2000": ("#b45309", "#d97706"),
            "4000_plus": ("#be123c", "#e11d48"),
        }
        for idx, (key, _exp) in enumerate(PROFILE_KEYS):
            bg_c, act_c = colors[key]
            b = tk.Button(
                btn_frame,
                text="",
                font=("Segoe UI", 9, "bold"),
                bg=bg_c,
                fg="#ffffff",
                activebackground=act_c,
                activeforeground="#ffffff",
                relief="flat",
                padx=6,
                pady=7,
                cursor="hand2",
                command=lambda k=key: self._start_profile(k),
            )
            pad_l = 0 if idx == 0 else 3
            pad_r = 0 if idx == len(PROFILE_KEYS) - 1 else 3
            b.pack(side="left", expand=True, fill="x", padx=(pad_l, pad_r))
            self.profile_buttons[key] = b

        # --- Footer (packed BEFORE notebook with side="bottom" so buttons are never clipped) ---
        foot = tk.Frame(self.root, bg=self.BG)
        foot.pack(side="bottom", fill="x", padx=18, pady=(4, 10))
        self.lbl_foot = tk.Label(foot, text="", font=("Segoe UI", 8), bg=self.BG, fg=self.MUTED)
        self.lbl_foot.pack(side="left")

        self.btn_done = tk.Button(
            foot,
            text="",
            font=("Segoe UI", 9, "bold"),
            bg=self.GREEN,
            fg="#09150c",
            activebackground="#16a34a",
            activeforeground="#09150c",
            relief="flat",
            padx=14,
            pady=7,
            cursor="hand2",
            command=self._finish_and_exit,
        )
        self.btn_done.pack(side="right", padx=(8, 0))

        self.btn_copy = tk.Button(
            foot,
            text="",
            font=("Segoe UI", 9, "bold"),
            bg="#2b3342",
            fg=self.FG,
            activebackground="#3b465b",
            activeforeground=self.FG,
            relief="flat",
            padx=14,
            pady=7,
            cursor="hand2",
            command=self._copy_report,
        )
        self.btn_copy.pack(side="right")

        # --- Tabbed Results Area ---
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill="both", expand=True, padx=18, pady=(2, 4))

        tab_dash = tk.Frame(self.notebook, bg=self.CARD)
        tab_text = tk.Frame(self.notebook, bg=self.CARD)
        self.notebook.add(tab_dash, text="")
        self.notebook.add(tab_text, text="")

        # --- Top Row inside Tab 1: Recommendation (left) + Coffee Pix Card (right) ---
        tab1_top = tk.Frame(tab_dash, bg=self.CARD)
        tab1_top.pack(fill="x", padx=12, pady=(8, 5))

        self.rec_frame = tk.Frame(
            tab1_top, bg="#162032", highlightbackground="#3b82f6", highlightthickness=2, padx=14, pady=9
        )
        self.rec_frame.pack(side="left", fill="both", expand=True, padx=(0, 8))

        self.lbl_rec_tag = tk.Label(self.rec_frame, text="", font=("Segoe UI", 7, "bold"), bg="#162032", fg="#93c5fd")
        self.lbl_rec_tag.pack(anchor="w")
        self.lbl_rec_headline = tk.Label(
            self.rec_frame,
            text="",
            font=("Segoe UI", 12, "bold"),
            bg="#162032",
            fg="#ffffff",
            wraplength=700,
            justify="left",
            anchor="w",
        )
        self.lbl_rec_headline.pack(fill="x", pady=(1, 3))
        self.lbl_rec_bullets = tk.Label(
            self.rec_frame,
            text="",
            font=("Segoe UI", 9),
            bg="#162032",
            fg="#dbeafe",
            wraplength=700,
            justify="left",
            anchor="w",
        )
        self.lbl_rec_bullets.pack(fill="x")

        # Coffee / Pix Card
        coffee_frame = tk.Frame(
            tab1_top, bg="#1f1b13", highlightbackground="#f59e0b", highlightthickness=2, padx=10, pady=6
        )
        coffee_frame.pack(side="right", fill="y")

        self.lbl_coffee_title = tk.Label(
            coffee_frame, text="", font=("Segoe UI", 9, "bold"), bg="#1f1b13", fg="#fbbf24"
        )
        self.lbl_coffee_title.pack(pady=(0, 3))

        # Keep strong reference on self so Tk GC never clears PhotoImage
        self._pix_qr_small_img = tk.PhotoImage(data=PIX_QR_SMALL_B64)
        lbl_qr = tk.Label(coffee_frame, image=self._pix_qr_small_img, bg="#ffffff", bd=2, relief="flat", cursor="hand2")
        lbl_qr.pack()
        lbl_qr.bind("<Button-1>", lambda _e: self._open_pix_modal())

        tk.Label(
            coffee_frame,
            text=f"Pix: {PIX_KEY[:8]}...{PIX_KEY[-4:]}",
            font=("Consolas", 7),
            bg="#1f1b13",
            fg="#fde68a",
        ).pack(pady=(3, 3))

        cbtn_row = tk.Frame(coffee_frame, bg="#1f1b13")
        cbtn_row.pack(fill="x")
        self.btn_copy_pix = tk.Button(
            cbtn_row,
            text="",
            font=("Segoe UI", 7, "bold"),
            bg="#b45309",
            fg="#ffffff",
            activebackground="#d97706",
            activeforeground="#ffffff",
            relief="flat",
            padx=6,
            pady=3,
            cursor="hand2",
            command=self._copy_pix_key,
        )
        self.btn_copy_pix.pack(side="left", expand=True, fill="x", padx=(0, 2))
        self.btn_zoom_qr = tk.Button(
            cbtn_row,
            text="",
            font=("Segoe UI", 7, "bold"),
            bg="#2b3342",
            fg=self.FG,
            activebackground="#3b465b",
            activeforeground=self.FG,
            relief="flat",
            padx=6,
            pady=3,
            cursor="hand2",
            command=self._open_pix_modal,
        )
        self.btn_zoom_qr.pack(side="left", expand=True, fill="x", padx=(2, 0))

        # Reference Selector Bar
        ref_bar = tk.Frame(tab_dash, bg=self.CARD)
        ref_bar.pack(fill="x", padx=12, pady=(0, 4))
        self.lbl_compare_against = tk.Label(
            ref_bar, text="", font=("Segoe UI", 9, "bold"), bg=self.CARD, fg=self.MUTED
        )
        self.lbl_compare_against.pack(side="left", padx=(0, 8))
        self.combo_ref = ttk.Combobox(
            ref_bar,
            textvariable=self.ref_var,
            values=[k for k, _ in PROFILE_KEYS],
            state="readonly",
            width=16,
        )
        self.combo_ref.pack(side="left")
        self.combo_ref.bind("<<ComboboxSelected>>", lambda _e: self._refresh_views())

        # Comparison Treeview Table
        tbl_frame = tk.Frame(tab_dash, bg=self.CARD)
        tbl_frame.pack(fill="both", expand=True, padx=12, pady=(0, 10))

        cols = ("perfil", "modo", "hz", "cpu", "ints", "dpc", "ticks", "dticks", "p99", "dp99")
        self.tree = ttk.Treeview(tbl_frame, columns=cols, show="headings", style="Bench.Treeview", height=6)
        self._col_defs = [
            ("perfil", 165, "w"),
            ("modo", 65, "center"),
            ("hz", 130, "center"),
            ("cpu", 64, "e"),
            ("ints", 80, "e"),
            ("dpc", 62, "e"),
            ("ticks", 80, "e"),
            ("dticks", 82, "e"),
            ("p99", 74, "e"),
            ("dp99", 80, "e"),
        ]
        for cid, width, anchor in self._col_defs:
            self.tree.column(cid, width=width, minwidth=50, anchor=anchor)

        self.tree.tag_configure("ref", foreground="#93c5fd")
        self.tree.tag_configure("good", foreground="#4ade80")
        self.tree.tag_configure("warn", foreground="#fbbf24")
        self.tree.tag_configure("bad", foreground="#f87171")
        self.tree.tag_configure("neutral", foreground=self.FG)

        vsb = ttk.Scrollbar(tbl_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=vsb.set)
        self.tree.pack(side="left", fill="both", expand=True)
        vsb.pack(side="right", fill="y")

        # --- Tab 2: Detailed Text Report ---
        self.txt_report = tk.Text(
            tab_text,
            font=("Consolas", 9),
            bg="#111318",
            fg=self.FG,
            insertbackground=self.FG,
            relief="flat",
            wrap="none",
            padx=10,
            pady=8,
        )
        self.txt_report.pack(fill="both", expand=True, padx=12, pady=10)

    def _set_language(self, lang: str) -> None:
        if self.running or lang == self.lang:
            return
        self.lang = lang
        self._apply_language()

    def _apply_language(self) -> None:
        self.root.title(self._t("window_title"))
        self.lbl_header_title.config(text=self._t("header_title"))
        self.chk_sound.config(text=self._t("beep_label"))

        # Language switcher visual state
        if self.lang == "pt":
            self.btn_lang_pt.config(bg=self.ACCENT, fg="#ffffff", activebackground="#2563eb", activeforeground="#ffffff")
            self.btn_lang_en.config(bg="#232833", fg=self.MUTED, activebackground="#2f3646", activeforeground=self.FG)
        else:
            self.btn_lang_en.config(bg=self.ACCENT, fg="#ffffff", activebackground="#2563eb", activeforeground="#ffffff")
            self.btn_lang_pt.config(bg="#232833", fg=self.MUTED, activebackground="#2f3646", activeforeground=self.FG)

        raw_txt = self._t("raw_ok") if self.hook.installed else self._t("raw_err", err=self.hook.error)
        self.lbl_raw_status.config(text=raw_txt, fg=self.GREEN if self.hook.installed else self.RED)

        self.lbl_mouse_cap.config(text=self._t("mouse_live"))
        self.lbl_kbd_cap.config(text=self._t("kbd_live"))
        self.btn_cancel.config(text=self._t("cancel"))

        if not self.running:
            if self._hero_mode == "done" and self._last_done_key:
                nice = profile_label(self.lang, self._last_done_key)[0]
                self._set_hero(
                    "done", "#14532d", "#22c55e", "#22c55e",
                    self._t("done_title", nice=nice),
                    self._t("done_sub"),
                    "OK",
                    "#dcfce7",
                )
            else:
                self._set_hero(
                    "ready", "#1e2430", self.BORDER, self.BORDER,
                    self._t("hero_ready_title"),
                    self._t("hero_ready_sub"),
                    "--",
                    "#cbd5e1",
                )
            self.lbl_prog_text.config(text=self._t("stutter_tip"), fg="#fbbf24")

        self.notebook.tab(0, text=self._t("tab_dash"))
        self.notebook.tab(1, text=self._t("tab_report"))
        self.lbl_rec_tag.config(text=self._t("rec_tag"))
        self.lbl_coffee_title.config(text=self._t("coffee_title"))
        self.btn_copy_pix.config(text=self._t("copy_pix"))
        self.btn_zoom_qr.config(text=self._t("zoom_qr"))
        self.lbl_compare_against.config(text=self._t("compare_against"))

        cols_map = I18N[self.lang]["cols"]
        assert isinstance(cols_map, dict)
        for cid, _w, _a in self._col_defs:
            self.tree.heading(cid, text=cols_map[cid])

        self.lbl_foot.config(text=self._t("foot_saved", name=RESULTS_PATH.name), fg=self.MUTED)
        self.btn_copy.config(text=self._t("copy_report"))
        self.btn_done.config(text=self._t("finish_save"))

        self._refresh_views()

    def _set_hero(self, mode: str, bg: str, border_a: str, border_b: str,
                  title: str, sub: str, timer_txt: str, sub_fg: str = "#f1f5f9") -> None:
        self._hero_mode = mode
        self._hero_base_sub = sub
        self._hero_border_a = border_a
        self._hero_border_b = border_b
        self.hero_frame.config(bg=bg, highlightbackground=border_a)
        for w in (self.hero_inner, self.hero_left, self.lbl_hero_title, self.lbl_hero_sub, self.lbl_hero_timer):
            w.config(bg=bg)
        self.lbl_hero_title.config(text=title)
        self.lbl_hero_sub.config(text=sub, fg=sub_fg)
        self.lbl_hero_timer.config(text=timer_txt)

    def _set_buttons_state(self, running: bool) -> None:
        p_state = "disabled" if running else "normal"
        for b in self.profile_buttons.values():
            b.config(state=p_state)
        self.btn_done.config(state=p_state)
        self.btn_lang_pt.config(state=p_state)
        self.btn_lang_en.config(state=p_state)
        self.btn_cancel.config(state="normal" if running else "disabled")

    def _update_button_labels(self) -> None:
        for idx, (key, _exp) in enumerate(PROFILE_KEYS):
            name, desc = profile_label(self.lang, key)
            mark = " [OK]" if key in self.results else ""
            self.profile_buttons[key].config(text=f"{idx + 1}. {name}{mark}\n({desc})")

    def _start_profile(self, key: str) -> None:
        if self.running:
            return
        if not self.hook.installed:
            self._set_hero("error", "#7f1d1d", "#ef4444", "#ef4444", self._t("err_raw_title"), self.hook.error, "!")
            return
        self.running = True
        self.stop_event.clear()
        self._set_buttons_state(True)
        self.progress["value"] = 0
        threading.Thread(target=self._run_profile_worker, args=(key, self.lang), daemon=True).start()

    def _cancel_run(self) -> None:
        if self.running:
            self.stop_event.set()
            self.btn_cancel.config(state="disabled")
            self.lbl_prog_text.config(text=self._t("cancelling"))

    def _countdown(self, seconds: int, mode: str, bg: str, border_a: str, border_b: str,
                   title: str, sub: str, p_base: float, p_span: float, prog_label: str) -> bool:
        for sec in range(seconds, 0, -1):
            if self.stop_event.is_set():
                return False
            if sec <= 3:
                play_cue("tick", self.sound_var.get())
            pct = p_base + ((seconds - sec) / seconds) * p_span
            self.ui_queue.put(("hero", mode, bg, border_a, border_b, title, sub, str(sec), "#ffffff", pct, prog_label))
            deadline = time.perf_counter() + 1.0
            while time.perf_counter() < deadline:
                if self.stop_event.is_set():
                    return False
                time.sleep(0.05)
        return True

    def _run_stage(self, sampler: PdhSampler, nice: str, stage_key: str, is_active: bool,
                   p_base: float, p_span: float, run_lang: str) -> dict | None:
        if is_active:
            cd_ok = self._countdown(
                seconds=4,
                mode="active_cd",
                bg="#0369a1",
                border_a="#38bdf8",
                border_b="#bae6fd",
                title=tr(run_lang, "cd_active_title"),
                sub=tr(run_lang, "cd_active_sub", nice=nice),
                p_base=p_base,
                p_span=p_span * 0.25,
                prog_label=tr(run_lang, "cd_active_prog", nice=nice),
            )
            if not cd_ok:
                return None
            play_cue("active_start", self.sound_var.get())
            mode = "active_run"
            bg, ba, bb = "#15803d", "#4ade80", "#bbf7d0"
            title = tr(run_lang, "run_active_title")
            sub = tr(run_lang, "run_active_sub", nice=nice)
        else:
            cd_ok = self._countdown(
                seconds=3,
                mode="idle_cd",
                bg="#b45309",
                border_a="#fbbf24",
                border_b="#fef08a",
                title=tr(run_lang, "cd_idle_title"),
                sub=tr(run_lang, "cd_idle_sub", nice=nice),
                p_base=p_base,
                p_span=p_span * 0.2,
                prog_label=tr(run_lang, "cd_idle_prog", nice=nice),
            )
            if not cd_ok:
                return None
            play_cue("idle_start", self.sound_var.get())
            mode = "idle_run"
            bg, ba, bb = "#991b1b", "#ef4444", "#fca5a5"
            title = tr(run_lang, "run_idle_title")
            sub = tr(run_lang, "run_idle_sub", nice=nice)

        measure_base = p_base + p_span * (0.25 if is_active else 0.20)
        measure_span = p_span * (0.75 if is_active else 0.80)
        stage_label = tr(run_lang, "stage_active" if is_active else "stage_idle")

        def _tick_a(elapsed: float) -> None:
            rem = max(1, int(10.0 - elapsed + 0.99))
            pct = measure_base + (min(elapsed, 5.0) / 10.0) * measure_span
            self.ui_queue.put(
                ("hero", mode, bg, ba, bb, title, sub, f"{rem}s", "#f1f5f9", pct,
                 tr(run_lang, "phase_a", nice=nice, stage=stage_label))
            )

        _tick_a(0.0)
        self.hook.start_capture()
        desktop_pdh = sampler.collect_for(duration_s=5.0, interval_s=0.25, stop_event=self.stop_event, on_tick=_tick_a)
        desktop_input = self.hook.stop_capture(f"{stage_key}_desktop")
        if self.stop_event.is_set():
            return None

        def _tick_b(elapsed: float) -> None:
            rem = max(1, int(5.0 - elapsed + 0.99))
            pct = measure_base + ((5.0 + min(elapsed, 5.0)) / 10.0) * measure_span
            self.ui_queue.put(
                ("hero", mode, bg, ba, bb, title, sub, f"{rem}s", "#f1f5f9", pct,
                 tr(run_lang, "phase_b", nice=nice, stage=stage_label, threads=self.sys_info["threads"]))
            )

        _tick_b(0.0)
        self.hook.start_capture()
        load_holder: dict = {}

        def _bg_load() -> None:
            load_holder["data"] = run_cpu_load_benchmark(duration_s=5.0)

        lt = threading.Thread(target=_bg_load, daemon=True)
        lt.start()
        load_pdh = sampler.collect_for(duration_s=5.0, interval_s=0.25, stop_event=self.stop_event, on_tick=_tick_b)
        lt.join(timeout=20.0)
        load_input = self.hook.stop_capture(f"{stage_key}_load")
        if self.stop_event.is_set():
            return None

        return {
            "desktop_pdh": desktop_pdh,
            "desktop_input": desktop_input,
            "load_pdh": load_pdh,
            "load_input": load_input,
            "load_bench": load_holder.get("data", {}),
        }

    def _run_profile_worker(self, key: str, run_lang: str) -> None:
        nice = profile_label(run_lang, key)[0]
        sampler = None
        try:
            sampler = PdhSampler()
            idle = self._run_stage(sampler, nice, f"{key}_idle", is_active=False, p_base=0.0, p_span=50.0, run_lang=run_lang)
            if idle is None or self.stop_event.is_set():
                self.ui_queue.put(("cancelled", key))
                return

            active = self._run_stage(sampler, nice, f"{key}_active", is_active=True, p_base=50.0, p_span=50.0, run_lang=run_lang)
            if active is None or self.stop_event.is_set():
                self.ui_queue.put(("cancelled", key))
                return

            self.results[key] = {
                "key": key,
                "nice_name": nice,
                "timestamp": time.strftime("%H:%M:%S"),
                "idle_desktop_pdh": idle["desktop_pdh"],
                "idle_desktop_input": idle["desktop_input"],
                "idle_load_pdh": idle["load_pdh"],
                "idle_load_input": idle["load_input"],
                "idle_load_bench": idle["load_bench"],
                "active_desktop_pdh": active["desktop_pdh"],
                "active_desktop_input": active["desktop_input"],
                "active_load_pdh": active["load_pdh"],
                "active_load_input": active["load_input"],
                "active_load_bench": active["load_bench"],
            }
            save_results(self.results, self.sys_info, lang=run_lang)
            play_cue("done", self.sound_var.get())
            self.ui_queue.put(("profile_done", key))
        except Exception as exc:
            self.ui_queue.put(("error", tr(run_lang, "err_run_msg", nice=nice, exc=exc)))
        finally:
            if sampler:
                sampler.close()

    def _choose_ref_key(self) -> str:
        cur = self.ref_var.get()
        if cur in self.results:
            return cur
        if "1000_1000" in self.results:
            self.ref_var.set("1000_1000")
            return "1000_1000"
        if self.results:
            first = next(iter(self.results))
            self.ref_var.set(first)
            return first
        return "1000_1000"

    def _refresh_views(self) -> None:
        self._update_button_labels()
        ref_key = self._choose_ref_key()

        rec = generate_recommendation(self.results, ref_key, lang=self.lang)
        sev_palette = {
            "good": ("#0f2419", "#22c55e", "#4ade80", "#dcfce7"),
            "warn": ("#261f0f", "#f59e0b", "#fbbf24", "#fef3c7"),
            "bad": ("#2b1418", "#ef4444", "#f87171", "#fee2e2"),
            "info": ("#162032", "#3b82f6", "#93c5fd", "#dbeafe"),
        }
        rbg, rbd, rtag, rbul = sev_palette.get(rec["severity"], sev_palette["info"])
        self.rec_frame.config(bg=rbg, highlightbackground=rbd)
        self.lbl_rec_tag.config(bg=rbg, fg=rtag)
        self.lbl_rec_headline.config(bg=rbg, text=rec["headline"])
        self.lbl_rec_bullets.config(bg=rbg, fg=rbul, text="\n".join(f"• {b}" for b in rec["bullets"]))

        for item in self.tree.get_children():
            self.tree.delete(item)
        for r in compute_comparison_rows(self.results, ref_key, lang=self.lang):
            dt_s = "REF" if r["is_ref"] else fmt_pct(r["d_ticks_pct"])
            dp_s = "REF" if r["is_ref"] else fmt_pct(r["d_p99_pct"])
            self.tree.insert(
                "",
                "end",
                values=(
                    r["profile_name"],
                    r["mode"],
                    r["hz_str"],
                    f"{r['cpu_pct']:.2f}%",
                    f"{r['int_s']:.0f}",
                    f"{r['dpc_pct']:.2f}%",
                    f"{r['ticks_s']:.1f}",
                    dt_s,
                    f"{r['p99_ms']:.2f}",
                    dp_s,
                ),
                tags=(r["tag"],),
            )

        report = build_text_report(self.results, ref_key, self.sys_info, lang=self.lang)
        self.txt_report.config(state="normal")
        self.txt_report.delete("1.0", "end")
        self.txt_report.insert("1.0", report)
        self.txt_report.config(state="disabled")

    def _flash_footer(self, message: str, color: str | None = None) -> None:
        self.lbl_foot.config(text=message, fg=color or self.GREEN)
        self.root.after(
            3000,
            lambda: self.lbl_foot.config(text=self._t("foot_saved", name=RESULTS_PATH.name), fg=self.MUTED),
        )

    def _copy_pix_key(self) -> None:
        self.root.clipboard_clear()
        self.root.clipboard_append(PIX_KEY)
        self._flash_footer(self._t("copied_pix", key=PIX_KEY))

    def _copy_pix_brcode(self) -> None:
        self.root.clipboard_clear()
        self.root.clipboard_append(PIX_BRCODE)
        self._flash_footer(self._t("copied_brcode"))

    def _open_pix_modal(self) -> None:
        tk = self.tk
        win = tk.Toplevel(self.root)
        win.title(self._t("modal_title"))
        win.configure(bg=self.CARD)
        win.resizable(False, False)
        win.transient(self.root)
        win.grab_set()

        tk.Label(win, text=self._t("modal_head"), font=("Segoe UI", 13, "bold"), bg=self.CARD, fg="#fbbf24").pack(
            padx=24, pady=(16, 4)
        )
        tk.Label(win, text=self._t("modal_sub"), font=("Segoe UI", 9), bg=self.CARD, fg=self.MUTED).pack(
            padx=24, pady=(0, 10)
        )

        win._pix_qr_large_img = tk.PhotoImage(data=PIX_QR_LARGE_B64)
        tk.Label(win, image=win._pix_qr_large_img, bg="#ffffff", bd=6, relief="flat").pack(padx=24, pady=(0, 10))

        key_box = tk.Frame(win, bg="#111318", highlightbackground=self.BORDER, highlightthickness=1, padx=10, pady=6)
        key_box.pack(fill="x", padx=24, pady=(0, 10))
        tk.Label(key_box, text=self._t("modal_key_label"), font=("Segoe UI", 8), bg="#111318", fg=self.MUTED).pack()
        tk.Label(key_box, text=PIX_KEY, font=("Consolas", 9, "bold"), bg="#111318", fg="#fde68a").pack()

        btn_row = tk.Frame(win, bg=self.CARD)
        btn_row.pack(fill="x", padx=24, pady=(0, 16))
        tk.Button(
            btn_row,
            text=self._t("modal_copy_key"),
            font=("Segoe UI", 9, "bold"),
            bg="#b45309",
            fg="#ffffff",
            activebackground="#d97706",
            activeforeground="#ffffff",
            relief="flat",
            padx=10,
            pady=6,
            cursor="hand2",
            command=self._copy_pix_key,
        ).pack(side="left", expand=True, fill="x", padx=(0, 4))
        tk.Button(
            btn_row,
            text=self._t("modal_copy_brcode"),
            font=("Segoe UI", 9, "bold"),
            bg="#2b3342",
            fg=self.FG,
            activebackground="#3b465b",
            activeforeground=self.FG,
            relief="flat",
            padx=10,
            pady=6,
            cursor="hand2",
            command=self._copy_pix_brcode,
        ).pack(side="left", expand=True, fill="x", padx=(4, 0))

    def _copy_report(self) -> None:
        report = build_text_report(self.results, self._choose_ref_key(), self.sys_info, lang=self.lang)
        self.root.clipboard_clear()
        self.root.clipboard_append(report)
        self._flash_footer(self._t("copied_report"))

    def _poll_live_and_ui(self) -> None:
        m_hz, k_hz = self.hook.read_live_rates()
        self.lbl_mouse_hz.config(text=f"{m_hz:.0f} Hz")
        self.lbl_kbd_hz.config(text=f"{k_hz:.0f} ev/s")

        self._pulse_toggle = not self._pulse_toggle
        if self._hero_mode in ("idle_cd", "idle_run", "active_cd", "active_run"):
            bc = self._hero_border_a if self._pulse_toggle else self._hero_border_b
            self.hero_frame.config(highlightbackground=bc)

        if self._hero_mode == "idle_run":
            if m_hz > 15.0 or k_hz > 0.0:
                self.lbl_hero_sub.config(text=self._t("run_idle_alert"), fg="#fef08a")
            else:
                self.lbl_hero_sub.config(text=self._hero_base_sub, fg="#f1f5f9")
        elif self._hero_mode == "active_run":
            if m_hz < 250.0:
                self.lbl_hero_sub.config(text=self._t("run_active_alert"), fg="#fef08a")
            else:
                self.lbl_hero_sub.config(text=self._hero_base_sub, fg="#dcfce7")

        while True:
            try:
                ev = self.ui_queue.get_nowait()
            except queue.Empty:
                break
            kind = ev[0]
            if kind == "hero":
                _, mode, bg, ba, bb, title, sub, timer_txt, sub_fg, pct, prog_label = ev
                self._set_hero(mode, bg, ba, bb, title, sub, timer_txt, sub_fg)
                self.progress["value"] = pct
                self.lbl_prog_text.config(text=prog_label, fg=self.MUTED)
            elif kind == "profile_done":
                _, key = ev
                self._last_done_key = key
                nice = profile_label(self.lang, key)[0]
                self.running = False
                self._set_buttons_state(False)
                self.progress["value"] = 100
                self._set_hero(
                    "done", "#14532d", "#22c55e", "#22c55e",
                    self._t("done_title", nice=nice),
                    self._t("done_sub"),
                    "OK",
                    "#dcfce7",
                )
                self.lbl_prog_text.config(text=self._t("done_prog", nice=nice, name=RESULTS_PATH.name), fg=self.GREEN)
                self._refresh_views()
            elif kind == "cancelled":
                _, key = ev
                nice = profile_label(self.lang, key)[0]
                self.running = False
                self._set_buttons_state(False)
                self.progress["value"] = 0
                self._set_hero(
                    "ready", "#1e2430", self.BORDER, self.BORDER,
                    self._t("cancel_title", nice=nice),
                    self._t("cancel_sub"),
                    "--",
                    "#cbd5e1",
                )
                self.lbl_prog_text.config(text=self._t("ready_prog"), fg=self.MUTED)
            elif kind == "error":
                _, err_text = ev
                self.running = False
                self._set_buttons_state(False)
                self._set_hero("error", "#7f1d1d", "#ef4444", "#ef4444", self._t("err_run_title"), err_text, "!")
                self.lbl_prog_text.config(text=err_text, fg=self.RED)

        self.root.after(180, self._poll_live_and_ui)

    def _finish_and_exit(self) -> None:
        save_results(self.results, self.sys_info, lang=self.lang)
        self.stop_event.set()
        self.hook.uninstall()
        if sys.stdout is not None:
            print("BENCHMARK_FINISHED")
            print(RESULTS_PATH.read_text(encoding="utf-8"))
        self.root.destroy()

    def _on_close(self) -> None:
        save_results(self.results, self.sys_info, lang=self.lang)
        self.stop_event.set()
        self.hook.uninstall()
        self.root.destroy()


def main() -> int:
    if "--selftest" in sys.argv:
        out_path = None
        if "--selftest-out" in sys.argv:
            idx = sys.argv.index("--selftest-out")
            if idx + 1 < len(sys.argv):
                out_path = sys.argv[idx + 1]
        return run_selftest(out_path=out_path)

    import tkinter as tk

    root = tk.Tk()
    PollingBenchApp(root)
    root.mainloop()
    return 0


if __name__ == "__main__":
    multiprocessing.freeze_support()
    sys.exit(main())
