# Personal Video Editor

![Personal Video Editor. Fotogrammi cinematografici e una forma d'onda su fondo scuro.](docs/cover.webp)

**Montaggio video locale, dal primo taglio all'MP4.** Sincronizza le clip con la musica, anima le parole e applica effetti in una timeline JSON modificabile. L'export Remotion produce video **9:16 o 16:9 in 1080p**, con una bozza a metà risoluzione e sei fotogrammi di controllo.

**[Release](https://github.com/alessiofazio/PersonalVideoEditor/releases)** · **[Scarica il codice ZIP](https://github.com/alessiofazio/PersonalVideoEditor/archive/refs/heads/main.zip)** · **[Installazione](#installazione-riproducibile-su-windows)** · **[Modelli](#modelli-di-trascrizione)** · **[Licenza MIT](LICENSE)**

Ogni release include un archivio del sorgente alla versione del tag. Lo ZIP di `main` contiene invece lo stato più recente del progetto. Per ricevere gli aggiornamenti via Git, clona il repository seguendo le [opzioni di download di GitHub](https://docs.github.com/en/repositories/working-with-files/using-files/downloading-source-code-archives).

```bash
git clone https://github.com/alessiofazio/PersonalVideoEditor.git
cd PersonalVideoEditor
```

## Dove gira

| Sistema | Stato |
| --- | --- |
| **Windows x64** | Flusso completo verificato con Python 3.11, Node.js 22, FFmpeg 9.1, Remotion 4.0.550 e GPU Intel Graphics. |
| **macOS** | Il launcher prevede `.venv/bin/python`. Verifica su macOS 15+ con le dipendenze installate e lo smoke test. Il flusso completo è stato verificato su Windows. |
| **Linux** | Il launcher prevede `.venv/bin/python`. Usa un sistema compatibile con Chrome Headless Shell, per esempio Ubuntu 22.04+ con le librerie richieste. Il flusso completo è stato verificato su Windows. |

Il rendering usa il browser headless di Remotion. Consulta i [requisiti ufficiali di Remotion](https://www.remotion.dev/docs#system-requirements) e le [dipendenze Linux del browser](https://www.remotion.dev/docs/docker) per l'ambiente scelto. GitHub ospita codice e documentazione. L'analisi e il rendering avvengono sul PC che esegue il progetto.

## Modelli di trascrizione

Il progetto usa **faster-whisper** sulla **CPU in int8**, con timestamp per parola. Il modello predefinito è **`small`**. Puoi scegliere italiano, inglese o rilevamento automatico. I modelli disponibili nel comando `analyze` sono multilingue. Per i requisiti del motore consulta [faster-whisper](https://github.com/SYSTRAN/faster-whisper#requirements).

| Flag `--model` | Quando usarlo |
| --- | --- |
| `tiny` o `base` | Prove veloci o macchine con risorse limitate. |
| `small` | Prima scelta per l'analisi quotidiana. |
| `medium` o `large-v3` | Tentativo di migliorare le trascrizioni difficili, con più tempo e memoria. |

Il modello selezionato viene scaricato al primo utilizzo in `work/models/whisper/`. Per l'allineamento facoltativo usa `--align whisperx` dopo aver installato l'extra. Per montaggi che non richiedono trascrizione puoi passare `--no-transcript`.

La [memoria del progetto](docs/MEMORIA.md) conserva preferenze e stato operativo fra le sessioni. Prima di iniziare un nuovo video usa il [brief di montaggio](docs/BRIEF-MONTAGGIO.md). Al termine aggiorna la memoria con le decisioni riutilizzabili e i controlli superati.

## Verifica dell'ambiente

Prima di ogni montaggio controlla la macchina e confronta le versioni con il [lockfile npm](package-lock.json) e le [dipendenze Python](requirements.txt). Su Windows usa `.\.venv\Scripts\python.exe` per verificare Python e pip. Su macOS o Linux usa `./.venv/bin/python`.

| Controllo | Comandi o criterio |
| --- | --- |
| Strumenti di base | `git --version`, `node --version`, `npm --version`, `npx --version`, `ffmpeg -version`, `ffprobe -version` |
| Dipendenze progetto | `npm ls --depth=0`, `python --version` e `python -m pip check` dalla `.venv`. Per import, schema e build usa `npm run smoke`. |
| Skill e risorse opzionali | Verifica `.agents/skills/` e gli extra richiesti. Rileva GPU e CUDA se pertinenti. `uv` e CUDA sono facoltativi per il flusso base. |

Se manca una dipendenza locale, ripristinala dai file di versione del progetto quando l'installazione è già autorizzata. Se serve un'installazione di sistema o un intervento con permessi elevati, verifica l'autorizzazione esistente e chiedi il permesso quando serve. Ricontrolla lo strumento dopo la correzione.

## Primo montaggio

Esegui i comandi dalla root. Su PowerShell puoi usare `npm.cmd` al posto di `npm` se la policy locale blocca gli script PowerShell.

1. Metti i video in `input/` e, se serve, un riferimento in `reference/`. La sequenza iniziale segue l'ordine alfabetico dei percorsi. Usa prefissi come `01-` e `02-`. Le reference restano fuori dal montaggio.
2. Metti l'eventuale musica in `assets/audio/`, le LUT in `assets/luts/` e i font con licenza adatta in `assets/fonts/`. I percorsi predefiniti sono `assets/fonts/Sans.ttf` per parole e caption e `assets/fonts/Script.ttf` per la parola principale di HeroLockup. Puoi indicare nomi diversi con `--sans` e `--script`. I file dei font non sono distribuiti con il progetto.
3. Esegui l'analisi. Al primo parlato faster-whisper scarica il modello multilingue in `work/models/whisper/`. La trascrizione avviene sulla CPU in int8. Per B-roll senza parlato usa `--no-transcript`.

```powershell
npm run probe
npm run analyze -- --format 9:16 --fps 30 --language it
npm run validate -- --assets
```

Per un montaggio orizzontale, un esempio alternativo è `npm run analyze -- --format 16:9 --fit letterbox --language en --music assets/audio/brano.wav --split-scenes`. Se c'è già una timeline il programma si ferma prima di sostituirla.

### Dalla timeline al finale

1. Rivedi il JSON, confrontalo con [l'esempio](data/timeline.example.json) e verifica `npm run validate -- --assets`. Puoi usare `npm run studio` per ispezionare il montaggio. Riapri Studio dopo una modifica ai dati. Il comando usa una copia temporanea dei soli asset selezionati.
2. Dopo la conferma della timeline, esegui `npm run draft -- --confirm-timeline`. La cartella `output/drafts/ID/` conterrà `draft.mp4` a 540×960 o 960×540 e sei PNG. L'ID viene stampato dal comando.
3. Guarda il video con audio e controlla i sei PNG. Verifica apertura, due tagli, lockup, chiusura e margini del testo. Se mancano tagli o titoli, vengono scelti fotogrammi distribuiti nel tempo. Il rettangolo ciano compare solo nel PNG della zona sicura. I margini sono modificabili in `style.safe`.
4. **Solo dopo l'approvazione esplicita di quella bozza** esegui `npm run final -- --approve ID` sostituendo ID con il valore controllato. L'output è `output/final/edit-ID.mp4`. Remotion codifica H.264/AAC e FFmpeg esegue il mux con faststart. ffprobe verifica dimensioni, fps, numero di fotogrammi e codec.

L'orchestratore verifica le impronte di timeline, sorgenti del progetto, lockfile npm, asset, bozza e PNG rispetto a `work/review.json`. Vale solo l'ultima bozza completa. Se qualcosa cambia ripeti la revisione. L'ID identifica la bozza, l'approvazione rimane una decisione dell'utente. Usa i comandi dell'orchestratore per esportare, perché i pulsanti di Studio e la CLI Remotion diretta non eseguono questi controlli.

## Analisi e dati

| Fase | File prodotti | Uso |
| --- | --- | --- |
| Inventario | `data/media_probe.json` | Metadati di clip, audio e reference tramite ffprobe |
| Preprocessing | `work/normalized/`, `data/normalized.json` | MP4 CFR, mapping degli originali e conteggio dei frame |
| Scene | `data/scenes.json`, eventualmente `work/scenes/` | Estremi locali delle scene rilevate su clip e reference |
| Parlato | `data/transcript.json` | Parole, lingua, confidenza e millisecondi locali per clip |
| Musica | `data/beats.json` | BPM, onset e beat in millisecondi |
| Assemblaggio | `data/analysis.json`, `data/timeline.json` | Parametri dell'analisi e montaggio con tempi globali |

`npm run analyze` coordina le fasi in [scripts/orchestrate.py](scripts/orchestrate.py). `npm run assemble -- --replace` rilegge gli intermedi dopo correzioni manuali, senza ricalcolare scene o trascrizione. **Rigenerare la timeline sostituisce le scelte editoriali**, inclusi titoli e modifiche ai tagli. L'opzione `--replace` salva la versione immediatamente precedente in `work/timeline.previous.json`. Per modifiche di solo montaggio lavora direttamente in `data/timeline.json`. Conserva gli intermedi e le clip normalizzate finché ti servono.

| Opzioni di `analyze` | Effetto |
| --- | --- |
| `--format 9:16` oppure `--format 16:9` | 1080×1920 o 1920×1080 a 24, 25, 30, 50 o 60 fps. Predefinito verticale a 30 fps |
| `--fit crop` oppure `--fit letterbox` | Ritaglio centrale o adattamento con bande. Il rilevamento scene esclude le bande aggiunte |
| `--trim-start 1.5 --trim-end 12` | Applica l'intervallo in secondi a ciascuna clip dopo l'eventuale rimozione dei silenzi |
| `--lut assets/luts/film.cube` | Applica una LUT 3D durante la normalizzazione |
| `--split-scenes` oppure `--no-scenes` | Salva anche segmenti e crea tagli in timeline, oppure disattiva il rilevamento. Senza flag vengono registrate solo le scene |
| `--flash-cuts` | Abilita il lampo sui tagli successivi alla prima clip |
| `--language auto`, `it` o `en` | Riconoscimento automatico per clip o lingua esplicita con timestamp per parola |
| `--model small` | Modello predefinito. Disponibili anche tiny, base, medium e large-v3. Evita i modelli solo `.en` per l'italiano |
| `--music assets/audio/brano.wav` oppure `--no-music` | Con una sola traccia la selezione è automatica. Con più tracce scegli quale usare. La musica parte al frame zero e non va in loop |
| `--no-transcript` | Salta la trascrizione. Le clip senza audio vengono già saltate |
| `--align whisperx`, `--remove-silence` | Attivano gli strumenti facoltativi descritti sotto |

### Regole della timeline

- Frame numerati da zero e intervalli con estremo finale escluso. Le clip sono consecutive. `startFrame` è globale, `trimBefore` è il punto di ingresso nella sorgente normalizzata. La durata totale deve coincidere con la somma delle durate e coprire almeno sei frame.
- `transition` accetta `cut` o `fade`. Il fade entra dal colore di fondo senza spostare l'audio. `flash` attiva [FlashCut](src/components/FlashCut.tsx). I tagli automatici usano gli stessi file normalizzati, evitando una seconda compressione in fase di montaggio.
- Il campo facoltativo `clips[].look` applica la correzione colore a una clip. `lighting` sceglie ombre fredde, luce blu o luce rossa e blu. `motion` può aggiungere un avvicinamento progressivo (`push`) o un impulso all'attacco (`pulse`). `impact` sceglie una separazione RGB (`rgb`) o un singolo fotogramma in negativo (`negative`). `matte` mantiene le bande nere sopra e sotto come frazione dell'altezza.
- Le caption seguono il formato Remotion `Caption` in millisecondi globali. `beatFrames` contiene le ancore musicali. Le parole che iniziano entro un frame da un beat usano il colore di accento. Se sposti una clip, riallinea anche parole e titoli.
- In `titles`, `word` usa [KineticWord](src/components/KineticWord.tsx) con ingresso sfocato, separazione cromatica breve e gradiente opzionale. `hero` usa [HeroLockup](src/components/HeroLockup.tsx) con parole secondarie `before` e `after`. Attiva `dark` sugli sfondi chiari.
- Per posizionare le caption, usa `style.caption.y` come frazione dell'altezza a partire dall'alto. `style.caption.size` e `titles[].size` per i titoli `hero` misurano il corpo del testo come frazione del lato corto. `titles[].align` dispone i titoli `hero` a sinistra, al centro o a destra con `left`, `center` o `right`.
- I font `.ttf` e `.otf` sono caricati esplicitamente tramite `@remotion/fonts`. La verifica degli asset controlla i glifi usati e blocca l'esportazione se manca un font necessario. Usa percorsi relativi alla root con `/` ed evita i caratteri riservati agli URL.
- `export` specifica H.264, AAC e CRF del finale. L'esempio descrive media dimostrativi assenti e si verifica con `npm run validate -- --example`, senza `--assets`.

## Installazione riproducibile su Windows

Usa Git, Python 3.10+ con pip (consigliato 3.11), Node.js con npm e npx, FFmpeg e ffprobe nel PATH. Il progetto è stato provato con Node 22.14.0. Per la CLI di ripristino delle skill usa Node 22.20 o successivo. La GPU non è necessaria.

```powershell
winget install --id Gyan.FFmpeg --exact --source winget --scope user
```

Riapri il terminale dopo l'installazione di WinGet. Dalla root di un nuovo checkout esegui i comandi seguenti.

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
npm ci
npx skills@1.11.0 install --frozen-lockfile
npm run smoke
npm test
```

Il launcher npm seleziona `.venv/Scripts/python.exe` su Windows e `.venv/bin/python` sugli altri sistemi. `npm run edit -- analyze --help` elenca le opzioni. Lo smoke test esegue import, `pip check`, controllo dei binari, validazione dell'esempio, typecheck e bundle temporaneo. I test usano media sintetici temporanei e verificano entrambe le proporzioni, i tempi, la LUT, le scene, il QC e il rifiuto di esportazioni non approvate. Non scaricano modelli vocali.

Su macOS e Linux, dopo aver installato Git, Node.js, FFmpeg, ffprobe e Python 3.11 con il gestore del sistema, crea l'ambiente così. Installa anche le librerie del browser richieste dalla tua distribuzione.

```bash
python3.11 -m venv .venv
./.venv/bin/python -m pip install -r requirements.txt
npm ci
npm run smoke
```

La skill [edit-video](.agents/skills/edit-video/SKILL.md) coordina il lavoro di Codex. [skills-lock.json](skills-lock.json) registra i riferimenti ufficiali per `remotion-best-practices`, `remotion-markup`, `remotion-captions`, `remotion-render` e `remotion-docs`. Le copie installate restano locali. Rivedi le istruzioni di terzi prima di applicarle. Evita chiavi nel codice, installazioni di elementi esterni non verificati e upload dei materiali.

### Moduli facoltativi

[requirements-optional.txt](requirements-optional.txt) è separato dalla base. Se necessario installa i pacchetti scelti nella stessa `.venv` con pip e riesegui `pip check` e lo smoke test. Per installarli entrambi usa `.\.venv\Scripts\python.exe -m pip install -r requirements-optional.txt`. WhisperX può richiedere dipendenze PyTorch e modelli aggiuntivi. Il flag integra l'allineamento forzato dopo faster-whisper. La diarizzazione richiede configurazione separata e accesso ai modelli previsti dal progetto ufficiale. Non è attiva nella base. La CLI auto-editor può anche essere disponibile sul PATH e si usa per il parlato prima della normalizzazione.

## Progetti ufficiali e licenze

| Progetto | Integrazione |
| --- | --- |
| [Remotion](https://github.com/remotion-dev/remotion) | React, TypeScript, composizione e rendering via npm |
| [Remotion Agent Skills](https://github.com/remotion-dev/skills) | Istruzioni locali versionate tramite lockfile |
| [Template TikTok](https://github.com/remotion-dev/template-tiktok) | Riferimento per sincronizzazione delle parole |
| [Template Prompt-to-Video](https://github.com/remotion-dev/template-prompt-to-video) | Riferimento per separare generazione della timeline e presentazione |
| [FFmpeg](https://github.com/FFmpeg/FFmpeg) | Binari di sistema per ispezione, normalizzazione, LUT, PNG e mux |
| [faster-whisper](https://github.com/SYSTRAN/faster-whisper) | Trascrizione locale con `word_timestamps=True` |
| [WhisperX](https://github.com/m-bain/whisperX) | Allineamento opzionale e riferimento per diarizzazione |
| [PySceneDetect](https://github.com/Breakthrough/PySceneDetect) | Rilevamento dei cambi scena |
| [librosa](https://github.com/librosa/librosa) | BPM, onset e griglia dei beat |
| [auto-editor](https://github.com/WyattBlue/auto-editor) | Rimozione opzionale dei silenzi |

**Licenza del progetto.** Il codice originale di Personal Video Editor è distribuito con la [licenza MIT](LICENSE). Le dipendenze, le skill di terzi e i materiali importati mantengono le proprie licenze.

**Licenza Remotion.** La [FAQ ufficiale](https://www.remotion.dev/docs/license/faq) prevede l'uso gratuito per persone fisiche, anche commerciale, e per team e organizzazioni fino a tre persone. Prima di un impiego aziendale verifica i [termini applicabili](https://www.remotion.dev/docs/license) e l'eventuale necessità di una [Company License](https://www.remotion.dev/license). Verifica separatamente le licenze di media, musica, LUT, modelli e font.

Git conserva orchestratore, template, schema, esempio, test, configurazione, documentazione e skill locale. Le cartelle personali sono preservate con `.gitkeep`. I file generati, gli ambienti, le cache, i modelli e gli asset restano esclusi. Controlla `git status --short --untracked-files=all` prima di qualsiasi commit.
