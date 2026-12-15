"""Count the spoken words of each speaker note of the main thread and the time they take.

Usage, from the project root:  .venv/bin/python presentacion/contar_notas.py
Reads Grupo1_CasoD_presentacion.html in Chromium (values filled in), prints one line per slide and the total, and fails if the
main thread passes the time limit or a note runs longer than the time written at its start.
"""
import re
import sys
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
PRESENTACION = "Grupo1_CasoD_presentacion.html"
WORDS_PER_MINUTE = 130  # scenario parameter of the brief (planes/presentacion.md)
LIMIT_S = 600  # 10 minutes for the whole talk (planes/presentacion.md)
SLACK_S = 5
S_PER_MIN = 60
SAMPLE = "1:00 · Hola, 4,5 kW y UAN-32."
SAMPLE_WORDS = 5
LABEL = re.compile(r"^\s*(\d+):(\d{2})\s*·\s*")
WORD = re.compile(r"[\wÁÉÍÓÚÜÑáéíóúüñ]+(?:[,.'-][\wÁÉÍÓÚÜÑáéíóúüñ]+)*")
NOTES_JS = """() => [...document.querySelectorAll('#deck .slide')].filter(s => !s.dataset.anexo)
  .map(s => [s.dataset.corto, (s.querySelector('.notas') || {}).textContent || ''])"""


def log(point, **kv):
    pairs = " ".join(f"{k}={v}" for k, v in kv.items())
    print(f"{time.strftime('%H:%M:%S')} [devlog] contar_notas.{point} {pairs}", file=sys.stderr)


def read_notes():
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.goto((HERE / PRESENTACION).as_uri() + "?captura")
        notes = page.evaluate(NOTES_JS)
        browser.close()
    log("read_notes", n=len(notes))
    return notes


def measure(text):
    """Seconds written at the start of the note, number of spoken words and the seconds they take."""
    match = LABEL.match(text)
    label_s = int(match.group(1)) * S_PER_MIN + int(match.group(2)) if match else None
    words = len(WORD.findall(LABEL.sub("", text, count=1)))
    return label_s, words, words * S_PER_MIN / WORDS_PER_MINUTE


def mmss(seconds):
    whole = round(seconds)
    return f"{whole // S_PER_MIN}:{whole % S_PER_MIN:02d}"


def main():
    total_words = total_label = total_spoken = 0
    problems = []
    for n, (name, text) in enumerate(read_notes(), start=1):
        label_s, words, spoken = measure(text)
        if label_s is None:
            log("main.no_label", slide=n)
            problems.append(f"{n:02d} sin tiempo al principio de la nota")
            label_s = 0
        elif spoken > label_s + SLACK_S:
            log("main.too_long", slide=n, spoken=round(spoken), label=label_s)
            problems.append(f"{n:02d} se lee en {mmss(spoken)} y la nota dice {mmss(label_s)}")
        total_words, total_label, total_spoken = total_words + words, total_label + label_s, total_spoken + spoken
        print(f"{n:02d}  {name:<28} {words:4d} palabras  {mmss(spoken):>5} leídas  {mmss(label_s):>5} en la nota")
    print(f"Total: {total_words} palabras, {mmss(total_spoken)} a {WORDS_PER_MINUTE} palabras/min; "
          f"suma de los tiempos de las notas {mmss(total_label)} (límite {mmss(LIMIT_S)})")
    if total_label > LIMIT_S or total_spoken > LIMIT_S:
        log("main.over_limit", label=total_label, spoken=round(total_spoken))
        problems.append("el hilo principal pasa de 10:00")
    for problem in problems:
        print("PROBLEMA:", problem)
    sys.exit(1 if problems else 0)


def check():
    assert measure(SAMPLE)[:2] == (S_PER_MIN, SAMPLE_WORDS)
    assert mmss(S_PER_MIN + SLACK_S) == "1:05"


if __name__ == "__main__":
    check()
    main()
