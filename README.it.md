<div align="center">

<img src="assets/banner.jpeg" alt="Mega Downloader X" width="100%">

# Mega Downloader X · MDX

[English](README.md) · **Italiano**

**Scarica da Mega.nz più di 5 GB al giorno** — spezzando il download in tanti chunk, ognuno instradato su un **proxy gratuito diverso** e in parallelo, non ci sono limiti.

![version](https://img.shields.io/badge/version-1.0.0-blue)
![python](https://img.shields.io/badge/python-3.11%E2%80%933.14-blue)
![platform](https://img.shields.io/badge/platform-Windows%20%7C%20macOS%20%7C%20Linux-lightgrey)
![gui](https://img.shields.io/badge/GUI-PyQt6-green)
![license](https://img.shields.io/badge/license-MIT-green)

[GitHub](https://github.com/huchukato/mega-downloader-x) · [Scarica](https://github.com/huchukato/mega-downloader-x/releases/latest) · [Come funziona](#-come-funziona) · [Segnala un bug](https://github.com/huchukato/mega-downloader-x/issues)

</div>

---

## 🚀 Panoramica

App **desktop per Windows, macOS e Linux** (Python + PyQt6) che scarica file **e intere cartelle** da Mega.nz instradando il traffico su proxy HTTP pubblici e gratuiti. Il file viene diviso in una **coda di chunk a dimensione fissa**, scaricati in parallelo ognuno su un proxy diverso, decifrati al volo e riassemblati. Nata come test tecnico di rotazione IP, oggi è un downloader a uso reale, single-user e single-process. L'interfaccia è **bilingue, italiano e inglese**.

## ✨ Perché è diversa

- **Specifica per Mega** — resolve del link pubblico e decifratura AES integrati (nessuna dipendenza da `mega.py`).
- **Pool di proxy gratuiti validato e con punteggio** — scraping da decine di fonti (circa 70), validazione a due stadi (opzionalmente a tre con test di velocità), reputazione per proxy, cache su disco, rigenerazione in background.
- **Un proxy diverso per ogni chunk** — la rotazione è per-chunk, non per-file: se un proxy cade, perdi al massimo un chunk.
- **Resume granulare** — i chunk completati sopravvivono a crash, cambio proxy e cambio numero di connessioni.

## 🧩 Caratteristiche

- Coda di **chunk a dimensione fissa** (default 32 MB, configurabile) da 10 connessioni HTTP Range parallele, con supporto a più file contemporaneamente (configurabile).
- **Decifratura in streaming** su disco (RAM costante anche su file da molti GB), pattern `.part` + rinomina atomica.
- **Resume** dei download interrotti e **riavvio** di falliti/abbandonati/annullati (riprende solo i chunk mancanti).
- **Limite di tempo per file** configurabile; oltre la soglia il file viene abbandonato.
- **Storico download** con avviso sui link già scaricati (dedup per handle Mega).
- **Aggiunta di link a sessione in corso**: i nuovi link entrano in coda senza fermare i download né rifare la raccolta dei proxy; si sceglie se metterli in fondo o subito dopo il file in corso, e i link già presenti nella sessione vengono segnalati prima di aggiungerli.
- **Link a cartella Mega** (`/folder/`): la cartella viene espansa nei singoli file, salvati ad albero sotto un'unica cartella col nome originale.
- **Watchdog per chunk**: scarta i proxy troppo lenti o che non finiscono in tempo.
- **Pannello "Funzioni sperimentali"** con connessioni per file, budget per pezzo e selezione per velocità con soglia configurabile (test di velocità reale + selezione proxy per throughput).
- **Diagnostica crash passiva** sempre attiva (heartbeat di memoria, traceback multi-thread), log strutturato universale (`logs/events.jsonl`) e un generatore di report HTML (`tools/report.py`).
- **Interfaccia** a schede con cruscotto compatto a 3 zone (velocità, download, proxy) — gauge radiale di velocità (% del picco di sessione), barra segmentata per lo stato dei download, card compatte per lo stato del pool proxy — filtri job a pulsanti con conteggio dei file per stato (in corso/completati/non completati), tema chiaro/scuro, pausa/ripresa/annullo globali e per singolo job.
- **Interfaccia bilingue italiano/inglese**: al primo avvio segue la lingua del sistema, poi si sceglie dal menu Impostazioni (Automatica / Italiano / English) e il cambio è immediato, senza riavviare. È tradotta tutta l'interfaccia, messaggi d'errore compresi; i messaggi nei file di log restano in italiano perché servono alla diagnosi.
- **Icona nell'area di notifica**: riducendo la finestra si sceglie (una volta o per sempre) se mandarla accanto all'orologio o lasciarla nella barra delle applicazioni; avvisi a comparsa a ogni file completato, a ogni errore e a coda completata. La X chiude il programma, come sempre.
- **Manutenzione dei dati su disco**: da Impostazioni si azzerano storico dei download, sessione salvata, cartella dei download, log e cache dei proxy. Ogni voce mostra quanto occupa davvero, niente è pre-selezionato, l'elenco di ciò che sparisce viene mostrato prima di cancellare e con un download in corso le voci pericolose sono disattivate.
- **Modalità CLI** per macchine headless.

## ⚡ Installazione rapida

**Per usarla** — scarica il pacchetto pronto per il tuo OS dalla [Release più recente](https://github.com/huchukato/mega-downloader-x/releases/latest):
- **Windows**: `MegaDownloaderX-windows-x64.zip` → estrai → esegui `MegaDownloaderX\MegaDownloaderX.exe`
- **macOS (Apple Silicon)**: `MegaDownloaderX-macos-arm64.zip` → estrai → apri `MegaDownloaderX.app` (primo avvio: tasto destro → **Apri**, l'app non è firmata)
- **Linux x64**: `MegaDownloaderX-linux-x64.tar.gz` → estrai → esegui `MegaDownloaderX/MegaDownloaderX`

**Dai sorgenti** — richiede Python 3.11–3.14:

Windows:
```bat
git clone https://github.com/huchukato/mega-downloader-x
cd mega-downloader-x
install.bat
```

macOS/Linux:
```bash
git clone https://github.com/huchukato/mega-downloader-x
cd mega-downloader-x
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python -m src.main
```

Su Windows un solo comando prepara tutto: dipendenze runtime (`requirements.txt`), dipendenze di test/strumenti (`requirements-dev.txt`, servono a `pytest` e a `tools/demo/demo_runner.py`) e verifica/installazione di **ffmpeg** (richiesto solo dal demo runner in modalità video; l'app vera e propria non lo usa). Per installare solo l'app di base, senza test/strumenti né ffmpeg: `powershell -ExecutionPolicy Bypass -File install.ps1 -Minimal`.

> Il `venv` non è portabile tra macchine: se sposti il progetto, non copiare `venv/` e riesegui il setup.

> **Lingua degli script** — `install.ps1` e `package.ps1` mostrano i messaggi in **inglese per impostazione predefinita**. Per l'italiano, eseguili con `-Lang IT`, es. `powershell -ExecutionPolicy Bypass -File install.ps1 -Lang IT`.

### 🖥️ Build standalone (senza Python)

`build.sh` impacchetta l'app con PyInstaller (`mega_downloader.spec`): su macOS produce `dist/MegaDownloaderX.app`, su Windows/Linux una cartella autonoma `dist/MegaDownloaderX/`. I dati scrivibili (download, log, preferenze, cache) vanno nella cartella utente del sistema, non nel bundle. Richiede un venv con `requirements.txt` + `pyinstaller` installati. Lo stesso build gira automaticamente su GitHub Actions a ogni tag `v*` (vedi `.github/workflows/release.yml`).

## 🔧 Uso in breve

1. Incolla uno o più link `https://mega.nz/...` — a **file singolo** o a **cartella** — (o importali da un file `.txt`).
2. Regola le opzioni dal menù **Impostazioni** e premi **Avvia**.
3. Segui avanzamento, velocità e tentativi per ogni file; metti in pausa, riavvia o annulla quando vuoi.

CLI senza interfaccia:
```powershell
# Windows
.\venv\Scripts\python.exe -m tools.cli_download "https://mega.nz/file/..."
# macOS/Linux
.venv/bin/python -m tools.cli_download "https://mega.nz/file/..."
```

> Si consiglia di lasciare i valori predefiniti (1 download, chunk da 32 MB).

## ⚙️ Come funziona

1. **Procura i proxy** — scraping da fonti pubbliche → scrematura in due passaggi (è vivo? raggiunge Mega?) → pool con punteggio.
2. **Scarica** — resolve del link, divisione in chunk, N connessioni parallele su proxy diversi, decifratura in streaming, riassemblaggio e rinomina atomica.
3. **Mantiene il pool in forma** — un refresher in background rimpiazza i proxy esauriti senza fermare i download.

## ⚠️ Limiti noti

- I proxy gratuiti hanno mortalità elevata: è normale che la validazione ne scarti la maggior parte.
- La velocità dipende dai proxy: tipicamente da decine a poche centinaia di KB/s.
- Mega può applicare rate-limit allo stesso file anche da IP diversi (403/509 dal CDN): i proxy temporaneamente bloccati vengono messi a riposo e riusati.
- Verifica MAC del file scaricato non ancora implementata (pianificata).

## 🛡️ Disclaimer

Strumento pensato **esclusivamente per scaricare file di tua proprietà o che hai il diritto di scaricare**. Aggirare i limiti tecnici di un servizio può toccarne i termini d'uso, e i proxy pubblici sono gestiti da terzi sconosciuti: usalo in modo responsabile e **mai per dati sensibili**. L'autore fornisce uno strumento tecnico neutro e non si assume responsabilità per usi impropri.

## 📄 Licenza

Distribuito con licenza **MIT** — uso, modifica e ridistribuzione liberi, anche commerciali, senza garanzia. Vedi [`LICENSE`](LICENSE).

---

<div align="center">
Creato da <b>huchukato</b>
</div>
