"""VoZii Download-Manager — Resume, SHA256-Verifikation, Disk-Space-Preflight.

Sicherheit: Modelle und Binary-Zips werden gegen gepinnte SHA256-Hashes
geprueft (Schutz vor manipulierten Downloads), ZIP-Extraktion ist gegen
Path-Traversal abgesichert.
"""

import hashlib
import json
import logging
import os
import shutil
import time
import urllib.error
import urllib.request
import zipfile

from src import __version__
from src.hardware import (
    BACKEND_DLLS,
    BACKEND_VERSION,
    get_binary_sha256,
    get_binary_url,
)
from src.i18n import t
from src.paths import BASE_DIR

log = logging.getLogger(__name__)

WHISPER_DIR = os.path.join(BASE_DIR, "whisper-cpp")
MODELS_DIR = os.path.join(WHISPER_DIR, "models")

# Whisper-Modelle. large-v3-turbo = modernes Diktat-Modell (8x schneller als
# large-v3, ~gleiche Qualitaet, multilingual inkl. Deutsch). tiny/small/medium
# bleiben als Keys fuer Bestandsnutzer; der Picker zeigt nur die 3 aktuellen Stufen.
# Fester Revision-Commit statt /main: aendert Upstream eine Datei, braechen sonst
# alle Downloads dauerhaft am SHA-Mismatch (LFS-Hashes am 2026-08-26 verifiziert).
_HF = ("https://huggingface.co/ggerganov/whisper.cpp/resolve/"
       "5359861c739e955e79d9a303bcbc70fb988958b1")

MODEL_URLS = {
    "tiny": f"{_HF}/ggml-tiny.bin",
    "small": f"{_HF}/ggml-small.bin",
    "medium": f"{_HF}/ggml-medium.bin",
    "large-v3-turbo-q5_0": f"{_HF}/ggml-large-v3-turbo-q5_0.bin",
    "large-v3-turbo": f"{_HF}/ggml-large-v3-turbo.bin",
}

MODEL_FILES = {
    "tiny": "ggml-tiny.bin",
    "small": "ggml-small.bin",
    "medium": "ggml-medium.bin",
    "large-v3-turbo-q5_0": "ggml-large-v3-turbo-q5_0.bin",
    "large-v3-turbo": "ggml-large-v3-turbo.bin",
}

MODEL_MIN_SIZES = {
    "tiny": 70_000_000,
    "small": 450_000_000,
    "medium": 1_400_000_000,
    "large-v3-turbo-q5_0": 520_000_000,
    "large-v3-turbo": 1_500_000_000,
}

# LFS-Hashes von huggingface.co/ggerganov/whisper.cpp (Stand 2026-06-15)
MODEL_SHA256 = {
    "tiny": "be07e048e1e599ad46341c8d2a135645097a538221678b7acdd1b1919c6e1b21",
    "small": "1be3a9b2063867b937e64e2ec7483364a79917e157fa98c5d94b5c1fffea987b",
    "medium": "6c14d5adee5f86394037b4e4e8b59f1673b6cee10e3cf0b11bbdbee79c156208",
    "large-v3-turbo-q5_0": "394221709cd5ad1f40c46e6031ca61bce88931e6e088c188294c6d5a55ffa7e2",
    "large-v3-turbo": "1fc70f774d38eb169993ac391eea357ef47c88757ef72ee5943879b7e8e2bc69",
}

# Parakeet TDT 0.6B v3 (NVIDIA, ONNX-Export von istupakov, int8): schnelle
# CPU-Engine fuer 25 EU-Sprachen, laeuft in-process ueber onnx-asr. Mehrere
# Dateien statt einer .bin — liegt deshalb in einem eigenen Unterordner.
PARAKEET_MODEL = "parakeet-v3-int8"
PARAKEET_DIR = os.path.join(MODELS_DIR, PARAKEET_MODEL)
_HF_PARAKEET = ("https://huggingface.co/istupakov/parakeet-tdt-0.6b-v3-onnx/resolve/"
                "14bad591109f9512ad41f964d38c55b3c5d4a67e")
# Dateiname -> (SHA256, exakte Groesse); Stand 2026-12-23 (LFS-Hashes bzw.
# fuer config.json/vocab.txt selbst gehasht)
PARAKEET_FILES = {
    "encoder-model.int8.onnx": (
        "9aae7296cc0207f48dab8f983a8a359ec21cf7bdc224d0e70af1a817681cc441", 636_386_400),
    "decoder_joint-model.int8.onnx": (
        "4a4a463225c6fb65618ce2d26b4a38e825a372a170b7dcbc1cd23a3e6d6dc5b0", 23_543_873),
    "vocab.txt": (
        "d58544679ea4bc6ac563d1f545eb7d474bd6cfa467f0a6e2c1dc1c7d37e3c35d", 93_939),
    "config.json": (
        "eaab520009b972fb278a2ecdadb80661031aac7d14cda8b23b6a89eefe1ddd1c", 221),
}


def is_parakeet(model_size: str) -> bool:
    return model_size == PARAKEET_MODEL


# 500 MB Puffer, damit Windows/andere Apps nicht auf 0 laufen
_DISK_SPACE_BUFFER = 500 * 1024 * 1024

# Socket-Timeout fuer Verbindungsaufbau und jeden Chunk-Read
_NET_TIMEOUT_S = 30

# CLI-Namen je nach whisper.cpp-Version (aeltere Releases: main.exe)
_CLI_NAMES = ("whisper-cli.exe", "main.exe", "whisper.exe")


def _sha256_of(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def _ensure_disk_space(dest_dir: str, required_bytes: int):
    """Raised RuntimeError wenn nicht genug Platz fuer Download + Puffer da ist."""
    try:
        free = shutil.disk_usage(dest_dir or ".").free
    except OSError:
        return  # Pruefung scheitert -> Download trotzdem versuchen
    if free < required_bytes + _DISK_SPACE_BUFFER:
        need_mb = (required_bytes + _DISK_SPACE_BUFFER) // 1048576
        free_mb = free // 1048576
        raise RuntimeError(t("err.disk_space", need_mb=need_mb, free_mb=free_mb))


def download_file(url, dest, progress_callback=None, expected_sha256=None):
    """Download mit Resume-Support (.part Datei). Raised RuntimeError bei Fehler.

    progress_callback(downloaded, total, speed_bps)
    expected_sha256: wenn gesetzt, wird die fertige Datei verifiziert und
    bei Mismatch geloescht.
    """
    part_path = dest + ".part"
    existing = os.path.getsize(part_path) if os.path.exists(part_path) else 0

    def _open(offset: int):
        req = urllib.request.Request(url, headers={"User-Agent": f"VoZii/{__version__}"})
        if offset > 0:
            req.add_header("Range", f"bytes={offset}-")
        return urllib.request.urlopen(req, timeout=_NET_TIMEOUT_S)

    try:
        # Timeout pro Socket-Operation: ohne ihn haengt ein eingeschlafener
        # Download endlos — und der Abbrechen-Button greift nie, weil der
        # Progress-Callback nur zwischen zwei Chunks laeuft
        resp = _open(existing)
    except urllib.error.HTTPError as e:
        if e.code == 416 and existing > 0:
            # .part ist bereits vollstaendig oder groesser als die Quelle —
            # verwerfen und sauber neu laden, sonst klemmt jeder Versuch an 416.
            log.warning("HTTP 416 bei Resume (%s) — verwerfe .part und lade neu", url)
            try:
                os.remove(part_path)
            except OSError:
                pass
            existing = 0
            try:
                resp = _open(0)
            except Exception as e2:
                raise RuntimeError(t("err.connection", error=e2)) from e2
        else:
            raise RuntimeError(t("err.connection", error=e)) from e
    except Exception as e:
        raise RuntimeError(t("err.connection", error=e)) from e

    try:
        # Resume nur wenn der Server den Range-Request akzeptiert (206 Partial
        # Content). Bei 200 liefert er die ganze Datei -> .part verwerfen,
        # sonst entsteht eine korrupte Doppel-Datei.
        status = getattr(resp, "status", 200)
        if existing > 0 and status != 206:
            log.warning("Server ignoriert Range-Request (HTTP %s) — Download startet neu", status)
            existing = 0

        total = int(resp.headers.get("Content-Length", 0) or 0) + existing
        if total > existing:
            _ensure_disk_space(os.path.dirname(dest), total - existing)

        mode = "ab" if existing > 0 else "wb"
        downloaded = existing
        last_update = time.monotonic()
        last_bytes = downloaded
        # Bei frischem Download direkt im Stream hashen: spart bei 1,5-GB-
        # Modellen das komplette zweite Einlesen von Platte bei 100 %.
        stream_hash = hashlib.sha256() if (expected_sha256 and existing == 0) else None

        try:
            with open(part_path, mode) as f:
                while True:
                    chunk = resp.read(65536)
                    if not chunk:
                        break
                    f.write(chunk)
                    if stream_hash is not None:
                        stream_hash.update(chunk)
                    downloaded += len(chunk)
                    now = time.monotonic()
                    if progress_callback and total > 0 and now - last_update >= 0.2:
                        speed = (downloaded - last_bytes) / (now - last_update)
                        progress_callback(downloaded, total, speed)
                        last_update = now
                        last_bytes = downloaded
        except InterruptedError:
            # Abbruch durch den Nutzer (Progress-Callback wirft). Muss VOR OSError
            # stehen: InterruptedError ist eine OSError-Unterklasse und wuerde
            # sonst als "Schreiben fehlgeschlagen (Festplatte voll)" gemeldet.
            raise
        except OSError as e:
            # Disk voll, Permission-Fehler etc.
            raise RuntimeError(t("err.write_failed", error=e)) from e
    finally:
        close = getattr(resp, "close", None)
        if close:
            try:
                close()
            except Exception:
                pass

    if progress_callback and total > 0:
        progress_callback(downloaded, total, 0)

    # Erst pruefen, dann umbenennen: unter dem Zielnamen darf nie eine
    # ungepruefte Datei liegen. Spaetere Aufrufe (is_model_installed) schauen
    # nur noch auf die Groesse — stuerbe der Prozess zwischen Umbenennen und
    # Pruefung, gaelte sie sonst dauerhaft als installiert.
    if expected_sha256:
        actual = stream_hash.hexdigest() if stream_hash is not None else _sha256_of(part_path)
        if actual.lower() != expected_sha256.lower():
            os.remove(part_path)
            log.error("SHA256-Mismatch fuer %s: erwartet %s, erhalten %s",
                      url, expected_sha256, actual)
            raise RuntimeError(t("err.checksum"))

    os.replace(part_path, dest)

    return True


def _safe_extract(zf: zipfile.ZipFile, extract_dir: str):
    """extractall mit Path-Traversal-Schutz (../evil.exe im Zip)."""
    base = os.path.realpath(extract_dir)
    for member in zf.namelist():
        target = os.path.realpath(os.path.join(extract_dir, member))
        if target != base and not target.startswith(base + os.sep):
            raise RuntimeError(f"Unsicherer Pfad im Zip-Archiv: {member}")
    zf.extractall(extract_dir)


def _extract_binaries(zip_path: str, want_cli: bool, want_server: bool, with_dlls: bool,
                      clean_first: bool = False):
    """Entpackt whitelisted Exe-Dateien (+ optional DLLs) aus dem Zip nach WHISPER_DIR.

    clean_first entfernt vorhandene exe/dll — erst NACH erfolgreichem Unzip,
    damit ein korruptes Zip den Nutzer nicht ohne Binaries zuruecklaesst."""
    extract_dir = os.path.join(WHISPER_DIR, "_extract")
    shutil.rmtree(extract_dir, ignore_errors=True)
    try:
        try:
            with zipfile.ZipFile(zip_path, "r") as zf:
                _safe_extract(zf, extract_dir)
        except (zipfile.BadZipFile, OSError) as e:
            log.error("ZIP extract fehlgeschlagen: %s", e)
            if os.path.exists(zip_path):
                os.remove(zip_path)
            raise RuntimeError(t("err.zip_corrupt", error=e)) from e

        if clean_first:
            _remove_old_binaries()

        for root, _, files in os.walk(extract_dir):
            for f in files:
                src = os.path.join(root, f)
                lower = f.lower()
                if want_cli and lower in _CLI_NAMES:
                    shutil.copy2(src, os.path.join(WHISPER_DIR, "whisper-cli.exe"))
                elif want_server and lower == "whisper-server.exe":
                    shutil.copy2(src, os.path.join(WHISPER_DIR, "whisper-server.exe"))
                elif with_dlls and lower.endswith(".dll"):
                    shutil.copy2(src, os.path.join(WHISPER_DIR, f))
    finally:
        shutil.rmtree(extract_dir, ignore_errors=True)
        if os.path.exists(zip_path):
            try:
                os.remove(zip_path)
            except OSError:
                pass


# Marker neben den Binaries: welches Backend in welcher Version installiert ist.
# Ohne ihn (Bestandsinstallationen) wird das Backend per DLL-Sniff erkannt.
_BACKEND_MARKER = "backend.json"


def read_backend_marker() -> dict | None:
    try:
        with open(os.path.join(WHISPER_DIR, _BACKEND_MARKER), encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, dict) else None
    except (OSError, ValueError):
        return None


def _write_backend_marker(gpu_type: str):
    try:
        with open(os.path.join(WHISPER_DIR, _BACKEND_MARKER), "w", encoding="utf-8") as f:
            json.dump({"gpu_type": gpu_type, "version": BACKEND_VERSION,
                       "installed_at": time.strftime("%Y-%m-%d")}, f)
    except OSError:
        log.warning("Backend-Marker nicht schreibbar", exc_info=True)


def installed_backend_type() -> str | None:
    """Installiertes Backend: Marker lesen, sonst DLL-Sniff (Bestandsnutzer).

    None = kein Binary installiert; "unknown" = installiert, aber nicht
    zuordenbar (wird wie veraltet behandelt)."""
    if not is_binary_installed():
        return None
    marker = read_backend_marker()
    if marker and marker.get("gpu_type") in BACKEND_DLLS:
        return marker["gpu_type"]
    try:
        files = [f.lower() for f in os.listdir(WHISPER_DIR)]
    except OSError:
        return "unknown"
    for gpu_type, patterns in BACKEND_DLLS.items():
        if any(p in f for p in patterns for f in files):
            return gpu_type
    return "unknown"


def is_backend_current(gpu_type: str) -> bool:
    """Passt das installierte Binary-Set zu gpu_type UND zur gepinnten Version?

    Bestandsinstallationen ohne Marker gelten bewusst als veraltet — sie
    stammen aus einer aelteren whisper.cpp-Version."""
    marker = read_backend_marker()
    return bool(
        is_binary_installed()
        and marker
        and marker.get("gpu_type") == gpu_type
        and marker.get("version") == BACKEND_VERSION
    )


def _remove_old_binaries():
    """Alte exe/dll vor dem Neu-Entpacken entfernen — sonst mischen sich
    CUDA-, Vulkan- und BLAS-DLLs verschiedener Versionen."""
    try:
        names = os.listdir(WHISPER_DIR)
    except OSError:
        return
    for f in names:
        if f.lower().endswith((".exe", ".dll")):
            try:
                os.remove(os.path.join(WHISPER_DIR, f))
            except OSError:
                log.warning("Konnte %s nicht entfernen", f)


def download_and_extract_binary(gpu_type, progress_callback=None):
    """Laedt das whisper.cpp-Zip und installiert CLI + Server + DLLs.

    Laedt auch bei vorhandenem Binary neu, wenn Backend-Typ oder gepinnte
    Version nicht mehr passen (frueher: Early-Return bei irgendeinem
    whisper-cli.exe — ein Backend-Wechsel installierte nie neue Binaries)."""
    os.makedirs(WHISPER_DIR, exist_ok=True)
    cli_path = os.path.join(WHISPER_DIR, "whisper-cli.exe")
    if os.path.isfile(cli_path) and is_backend_current(gpu_type):
        return True

    url = get_binary_url(gpu_type)
    zip_path = os.path.join(WHISPER_DIR, "whisper-cpp.zip")
    download_file(url, zip_path, progress_callback,
                  expected_sha256=get_binary_sha256(gpu_type))
    _extract_binaries(zip_path, want_cli=True, want_server=True, with_dlls=True,
                      clean_first=True)
    if not os.path.isfile(cli_path):
        return False
    _write_backend_marker(gpu_type)
    return True


def ensure_server_binary(gpu_type, progress_callback=None) -> bool:
    """Bestandsnutzer: CLI ist da, whisper-server.exe fehlt -> Binary-Set nachladen.

    Extrahiert CLI + Server + DLLs gemeinsam, damit alle aus derselben
    whisper.cpp-Version stammen (kein Server gegen alte DLLs).
    Best-effort — bei Fehlern bleibt der CLI-Modus voll funktionsfaehig.
    """
    if is_server_available():
        return True
    if not is_binary_installed():
        return False
    try:
        url = get_binary_url(gpu_type)
        zip_path = os.path.join(WHISPER_DIR, "whisper-cpp.zip")
        download_file(url, zip_path, progress_callback,
                      expected_sha256=get_binary_sha256(gpu_type))
        _extract_binaries(zip_path, want_cli=True, want_server=True, with_dlls=True,
                          clean_first=True)
    except InterruptedError:
        raise  # Abbruch durch den Nutzer durchreichen
    except Exception as e:
        log.warning("whisper-server.exe nachladen fehlgeschlagen (CLI-Modus bleibt): %s", e)
        return False
    if is_server_available():
        _write_backend_marker(gpu_type)
        return True
    return False


def _download_parakeet(progress_callback=None) -> bool:
    """Laedt die Parakeet-Dateien einzeln (Resume + SHA256 je Datei).

    Der Fortschritt wird ueber alle Dateien summiert, damit der Balken nicht
    pro Datei wieder bei 0 anfaengt."""
    os.makedirs(PARAKEET_DIR, exist_ok=True)
    total = sum(size for _, size in PARAKEET_FILES.values())
    missing = [name for name in PARAKEET_FILES if not _parakeet_file_ok(name)]
    _ensure_disk_space(PARAKEET_DIR, sum(PARAKEET_FILES[n][1] for n in missing))
    done = total - sum(PARAKEET_FILES[n][1] for n in missing)
    for name in missing:
        sha, size = PARAKEET_FILES[name]

        def _cb(downloaded, _file_total, speed, _base=done):
            if progress_callback:
                progress_callback(_base + downloaded, total, speed)

        download_file(f"{_HF_PARAKEET}/{name}", os.path.join(PARAKEET_DIR, name),
                      _cb, expected_sha256=sha)
        done += size
    return is_model_installed(PARAKEET_MODEL)


def _parakeet_file_ok(name: str) -> bool:
    path = os.path.join(PARAKEET_DIR, name)
    return os.path.isfile(path) and os.path.getsize(path) == PARAKEET_FILES[name][1]


def download_model(model_size, progress_callback=None):
    if is_parakeet(model_size):
        return _download_parakeet(progress_callback)
    os.makedirs(MODELS_DIR, exist_ok=True)
    filename = MODEL_FILES.get(model_size)
    if not filename:
        return False

    model_path = os.path.join(MODELS_DIR, filename)
    if is_model_installed(model_size):
        return True

    # Unvollstaendige Datei? → .part erstellen fuer Resume
    if os.path.exists(model_path):
        min_size = MODEL_MIN_SIZES.get(model_size, 0)
        if os.path.getsize(model_path) < min_size:
            # Liegt schon eine .part daneben, die laengere als Resume-Basis
            # behalten — os.rename wirft auf Windows FileExistsError
            part = model_path + ".part"
            if os.path.exists(part) and os.path.getsize(part) >= os.path.getsize(model_path):
                os.remove(model_path)
            else:
                os.replace(model_path, part)

    download_file(MODEL_URLS[model_size], model_path, progress_callback,
                  expected_sha256=MODEL_SHA256.get(model_size))
    return os.path.isfile(model_path)


def is_binary_installed():
    return os.path.isfile(os.path.join(WHISPER_DIR, "whisper-cli.exe"))


def is_server_available():
    return os.path.isfile(os.path.join(WHISPER_DIR, "whisper-server.exe"))


def is_model_installed(model_size):
    if is_parakeet(model_size):
        return all(_parakeet_file_ok(name) for name in PARAKEET_FILES)
    filename = MODEL_FILES.get(model_size, "")
    path = os.path.join(MODELS_DIR, filename)
    if not os.path.isfile(path):
        return False
    min_size = MODEL_MIN_SIZES.get(model_size, 0)
    return os.path.getsize(path) >= min_size
