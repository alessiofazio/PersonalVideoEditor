# Memoria di EditorVideo

Ultimo aggiornamento del progetto: 2026-12-20.

Leggi questa pagina all'inizio di una sessione. Prima di iniziare un montaggio, controlla il PC con la [verifica dell'ambiente](../README.md#verifica-dellambiente). Poi raccogli il [brief](BRIEF-MONTAGGIO.md) e segui la [skill edit-video](../.agents/skills/edit-video/SKILL.md).

## Controllo obbligatorio prima del lavoro video

1. Verifica le versioni realmente in uso sul PC. Controlla Git, Node.js, npm e npx, Python e pip nella `.venv`, FFmpeg e ffprobe, pacchetti Python e npm, skill locali e disponibilità di GPU e CUDA. `uv` e CUDA sono facoltativi per il flusso CPU. Verifica gli extra e i modelli solo quando servono al montaggio richiesto.
2. Se manca un prerequisito, segnala cosa manca. Ripristina in autonomia i pacchetti locali compatibili quando hai già l'autorizzazione, usando i file di dipendenze del progetto. Per installazioni di sistema, cambi di versione globali o permessi elevati, usa le autorizzazioni già concesse se coprono l'operazione. Altrimenti chiedi il permesso indicando componente, motivo e portata della modifica.
3. Riprova il comando che mancava e riesegui i controlli pertinenti dopo il ripristino. Usa `npm run smoke` quando cambia l'ambiente o quando ti serve verificare un nuovo checkout. Aggiorna lo stato operativo qui sotto solo con versioni e risultati effettivamente verificati.

## Preferenze da portare ai prossimi montaggi

- Usa il riferimento per capire ritmo, inquadrature, tipografia, luci e transizioni. Chiarisci con l'utente quali caratteristiche vuole riprendere. Un singolo lampo e le scritte animate possono essere insufficienti quando il riferimento si distingue per il trattamento delle immagini.
- Se il brief chiede un montaggio musicale, scegli il passaggio insieme all'utente o proponi quello più adatto. Metti i tagli principali sul beat, verifica le parole nella sorgente e sincronizza le scritte al cantato. Quando una parola rimane incerta, segnalala o lascia il tratto senza testo.
- Chiarisci quale audio deve rimanere. Se deve esserci solo il brano, rimuovi l'audio originale dalle clip e verifica la traccia dell'MP4. Mantieni i testi lontani da volti e punti importanti e verifica contrasto e margini con i font locali.
- Presenta la timeline prima della bozza. Prepara la bozza a metà risoluzione e sei PNG, poi verifica l'approvazione per l'export. Una revisione dei materiali o del montaggio richiede una nuova bozza e nuovi controlli. Chiedi come gestire il file precedente se l'utente vuole sostituirlo e non ha già dato indicazioni.

## Stato operativo

- Ambiente verificato su Windows con Git 2.44.0, Node.js 22.14.0, npm/npx 10.9.2, Python 3.11.9 e pip 26.3.1 in `.venv/`, FFmpeg e ffprobe 9.1 e Remotion 4.0.550. GPU Intel Graphics senza CUDA rilevata. faster-whisper 1.2.1 usa la CPU in int8. `uv`, WhisperX e auto-editor sono facoltativi.
- Il montaggio si legge da `data/timeline.json`. Le riprese, la musica, le trascrizioni, le timeline reali e gli output restano locali. Il repository contiene un esempio con percorsi dimostrativi.
- La timeline supporta caption a parola, titoli in corsivo, flash, correzione colore, luci blu o rosse e blu, avvicinamenti, separazione cromatica e un fotogramma in negativo. Per i campi consulta [README](../README.md) e [schema](../schemas/timeline.schema.json).
- Il codice originale è distribuito con [licenza MIT](../LICENSE). Per i commit del progetto usa l'indirizzo `noreply` fornito da GitHub e mantieni le informazioni personali fuori dai file versionati.
- Primo montaggio verificato: 16:9, 8,16 s a 25 fps, quattro accenti tipografici, tagli sincronizzati alla musica e solo il brano in uscita. Verificati bozza, sei PNG e finale H.264/AAC a 1080p. Formato, durata, musica ed effetti erano scelte di quel montaggio.

## Come mantenerla aggiornata

Quando chiudi un montaggio o modifichi una regola, aggiorna questa pagina nello stesso giro di lavoro. Rileggi le preferenze e sovrascrivi quelle che l'utente ha esplicitamente cambiato, poi aggiorna la data e lo stato operativo con quanto è stato verificato. Se il lavoro si interrompe, annota l'ostacolo e il punto da cui ripartire.

Conserva qui le decisioni riutilizzabili e lo stato del progetto. Per più dettagli su un singolo video usa un appunto locale ignorato da Git, per esempio `data/note-montaggio.md`. Osservazioni o scelte di un singolo edit diventano preferenze permanenti solo quando l'utente le indica come tali. Escludi nomi di file privati, testo di canzoni, transcript, dati personali, credenziali e percorsi assoluti. Il commit e il push della memoria seguono l'autorizzazione dell'utente per quella pubblicazione.
