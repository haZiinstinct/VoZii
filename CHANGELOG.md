# Changelog

Alle relevanten Änderungen an VoZii werden hier dokumentiert.

Format: [Keep a Changelog](https://keepachangelog.com/de/1.1.0/)
Versionierung: [Semantic Versioning](https://semver.org/lang/de/)

---

## [Unreleased]

---

## [1.15.0] — 2026-12-26

### Behoben
- **Parakeet startete in 1.14.0 und 1.14.1 nicht:** Beim Verkleinern der `.exe`
  waren Dateien weggefallen, die `onnx-asr` beim Laden braucht.
- **Parakeet ließ sich nicht mehr herunterladen (HTTP 404):** Die fest
  hinterlegte Modell-Revision wurde auf Hugging Face entfernt.
- **Die Korrektur beantwortete Diktate, statt sie zu korrigieren:** Aus „Ja, genau
  so.“ wurde „Das ist großartig! Ich bin froh, dass ich helfen konnte …“. Neues
  Modell, neuer Prompt, und weicht das Ergebnis zu stark vom Diktat ab, fügt
  VoZii den Rohtext ein.
- `SHA256SUMS.txt` lässt sich jetzt auch unter Linux und Git Bash mit
  `sha256sum -c` prüfen.

### Geändert
- **Parakeet erkennt genauer und schneller:** neuer ONNX-Export von Parakeet v3.
  Auf 347 deutschen Testaufnahmen (FLEURS) sinkt die Wortfehlerrate von 7,6 %
  auf 5,6 %. Wer Parakeet schon nutzt, lädt das Modell nach dem Update einmalig
  neu (~660 MB).
- **Korrektur mit `gemma4:e2b` statt `llama3.2:1b`** (~4,6 GB). Wer die Korrektur
  schon nutzt, klickt nach dem Update in den Einstellungen einmal auf
  „Korrektur“, um das Modell zu laden. Der Kontext ist auf 8.192 Token begrenzt
  und spart so Grafikspeicher.
- `onnx-asr` 0.13.0 und ONNX Runtime 1.32.0.

---

## [1.14.1] — 2026-12-26

### Geändert
- VoZii verweist im Programm, in den Dateieigenschaften und im README auf die
  neue Adresse **hazii.de**.

---

## [1.14.0] — 2026-11-27

Großes Qualitäts-, Tempo- und Sparsamkeits-Update.

### Neu
- **Mikrofon im Leerlauf freigeben (Bluetooth-Modus)** unter Optionen: gibt
  den Audio-Stream nach 30 s ohne Diktat frei, sodass Bluetooth-Headsets im
  Stereo-Modus (A2DP) bleiben und das Windows-11-Mikrofonsymbol im Leerlauf
  verschwindet.
- **Status-Anzeige (Overlay) aufgewertet:** dezente 1-px-Kontur für dunkle
  Hintergründe, Live-Timer (`REC  0:04`) und 4-Balken-Pegelanzeige während der
  Aufnahme, dynamisch mitwachsende Live-Vorschau-Breite sowie Per-Monitor-DPI.
- **Tray-Verbesserungen:** 2× supersampled/antialiased Tray-Icon, Linksklick
  öffnet direkt die Einstellungen, Anzeige der aktiven Engine inkl.
  Lade-/Sparmodus-Status im Menü.

### Behoben
- **`Ctrl+<Buchstabe>`-Hotkeys unter Windows:** `Ctrl+R`, `Ctrl+K` usw.
  lieferten bisher Steuerzeichen (`\x12`), scheiterten beim Aufnehmen und
  lösten nicht aus. Jetzt sauber über den Virtual-Key-Code aufgelöst
  (inkl. `Shift+<Ziffer>`); `Escape` bricht die Hotkey-Aufnahme sauber ab.
- **Windows-11-Privatsphäre beim Einfügen:** temporäre Zwischenablage-Inhalte
  setzen jetzt `ExcludeClipboardContentFromMonitorProcessing`,
  `CanIncludeInClipboardHistory = 0` und `CanUploadToCloudClipboard = 0`,
  damit Offline-Diktate weder `Win+V` füllen noch in die Microsoft-Cloud
  synchronisiert werden. Restore nutzt `GetClipboardSequenceNumber()` und
  bewahrt bei schnellen Doppel-Diktaten den ursprünglichen Inhalt.
- **Arabische Wortreihenfolge (BiDi):** `Inter` hat keine arabischen Glyphen,
  wodurch Tk 8.6 an jedem Leerzeichen die Schrift wechselte und Wörter
  rückwärts darstellte. Im RTL-Modus nutzt VoZii jetzt `Segoe UI` für
  korrekte native Rechts-nach-Links-Darstellung.
- **Download-Resume & Proxy-Härtung:** HTTP 416 bei fertiger/veralteter
  `.part`-Datei startet sauber neu statt endlos zu scheitern; HTTP-Sockets
  werden garantiert geschlossen; lokale Anfragen an `whisper-server` und
  Ollama umgehen System-/VPN-Proxys (`ProxyHandler({})`).
- **Stabilität & Ressourcen:** Thread-Lock im `HotkeyManager` inkl.
  Toggle-Stuck-Recovery; sauberes Schließen des Windows-Job-Object-Handles
  beim Server-Stopp; `gc.collect()` bei `ParakeetBackend.shutdown()`;
  GUI-Schließen/Sprachwechsel bricht laufende Downloads und den 3-s-Mikrofontest
  sofort ab; Schutzgrenze gegen vergessene Endlos-Aufnahmen (10 min);
  AMD-Erkennung prüft `vulkan-1.dll`; sofortige Fehlermeldung schon beim ersten
  Transkriptionsfehler; `amara`-Filter trifft keine Namen wie „Tamara“/„Samara“
  mehr; Ollama-Installer nutzt ein eigenes Temp-Verzeichnis, dynamisches
  `num_predict` mit Kürzungs-Schutz sowie Umlaute im deutschen Korrektur-Prompt.

### Geändert & Optimiert
- **~2,1 s schnellerer Start des Einstellungsfensters:** Ollama-Statuscheck
  läuft asynchron über `127.0.0.1` statt synchron auf `localhost` zu blockieren.
- **~150–200 ms weniger Latenz pro Diktat:** sofortige Zwischenablage-Prüfung
  ohne pauschales 150-ms-Sleep sowie In-Memory-Audio-Pipeline ohne WAV-Umweg
  über die Festplatte (für `whisper-server` und Parakeet).
- **Sparsamer & schneller:** gecachtes `float32`-Polyphase-Resampling,
  allokationsfreie RMS-Berechnung, Lazy-Import von `customtkinter` beim
  `--autostart`, Streaming-SHA256 beim Modell-Download (kein zweites Einlesen
  bei 100 %), Tot-Stille-Abkürzung bei stummem Mikrofon, Whisper `-sns` und
  `--carry-initial-prompt`, adaptives Server-Health-Polling.
- **Aufgeräumtere Oberfläche:** leere Fortschrittsbalken unter Modell und
  Mikrofon erst bei Aktivität sichtbar, bündige volle Dropdown-Breiten,
  Auto-Stop-Zeile nur im Umschalt-Modus sichtbar.
- **Schlankere `.exe` (39,8 MB statt 50,1 MB, 338 statt 1.151 Dateien):**
  `pyperclip` entfernt, ungenutzte `PIL`-Codecs (`_avif`, `_webp`,
  `_imagingcms`), ungenutzte `onnx_asr`-Präprozessoren, 32-Bit-PortAudio und
  Tcl-Ballast ausgeschlossen — schnellerer Download und schnelleres Entpacken
  beim Kaltstart.

---

## [1.13.0] — 2026-11-24

Ergebnis des Audits vom 24.11.2026 (`docs/audit/2026-11-24/`).

### Neu
- Einstellungen komplett per Tastatur bedienbar (Tab, Leertaste, Enter,
  Escape), Fokus sichtbar, Tooltips auch bei Tastaturfokus.
- Arabische Oberfläche läuft von rechts nach links.
- `scripts/bench_live.py` misst die Dauer eines Vorschau-Durchlaufs.

### Behoben
- Status-Anzeige nahm beim Programmstart den Fokus; sie ist jetzt
  klick-durchlässig und aktiviert sich nie.
- Live-Vorschau: Thread endet mit dem Zyklus, rechnet in Sprechpausen nicht
  mehr, springt nicht mehr zwischen Monitoren.
- Aktives Segment und zwei Hover-Zustände waren kaum lesbar.
- Download: Hash wird vor dem Umbenennen geprüft.

### Geändert
- Deutsche Texte mit echten Umlauten und einheitlichen Begriffen;
  Fehlermeldungen nennen, was zu tun ist; Status-Anzeige mit verständlichen
  Texten statt Kürzeln (alle neun Sprachen).
- Fehler bleiben 8 s sichtbar und haben immer einen Ton.
- Sprachmenü ohne Emoji; das ausgegraute „Schnell/Genau“ erklärt bei
  Parakeet, warum es nicht einstellbar ist.

---

## [1.12.0] — 2026-11-21

### Neu
- **Live-Vorschau beim Diktieren** (Optionen, standardmäßig an): Während du
  sprichst, zeigt das Overlay den erkannten Text schon mit. Eingefügt wird
  wie bisher erst beim Loslassen. Funktioniert mit Parakeet und mit Whisper
  auf der Grafikkarte; Whisper auf der CPU bleibt außen vor, weil es zu
  langsam wäre. Kostet etwas Rechenzeit — auf schwachen Laptops einfach
  ausschalten, dann läuft nichts zusätzlich.

---

## [1.11.0] — 2026-11-15

Schlank-Release: weniger RAM, weniger Ballast.

### Neu
- **Speicher sparen** (Optionen, standardmäßig an): Das Sprachmodell lädt
  erst beim Hotkey-Druck, parallel zur Aufnahme, und wird nach 30 Minuten
  ohne Diktat wieder entladen (`idle_unload_min`, 0 = immer geladen). Gilt
  für Parakeet und den whisper-server. Gemessen mit Parakeet v3: Leerlauf
  **~85 MB statt ~770 MB** Arbeitsspeicher.

### Geändert
- **Beschleunigung „Vulkan (AMD / Intel)“:** Vulkan läuft auch auf Intel
  Iris Xe / Arc. Gemessen auf einem i5-1135G7: Whisper-Encoder ~6 s statt
  ~15 s auf der CPU. Die Option heißt jetzt so, damit Intel-Nutzer sie finden.
- **whisper.cpp erbt VoZiis OpenBLAS-Begrenzung nicht mehr:** Die
  1-Thread-Grenze gilt nur für numpy im VoZii-Prozess.
- **ONNX Runtime ohne Speicher-Arena:** Der Prozess behielt bisher den
  Spitzenbedarf des längsten Diktats dauerhaft (nach 45 s Audio
  ~1.120 MB statt ~750 MB). Jetzt bleibt er konstant, bei gleicher
  Geschwindigkeit.
- **OpenBLAS auf einen Thread begrenzt:** numpy reservierte beim Start
  ~225 MB Commit-Speicher für Rechen-Threads, die VoZii nie braucht.
- **Nachbearbeitung auf das Minimum reduziert:** nur noch *Korrektur*
  (Rechtschreibung, Grammatik, Füllwörter) mit einem Modell (`llama3.2:1b`).
  Smart-Formatierung, Voice-Commands, Prompt-Modus und die Modellwahl sind
  entfallen; alte Einstellungen werden automatisch auf *Korrektur* migriert.
- **Einrichtung per Klick auf „Korrektur“:** VoZii installiert Ollama bei
  Bedarf selbst (signaturgeprüft), startet es und lädt das Modell, ohne
  separate Buttons. Ist die Korrektur aktiv, startet VoZii ein beendetes
  Ollama beim Programmstart mit. Der Start/Stop-Button entfällt.

## [1.10.0] — 2026-10-24

### Neu
- **Parakeet-Engine für normale Laptops:** NVIDIA Parakeet TDT 0.6B v3 (int8,
  ~650 MB) läuft in-process über onnx-asr/onnxruntime auf der CPU, gemessen
  auf einem i7-10710U ohne GPU: 10 s Diktat in 0,5 s (RTF ≈ 0,05), 60 s in
  3,2 s. Whisper small auf derselben CPU: 5,5 s bzw. 10,9 s. Setzt Satzzeichen
  selbst, 25 europäische Sprachen.
- **Engine-Umschalter** in den Einstellungen (Whisper | Parakeet). Das zuletzt
  gewählte Whisper-Modell bleibt gemerkt (`whisper_model`), der Wechsel kostet
  keinen erneuten Download. Beim Erststart ohne GPU ist Parakeet vorausgewählt,
  CPU-Bestandsnutzer bekommen einen Hinweis.
- **Sprach-Routing:** Diktat-Sprachen außerhalb der 25 Parakeet-Sprachen
  (z. B. ja, zh, ar) laufen automatisch über Whisper, sofern installiert.
- **Echter GPU→CPU-Fallback:** Stürzt das CUDA/Vulkan-Backend ab, wechselt
  VoZii für den Rest der Sitzung auf die CPU (Parakeet, sonst whisper.cpp mit
  `--no-gpu`) und zeigt einmal `GPU-FEHLER → CPU`. Nicht bei Smart App
  Control / fehlender VC++-Runtime, die treffen die CPU genauso.
- `scripts/bench_stt.py`: Latenz/RTF-Vergleich Parakeet vs. whisper.cpp.

### Geändert
- Die Exe wächst durch onnxruntime von ~34 auf ~49 MB.
- Das Badge in den Einstellungen zeigt bei Parakeet `Parakeet · CPU` statt
  des Whisper-Backends; der Parakeet-Hinweis für CPU-Nutzer erscheint nach dem
  Speichern nicht erneut.
- Abhängigkeiten: Pillow 13.0.0, ruff 0.17.2, actions/setup-python v7.1.0.
- **whisper.cpp 1.9.4 → 1.9.5** (ggml 0.26.0, CUDA- und Vulkan-Fixes). Neues
  Mirror-Release `backend-v1.9.5`, upstream-Digests verifiziert, Vulkan-Build
  aus Commit d1be6fd. Bestandsnutzer bekommen in den Einstellungen das
  *Update* angeboten.

---

## [1.9.1] — 2026-10-13

Audit-Runde (Bericht: [docs/AUDIT-2026-10.md](docs/AUDIT-2026-10.md),
offene Punkte: [docs/AUDIT-2026-10-MASSNAHMEN.md](docs/AUDIT-2026-10-MASSNAHMEN.md)).

### Behoben
- **Umschalt-Modus:** Hotkey länger als ~0,5 s gehalten schaltete die Aufnahme
  durch den Tasten-Auto-Repeat sofort wieder aus.
- **Auto-Stop bei Stille:** das nächste Diktat brauchte zwei Hotkey-Drücke, weil
  der Hotkey-Manager vom automatischen Stopp nichts erfuhr. Der Stopp läuft
  jetzt außerdem nicht mehr im Audio-Callback-Thread.
- **Download abbrechen** zeigte „Schreiben fehlgeschlagen (Festplatte voll)“
  statt „Abgebrochen“; ein zweiter Klick konnte einen parallelen Download-Thread
  auf dieselbe Datei starten. Downloads haben jetzt einen 30-s-Socket-Timeout,
  damit eine eingeschlafene Verbindung nicht endlos hängt.
- **Hotkey-Aufnahme:** nicht abbildbare Tasten (Win, Numpad, Medientasten) werden
  verworfen statt als toter Hotkey gespeichert.
- `config.default.yaml` um `auto_stop_silence_s`, `initial_prompt`, `update_check` ergänzt.
- **Lange Diktate im Timeout** starteten den Server neu und liefen danach noch
  per CLI — bis zu dreimal Wartezeit. Jetzt wird sofort abgebrochen, das Overlay
  zeigt `ZU LANG`.
- **Einstellungen** werden atomar gespeichert (kein Totalverlust bei Absturz
  mitten im Schreiben), GPU-Cache und Settings überschreiben sich nicht mehr.
- **Modell-Download** brach ab, wenn neben einer zu kleinen `.bin` schon eine
  `.part` lag.
- **GPU-Erkennung:** Treiberleichen ausgebauter NVIDIA-Karten (ohne `nvcuda.dll`)
  führen nicht mehr zum CUDA-Backend.
- Fehlerdialoge aus dem Worker-Thread laufen über `MessageBoxW` statt einer
  zweiten Tk-Instanz.
- Nicht unterstützte Hotkey-Taste wird jetzt kurz erklärt statt still verworfen.

### Hinzugefügt
- **Einstellungen → Optionen → Beschleunigung:** Backend manuell wählen
  (Automatisch / NVIDIA / AMD / CPU).
- KI-Nachbearbeitung nutzt für nicht-deutsche Diktate englische Anweisungen und
  Beispiele (vorher zogen die deutschen Few-Shots kleine Modelle ins Deutsche).

### Sicherheit / Build
- GitHub Actions auf Commit-SHAs gepinnt, Dependabot für pip und Actions,
  Build-Werkzeuge in `requirements-dev.txt` gepinnt.
- Backend-Workflow: Vulkan-SDK-Checksumme, whisper.cpp per Commit-SHA.
- `wmic`, `powershell`, `taskkill` werden mit absolutem System32-Pfad gestartet;
  die Signaturprüfung des Ollama-Installers vergleicht den CN exakt.
- CI läuft bei eigenen PRs nur noch einmal.

### Intern
- Zykluslogik aus `app._run_cycle` als `RunSession` (`src/session.py`) testbar
  gemacht; Testsuite auch außerhalb von Windows sammelbar.

---

## [1.9.0] — 2026-09-20

Stabilitäts-Release. Nach längerer Nutzung hörte VoZii gelegentlich auf,
Diktate einzufügen — oder fügte den vorherigen Zwischenablage-Inhalt ein.
Die Ursachen dafür sind gefunden und behoben.

### Behoben
- **Einfügen brach ab, wenn der Mauszeiger in einer Bildschirmecke stand.**
  PyAutoGUIs „Fail-Safe" hat dort jeden programmatischen Tastendruck mit einer
  Exception abgebrochen — der Text blieb nur in der Zwischenablage liegen.
  Tastendrücke laufen jetzt direkt über die Win32-API (`SendInput`), ohne
  diese Falle. (Im Log nachweisbar als `PyAutoGUI fail-safe triggered`.)
- **Der vorherige Zwischenablage-Inhalt landete im Text.** Die Wiederherstellung
  der Zwischenablage lief nach festen 0,6 s — wenn die Ziel-App (Browser,
  Electron-Apps) unter Last länger für das Einfügen brauchte, kam sie zu früh.
  Sie läuft jetzt im Hintergrund mit 1,5 s und nur, wenn unser Text noch in der
  Ablage liegt.
- **„Kopiert nicht mehr".** Die Zwischenablage ist eine globale Systemressource;
  hält eine andere App (Office, Teams, RDP, Clipboard-Manager) sie kurz
  exklusiv, scheiterte das Schreiben sofort. VoZii versucht es jetzt bis zu 1 s
  lang erneut, prüft anschließend gegen, dass der Text wirklich drin steht —
  und fügt lieber gar nichts ein, als den falschen Inhalt.
- **Aufnahme ohne Ton, ohne jede Rückmeldung.** Wird das USB-Mikrofon kurz
  getrennt oder startet die Windows-Audio-Engine neu, liefert PortAudio keine
  Samples mehr, meldet das aber nicht — `stream.active` bleibt `True`. Der
  Hotkey tat dann bis zum Neustart nichts. Ein Watchdog prüft jetzt alle 15 s,
  ob noch Audio ankommt, und öffnet den Stream sonst neu; eine Aufnahme ohne
  Daten wird als Mikrofon-Fehler angezeigt statt stillschweigend verworfen.
- **Verlorene Hotkey-Events.** Aufnahme-Start und -Stopp liefen in je einem
  eigenen Thread ohne garantierte Reihenfolge — bei kurzem Druck konnte der
  Stopp vor dem Start ankommen und die Aufnahme lief endlos weiter. Beide
  laufen jetzt serialisiert über einen Dispatcher. Verschluckt Windows ein
  Release-Event (Hook-Timeout, Fokuswechsel), holt der Watchdog den Stopp nach,
  statt den Hotkey bis zum Neustart tot zu lassen.
- **Lange Diktate wurden abgeschnitten.** Der feste 60-s-Timeout reichte im
  Qualitätsmodus nicht für mehrminütige Aufnahmen — die Aufnahme war dann weg.
  Der Timeout wächst jetzt mit der Aufnahmelänge.
- **Start dauerte bis zu mehreren Minuten.** `wmic` gibt es auf aktuellen
  Win11-Builds nicht mehr, der PowerShell-Ersatz kostete je nach Maschine
  Sekunden bis Minuten — und lief bei *jedem* Start. Die GPU wird jetzt direkt
  aus der Registry gelesen (< 1 ms); der Hintergrund-Abgleich läuft nur noch
  wöchentlich.

### Geändert
- **whisper.cpp 1.9.2 → 1.9.4.** Die Binaries liegen wie bisher im eigenen,
  checksummen-verifizierten Mirror-Release (`backend-v1.9.4`); das AMD/Vulkan-
  Binary wird aus dem Original-Quellcode in unserer CI gebaut. Bestandsnutzer
  bekommen im Einstellungs-Fenster einen **Update**-Button — VoZii läuft bis
  dahin unverändert auf dem installierten Backend weiter.
- **Einstellungs-Fenster:** öffnet mittig auf dem Monitor, auf dem der
  Mauszeiger steht, und passt seine Höhe an den Inhalt an — Hotkey, Modell,
  Diktat-Sprache und Mikrofon sind ohne Scrollen sichtbar. *Eigene Begriffe*,
  *Transkription*, *Nachbearbeitung* und *Optionen* sind ein- und ausklappbar.
  Die Scrollleiste am rechten Rand erscheint erst, wenn ein Abschnitt
  aufgeklappt wird und der Inhalt über die Fensterhöhe hinauswächst — im
  Ruhezustand ist sie weg (CustomTkinter blendet sie von sich aus nie aus).
  (Die Zentrierung war auf High-DPI-Monitoren sichtbar daneben: CustomTkinter
  skaliert in `geometry()` nur Größe, nicht Position.)
- Zwischenablage und Tastendruck laufen unter Windows über eine eigene
  Win32-Anbindung (`src/winclip.py`); **PyAutoGUI entfällt** als Abhängigkeit
  (kleinere Exe, weniger Angriffsfläche).
- Abhängigkeiten aktualisiert: pynput 1.8.2, sounddevice 0.5.6, numpy 2.5.3,
  Pillow 12.3.0. CustomTkinter bleibt bewusst auf 5.2.2 — 6.0.0 ist ein
  Major-Release und gehört nicht in einen Stabilitäts-Release.

---

## [1.8.0] — 2026-08-26

### Neu
- **Auto-Stop bei Stille:** Im neuen Umschalt-Modus stoppt die Aufnahme nach
  wählbarer Stille-Dauer (2/3/5 s) von selbst — Diktat ohne zweiten Tastendruck.
  Der Aufnahme-Modus (Halten/Umschalten) ist jetzt direkt in den Einstellungen
  wählbar (vorher nur per config.yaml).
- **Eigene Begriffe:** Namen und Fachwörter (z. B. Firmennamen) als
  Erkennungs-Kontext für Whisper — neues Textfeld in den Einstellungen.
- **Update-Hinweis:** Ein stiller Check gegen GitHub zeigt im Einstellungs-Fenster
  an, wenn eine neue Version verfügbar ist (nur Versionsnummer, abschaltbar).
- **Verständliche Fehl-Diagnosen:** Blockiert Windows Smart App Control die
  Spracherkennung (Code 0xC0E90002) oder fehlt die VC++-Runtime (0xC0000135),
  erklärt VoZii das jetzt in einem Dialog samt Abhilfe — statt stiller leerer
  Diktate. Beim Start prüft VoZii die VC++-Runtime aktiv.

### Geändert
- **whisper.cpp 1.8.6 → 1.9.2**; alle Backend-Binaries kommen jetzt aus einem
  eigenen, checksummen-verifizierten Mirror-Release (das AMD/Vulkan-Binary wird
  aus dem Original-Quellcode in unserer CI gebaut — kein Dritt-Repo mehr).
  Bestandsnutzer bekommen im Einstellungs-Fenster einen Update-Button.
- Modell-Downloads sind auf eine feste Hugging-Face-Revision gepinnt
  (Upstream-Änderungen können Downloads nicht mehr brechen).
- Bei unbekannter Windows-Sprache startet die Oberfläche jetzt auf Englisch
  statt Deutsch; Download-/Installationsfehler erscheinen in allen 9 Sprachen.
- Die Exe trägt jetzt Windows-Dateieigenschaften (Version/Hersteller) und wird
  ohne UPX gebaut (weniger Antivirus-Fehlalarme, dafür ~40 % größer); jedem
  Release liegt eine `SHA256SUMS.txt` bei.

### Behoben
- Backend-Wechsel (z. B. CPU → NVIDIA) installierte nie neue Binaries und
  ließ alte DLLs liegen.
- Startfehler vor dem Logging endeten in einem stummen Absturz der Exe — jetzt
  Notfall-Log unter `%TEMP%\vozii_boot_error.log` plus Fehlerdialog; wiederholte
  Fehler erzeugen keine endlose Dialog-Kette mehr.
- Konnte die Lock-Datei nicht angelegt werden, meldete VoZii fälschlich
  „läuft bereits".
- Overlay-Schärfe im Autostart-Pfad auf High-DPI-Monitoren (DPI-Awareness-Call
  war auf x64 wirkungslos).
- Tcl/Tk-Absturz beim Beenden (Event 1000, tcl86t.dll).

### Doku
- Neu: [docs/TROUBLESHOOTING.md](docs/TROUBLESHOOTING.md) (Smart App Control,
  VC++-Runtime, SmartScreen, %TEMP%-Policies, Log-Fundorte) + kompakte
  Troubleshooting-Tabelle im README.

---

## [1.7.1] — 2026-08-05

### Neu
- **Credit-Fußzeile:** Dezentes `// code: haZii.org`-Badge unten im
  Einstellungs-Fenster (unter dem Start-Button) — klickbar, öffnet hazii.org
  im Standard-Browser. Gleiches Badge im README-Footer.

### Intern
- CI: `actions/checkout` und `actions/setup-python` auf v7 angehoben
  (Node-20-Deprecation-Warnung beseitigt).

---

## [1.7.0] — 2026-06-24

### Neu
- **Mehrsprachige Oberfläche:** VoZii spricht jetzt 9 Sprachen — Deutsch, English,
  Español, Français, Português, Русский, 中文 (vereinfacht), 日本語, العربية.
  Oben rechts im Einstellungs-Fenster wählt ein kleiner 🌐-Picker die Sprache;
  die gesamte Oberfläche, das Tray-Menü, das Overlay und alle Dialoge schalten
  sofort um. Beim ersten Start wird die Windows-Sprache automatisch erkannt.
- **Diktat-Sprache als Dropdown:** Statt nur Deutsch/Englisch jetzt 18 gängige
  Sprachen (als Eigenname) plus „Automatisch erkennen" (deckt alle ~99 Whisper-
  Sprachen ab). Oberflächen- und Diktat-Sprache sind unabhängig — z. B. englische
  UI mit deutschem Diktat.

### Hinweise
- **Arabisch (RTL):** Text wird rechtsläufig korrekt dargestellt; das Gesamt-Layout
  wird nicht gespiegelt (übliche Grenze bei tkinter-Panels).
- CJK-/Arabisch-Schriften rendern über den automatischen Windows-Font-Fallback —
  keine zusätzlichen Schrift-Downloads nötig.

---

## [1.6.0] — 2026-06-15

### Neu
- **Whisper large-v3-turbo:** Modernes Diktat-Modell (8× schneller als large-v3,
  nahezu gleiche Qualität). Modell-Auswahl jetzt in 3 Stufen: Schnell (Tiny),
  **Empfohlen** (Turbo q5, 550 MB — beste Qualität bei kleiner Größe, ideal für
  Laptops), Beste (Turbo HQ, 1,5 GB). Bestehende tiny/small/medium bleiben nutzbar.
- **Ollama-Modell-Auswahl (Smart/Prompt):** 3 Stufen Schnell (llama3.2:1b) /
  Ausgewogen (qwen2.5:3b, neuer Standard) / Beste (gemma3:4b) — passt sich dem
  Gerät an, läuft auf vielen Laptops effektiv.
- **Sichtbare Kurzbeschreibungen** unter jeder Auswahl (Modell, Transkription,
  Modi, KI-Modell) — klar erklärt, was die Optionen bedeuten.

### Verbessert
- **Smart/Prompt-Nachbearbeitung** komplett überarbeitet: Chat-API mit System-
  Prompt + Few-Shot-Beispielen (zuverlässiger bei kleinen Modellen), pro-Modus
  abgestimmte Temperatur, Output-Bereinigung (entfernt Vorworte/Anführungs-
  zeichen/Reasoning). Live gegen echtes Ollama getestet.
- **whisper.cpp auf v1.8.6** aktualisiert (NVIDIA/CPU-Binaries, neue Checksummen).
- **Status-Overlay:** Lade-Punkte sitzen jetzt millimetergenau im Feld
  (Breite aus echter Render-Ausdehnung statt Font-Messung — DPI-genau).

---

## [1.5.3] — 2026-06-13

### Fixed
- **Status-Overlay:** Beim Transkribieren ragten die animierten Lade-Punkte aus
  dem abgerundeten Feld. Das Feld wird jetzt auf den breitesten Animations-Frame
  dimensioniert und bleibt stabil — alle Punkte sitzen mit Rand im Kasten.

---

## [1.5.2] — 2026-06-13

Audit-Runde nach Nutzer-Feedback: Fensterverhalten, Hintergrund-Prozess,
Historie-Anzeige und das erste Einfügen behoben; dazu ein Leanness-Pass.

### Fixed
- **Fenster nicht mehr dauerhaft im Vordergrund + minimierbar:** Das
  Settings-Fenster hat jetzt eine native (dunkle) Titelleiste statt eines
  randlosen Always-on-Top-Fensters. Minimieren, Taskbar und „andere Fenster
  davor schieben" funktionieren nativ.
- **Start-Button bleibt sichtbar:** Beim Aufklappen der Nachbearbeitung wurde
  der „Starten"-Button zusammengequetscht. Er ist jetzt unten fixiert, der
  Inhalt scrollt bei Bedarf.
- **Kein verwaister Hintergrund-Prozess mehr:** Der whisper-server läuft in
  einem Windows-Job-Object und wird automatisch mitbeendet — selbst wenn VoZii
  abstürzt oder hart per Task-Manager beendet wird.
- **Transkriptions-Historie zuverlässig:** Das Tray-Menü wird als dynamisches
  Generator-Menü gebaut und ist beim Öffnen immer aktuell (kein
  Cross-Thread-Neuaufbau mehr).
- **Erstes Diktat kopiert das Richtige:** Die Zwischenablage wurde nach dem
  Einfügen zu früh wiederhergestellt, sodass langsame Apps (oft beim ersten
  Mal) den alten Inhalt einfügten. Längere Wartezeit + Restore nur, wenn der
  Diktattext noch in der Zwischenablage liegt.

### Changed
- Leanness-Pass: doppeltes `MODEL_FILES`-Dict entfernt, redundante GUI-Logik
  und tote Code-Zweige bereinigt, gemeinsamer Stil für die SegmentedButtons.

---

## [1.5.1] — 2026-06-12

### Fixed
- **Startup-Crash sobald die Historie Einträge hatte:** pystray erlaubt
  Menü-Actions nur mit exakt 0/1/2 Parametern — das History-Item nutzte ein
  Lambda mit Default-Parameter (3) und liess die App mit ValueError abstürzen.
  Jetzt Closure mit korrekter Signatur + Regressionstest, der das ganze
  Tray-Menü mit echtem pystray baut.
- **Ressourcen-Leak bei Zyklus-Crash:** `_run_cycle` räumt jetzt per
  try/finally auf — vorher startete jede Crash-Schleife einen weiteren
  whisper-server (je ~1,5 GB RAM beim Medium-Modell) und liess Audio-Streams
  offen.

---

## [1.5.0] — 2026-06-12

Großer Overhaul nach komplettem Audit: schneller, robuster, sicherer, schöner.

### Performance
- **whisper-server-Modus:** Das Whisper-Modell bleibt im RAM statt bei jedem
  Diktat neu von der Platte zu laden (spart je nach Modell 2–10 s pro
  Transkription). Automatischer CLI-Fallback bei Problemen.
- **Schnell/Genau-Modus:** Greedy-Decoding als Default (3–5x schneller),
  Beam-Search 5 optional; Whisper nutzt jetzt mehrere CPU-Threads.
- **Persistenter Audio-Stream:** Kein Geräte-Öffnen mehr beim Hotkey-Druck —
  keine abgeschnittenen ersten Silben.
- **GPU-Erkennung gecacht:** App-Start ohne 5–10 s wmic/PowerShell-Wartezeit.
- **Exe halbiert:** 62 → 32 MB (scipy durch numpy/stdlib ersetzt).

### Neu
- **Transkriptions-Historie:** Letzte 50 Diktate lokal gespeichert, die
  letzten 5 im Tray-Menü wieder kopierbar. Abschaltbar, löschbar.
- **Mikrofontest** in den Settings mit Live-Pegelanzeige.
- **Zwischenablage-Wiederherstellung:** Nach dem Einfügen wird der vorherige
  Clipboard-Inhalt wiederhergestellt (abschaltbar).
- **Halluzinations-Filter:** Whisper-Phantome bei Stille ("Untertitelung des
  ZDF", "Thanks for watching", …) werden verworfen.
- **Brand-Fonts:** Inter + JetBrains Mono (wie hazii.org) gebündelt und zur
  Laufzeit privat geladen.

### Windows 11
- Per-Monitor-V2-DPI-Awareness; Overlay folgt dem Monitor mit dem Mauszeiger,
  abgerundete Ecken, sprechende Status-Codes (CLIP/SHORT/ERR:MIC/…).
- Einfügen wartet, bis die Hotkey-Modifier losgelassen sind (kein
  versehentliches Ctrl+Shift+V mehr).
- Hotkey-Watchdog: tote Low-Level-Hooks werden automatisch neu gestartet.
- Autostart startet direkt in den Tray (kein Settings-Fenster beim Boot).
- Daten liegen jetzt unter `%LOCALAPPDATA%\VoZii` (Bestandsinstallationen
  neben der .exe werden weiter genutzt) — keine 1,5-GB-Modelle mehr in
  Downloads/OneDrive.

### Sicherheit
- SHA256-Verifikation für Whisper-Modelle und Binary-Zips (gepinnte Hashes).
- Ollama-Installer wird vor dem Ausführen per Authenticode-Signatur geprüft.
- Download-Resume nur noch bei HTTP 206 (keine korrupten Dateien mehr),
  ZIP-Extraktion mit Path-Traversal-Schutz, Disk-Space-Check vor Downloads.

### Sonstiges
- Settings: Ollama-Sektion einklappbar, Tooltips, Download-ETA, Validierung
  vor dem Start, Ton-Feedback-Schalter, First-Run-Hinweis.
- CI: Lint (ruff) + Test-Suite (69 Tests) auf jedem Push, automatischer
  Release-Build bei Version-Tags.

---

## [1.4.0] — 2026-04-11

### Changed — Neue Modus-Struktur (Genspark Speakly Style)

**Vorher (4 Modi):** Aus / Clean / Format / Prompt
**Jetzt (3 Modi):** Aus / **Smart** / Prompt

**Warum?** Der Clean-Modus fühlte sich redundant an — Whisper selbst lässt oft schon Füllwörter aus. Der Format-Modus war zu rigide (fixes Markdown). Inspiriert von [Genspark Speakly](https://speakly.ai/) haben wir beide zu einem intelligenten **Smart-Modus** zusammengefasst.

### Neu: Smart-Modus

Ein einziger intelligenter Modus der alles kann:
- Füllwörter entfernen + Grammatik korrigieren
- **Context-aware Formatierung** — erkennt automatisch ob der Text eine Liste, Absätze oder ein einfacher Satz sein soll
- **Voice Commands erkennen** — sag "als Liste", "als Email", "Überschrift", "als Code", "neuer Absatz" und der Smart-Modus befolgt den Command (und entfernt ihn aus dem Output!)

**Beispiele:**
- *"ähm ich wollte halt sagen dass das tool super funktioniert"* → "Ich wollte sagen, dass das Tool super funktioniert."
- *"ich brauche folgende zutaten als Liste mehl zucker butter eier"* → Bullet-Liste mit Mehl, Zucker, Butter, Eier (ohne "als Liste")
- *"schreibe als Email an Tom dass wir morgen treffen"* → formeller Email-Text
- *"Überschrift Projektplan Q2 dann darunter eine Liste mit meilensteinen"* → `# Projektplan Q2` + Liste

### Migration

Alte Config-Werte werden **automatisch migriert**: wenn `post_processing_mode: clean` oder `format` → wird auf `smart` gesetzt und in der config.yaml gespeichert. Kein manuelles Eingreifen nötig.

---

## [1.3.2] — 2026-04-11

### Fixed
- **Layout-Shift beim Ollama-Start:** Klick auf Mini-Button "▶" triggerte das große Download-UI (100px hoch), die gesamte Settings-Anzeige rutschte nach unten. Jetzt wird beim Start nur der Status-Text aktualisiert, kein Layout-Shift.
- **Overlay-Indikator "hängt" während Post-Processing:** Wenn Ollama den Text verarbeitet (kann bei großen Texten mehrere Sekunden dauern), blieb das Overlay statisch auf "· · ·" stehen. Jetzt animiert das Overlay die Dots (Zyklus: · → · · → · · · → · ·) alle 300ms, zeigt klar dass das Tool noch arbeitet.

### Changed
- `_handle_ollama_start()` nutzt nicht mehr `_ollama_busy = True` — der Start ist keine Download-Operation und braucht kein Download-UI
- `RecordingOverlay._apply()` startet Animation-Loop bei TRANSCRIBING state

---

## [1.3.1] — 2026-04-11

### Fixed
- **Kritisch: Tool startete nicht mehr nach Klick auf "Starten"** — `_save()` referenzierte `self._ollama_running` und `self._ollama_models`, die in v1.3.0 durch `self._ollama_state` ersetzt wurden. AttributeError crashte den Save-Callback stumm, Settings-Fenster schloss sich aber Tool lief nicht.

### Added
- **Start/Stop Mini-Button** rechts neben dem Ollama-Status:
  - `▶` (Start) wenn Ollama installiert aber nicht gestartet
  - `■` (Stop) wenn Ollama läuft (egal ob Modell da ist)
  - Hover-Farbe: Grün für Start, Rot für Stop
- `stop_ollama()` in `text_processor.py` — beendet "ollama app.exe" + "ollama.exe" via taskkill

### Changed
- State `installed_not_running`: Kein großer "Ollama starten" Button mehr, stattdessen der kompakte Mini-Button (weniger Redundanz)

---

## [1.3.0] — 2026-04-11

### Added
- **4-State Ollama-Erkennung** statt 3 States:
  - `ready` — Ollama läuft, Modell da
  - `no_model` — Ollama läuft, Modell fehlt → Button "Modell laden"
  - `installed_not_running` — **NEU!** Ollama installiert, nicht gestartet → Button "Ollama starten"
  - `not_installed` — Ollama nicht installiert → Button "Ollama installieren"
- `is_ollama_installed()` in `text_processor.py` — erkennt Ollama via `shutil.which()` + bekannte Install-Pfade (`%LOCALAPPDATA%\Programs\Ollama`)
- `start_ollama()` in `text_processor.py` — startet die GUI-App (bevorzugt) oder `ollama serve`, pollt API bis erreichbar
- **Cancel-Button während Install/Pull** — immer sichtbar, bricht Download graceful ab (löscht temp Dateien)
- **Verbesserte Download-Anzeige:**
  - Große Prozent-Anzeige (20px Mono, Cyan)
  - Dickere Progress-Bar (8px statt 4px)
  - Live Speed (MB/s) alle 200ms aktualisiert
  - Detail-Zeile: "650 MB / 2048 MB · 12.3 MB/s · Status"

### Changed
- `install_ollama()` und `pull_model()` akzeptieren jetzt `cancel_event` Parameter (threading.Event)
- Chunked Download statt `urlretrieve()` für Cancel-Support + Speed-Tracking
- UI-Widget `ollama_dl_frame` als dedicated Download-Container

### Fixed
- Wenn Ollama installiert ist aber nicht läuft, wird VoZii nicht mehr fälschlicherweise "nicht installiert" zeigen
- Abgebrochene Downloads hinterlassen keine `.part` Dateien mehr

---

## [1.2.0] — 2026-04-11

### Added
- **One-Click Ollama Setup** — kein Terminal, kein manueller Download
  - Smart Nachbearbeitungs-Section mit 3 States
  - **Nicht installiert:** Button "Ollama einrichten (3 GB gesamt)" lädt Installer, startet ihn, wartet bis API bereit, lädt Modell
  - **Modell fehlt:** Button "Modell herunterladen (2 GB)" nutzt Ollama Pull API mit Streaming-Progress
  - **Bereit:** Status "● Ollama bereit · llama3.2:3b"
  - Live Progress-Bar während Install/Pull
- `install_ollama()` in `text_processor.py` — Auto-Download + Auto-Start des Windows-Installers
- `pull_model()` in `text_processor.py` — nutzt `POST /api/pull` mit Streaming für Live-Progress
- `get_ollama_state()` — zentrale State-Detection

### Changed (Multi-Hardware Robustness)
- **`hardware.py`**: PowerShell-Fallback via `Get-CimInstance Win32_VideoController`
  - Fixt Systeme auf neueren Windows 11 Builds wo `wmic` deprecated/nicht installiert ist
  - Intel GPUs werden explizit als CPU-Fallback behandelt (mit Log-Info)
- **`paths.py`**: Schreibbarkeits-Check + Fallback auf `%LOCALAPPDATA%\VoZii`
  - Fixt Installation in read-only Ordnern (`C:\Program Files\`, OneDrive, etc.)
  - `config.yaml`, `vozii.log`, `whisper-cpp/` landen automatisch in `%LOCALAPPDATA%\VoZii` wenn .exe-Ordner nicht schreibbar

### Technical
- Keine neue Dependency — `urllib.request`, `subprocess`, `tempfile` (alles stdlib)
- Ollama-Installer: `https://ollama.com/download/OllamaSetup.exe` (kein Admin nötig)
- Installer-Timeout: 180s (für langsame Systeme)
- Progress-Updates thread-safe via `root.after(0, ...)`

---

## [1.1.0] — 2026-04-11

### Added
- **Text Post-Processing via Ollama** (optional, komplett lokal)
  - **Clean** Mode: Entfernt Füllwörter, korrigiert Grammatik und Interpunktion
  - **Format** Mode: Clean + Markdown-Struktur (Überschriften, Listen, Fettschrift)
  - **Prompt** Mode: Verwandelt gesprochenen Text in einen perfekten AI-Prompt
  - **Aus** Mode: Raw Whisper-Output (Standard)
- Neue Settings-Section "Nachbearbeitung" mit Live-Status-Anzeige
  - "● Ollama bereit · modellname" wenn Ollama läuft
  - "○ Ollama nicht gefunden" wenn nicht erreichbar (Section disabled)
- `src/text_processor.py` — TextProcessor-Klasse + Ollama HTTP-Integration
- Automatischer Fallback auf Raw-Text wenn Ollama-Call fehlschlägt

### Changed
- Settings-Fenster höher (580 → 680 px) für die neue Section
- README.md: Section "Nachbearbeitung (optional)" mit Ollama-Setup-Anleitung

### Technical
- Keine neue Dependency: Ollama-Integration nutzt `urllib.request` (stdlib)
- Ollama läuft auf `http://localhost:11434`
- Default-Modell: `llama3.2:3b` (~2 GB, schnell mit GPU)

---

## [1.0.0] — 2026-04-10

### Initial Release

**Core Features:**
- Voice-to-Text via [whisper.cpp](https://github.com/ggerganov/whisper.cpp)
- Push-to-Talk Hotkey mit Tastatur- und Maustasten-Support
- Toggle-Mode als Alternative
- Mehrsprachig: Deutsch, English, Auto-Detect
- Whisper-Modelle: Tiny, Small, Medium

**Hardware:**
- Auto-Detection NVIDIA (CUDA) / AMD (Vulkan) / CPU (BLAS)
- DirectSound Mikrofon-Auswahl mit automatischem Fallback
- Sample-Rate Resampling via scipy (48 kHz → 16 kHz für Whisper)

**UI / UX:**
- haZii Corporate Design (Dark Mode, Cyan Akzent)
- Borderless draggable Settings-Fenster
- CustomTkinter Komponenten
- System Tray mit dynamischem Icon
- Recording-Overlay (schlank, unsichtbar in Taskbar)
- Modell-Download mit Progress-Bar direkt in der GUI

**Reliability:**
- Single-Instance Lock via `msvcrt.locking`
- RotatingFileHandler Logging zu `vozii.log`
- `sys.excepthook` + `threading.excepthook` für stumme Thread-Exceptions
- Download-Resume für abgebrochene Modell-Downloads
- Modell-Integritätsprüfung (Datei-Größe)
- Exception-Handling in allen kritischen Pfaden

**Distribution:**
- Single-File .exe (62 MB) via PyInstaller
- Keine Installation erforderlich
- whisper.cpp + Modell werden beim ersten Start heruntergeladen
- Windows Auto-Start Option (Registry)

### Lizenz
Proprietär. Siehe [LICENSE](LICENSE).
