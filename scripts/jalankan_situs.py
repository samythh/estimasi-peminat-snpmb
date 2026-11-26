"""
Menyalakan situs Atlas Peminat PTN dalam satu perintah (untuk demo dan produksi lokal).

    .venv/Scripts/python scripts/jalankan_situs.py            # bangun tampilan bila perlu, lalu buka peramban
    .venv/Scripts/python scripts/jalankan_situs.py --port 8001 --tanpa-buka

Langkah:
  1. Membangun tampilan React (web/dist) bila belum ada atau lebih tua dari web/src.
     Membutuhkan Node.js; `npm ci` dijalankan otomatis bila web/node_modules belum ada.
  2. Menjalankan API FastAPI yang sekaligus menyajikan web/dist di satu alamat.
     Model final dimuat dari api/.cache; bila cache belum ada, dilatih sekali (beberapa menit).
"""
import argparse
import shutil
import subprocess
import sys
import threading
import webbrowser
from pathlib import Path

AKAR = Path(__file__).resolve().parents[1]
WEB = AKAR / "web"
DIST = WEB / "dist" / "index.html"


def perlu_bangun() -> bool:
    if not DIST.exists():
        return True
    terbaru = max(f.stat().st_mtime for f in [*(WEB / "src").rglob("*"), WEB / "index.html"] if f.is_file())
    return terbaru > DIST.stat().st_mtime


def bangun() -> None:
    npm = shutil.which("npm") or shutil.which("npm.cmd")
    if npm is None:
        sys.exit("Node.js/npm tidak ditemukan. Pasang Node.js, atau jalankan dengan --tanpa-bangun bila web/dist sudah ada.")
    if not (WEB / "node_modules").exists():
        print("Memasang dependensi tampilan (npm ci)...", flush=True)
        subprocess.run([npm, "ci"], cwd=WEB, check=True)
    print("Membangun tampilan (npm run build)...", flush=True)
    subprocess.run([npm, "run", "build"], cwd=WEB, check=True)


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--port", type=int, default=8000)
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--tanpa-bangun", action="store_true", help="lewati pembangunan tampilan")
    ap.add_argument("--tanpa-buka", action="store_true", help="jangan membuka peramban")
    arg = ap.parse_args()

    if not arg.tanpa_bangun and perlu_bangun():
        bangun()
    if not DIST.exists():
        sys.exit("web/dist belum ada. Jalankan tanpa --tanpa-bangun.")

    alamat = f"http://{arg.host}:{arg.port}"
    print(f"Menyiapkan model dan data, lalu situs terbuka di {alamat} (Ctrl+C untuk berhenti)", flush=True)
    if not arg.tanpa_buka:
        threading.Timer(8, webbrowser.open, args=[alamat]).start()

    import uvicorn
    sys.path.insert(0, str(AKAR))
    uvicorn.run("api.main:app", host=arg.host, port=arg.port, log_level="warning")


if __name__ == "__main__":
    main()
