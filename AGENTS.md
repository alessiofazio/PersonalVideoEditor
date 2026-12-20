# Personal Video Editor

- Lavora dalla root. Usa i comandi npm, che richiamano Python in `.venv/`. Verifica `git status --short` prima e dopo le modifiche. Niente commit o push senza autorizzazione esplicita.
- Leggi la [memoria del progetto](docs/MEMORIA.md) all'inizio della sessione e aggiornala alla fine quando cambiano preferenze, regole o stato verificato.
- Prima di qualunque montaggio, esegui la [verifica dell'ambiente](README.md#verifica-dellambiente). Ripristina in autonomia le dipendenze locali già autorizzate. Per installazioni di sistema o permessi elevati, chiedi il permesso solo se l'autorizzazione esistente non copre l'operazione. Ricontrolla l'ambiente dopo ogni intervento.
- Prima di un nuovo montaggio usa le [domande del brief](docs/BRIEF-MONTAGGIO.md). Chiedi insieme i punti pertinenti ancora aperti. Se il brief è completo, riepilogalo e riusa le risposte già date.
- Per il montaggio segui [edit-video](.agents/skills/edit-video/SKILL.md). Per Remotion consulta le skill locali `remotion-best-practices`, `remotion-markup`, `remotion-captions`, `remotion-render` e `remotion-docs`. Ripristinale dal lockfile se mancano.
- Mantieni font, media, LUT, modelli, credenziali e output fuori da Git. Usa percorsi relativi alla root con slash. Proteggi gli originali e le modifiche editoriali. Evita sorgenti esterni copiati e template clonati.
- Scrivi il montaggio in `data/timeline.json`. Allinea schema, tipi, esempio e test quando cambia il contratto. Remotion legge soltanto la timeline e gli asset che dichiara. Usa animazioni a frame, font locali espliciti e modelli multilingue per l'italiano.
- Prima della bozza presenta la timeline e attendi conferma. Prima del finale mostra la bozza a metà risoluzione e tutti i sei PNG, poi attendi l'approvazione esplicita della versione corrente. Usa esclusivamente il comando finale dell'orchestratore. Se cambia il montaggio ripeti il controllo.
- Per modifiche al codice esegui `npm run smoke` e `npm test`. Per montaggi reali usa anche `npm run validate -- --assets`. Segnala errori di sincronizzazione, font mancanti o file non verificati.
