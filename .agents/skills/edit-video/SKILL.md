---
name: edit-video
description: Monta o revisiona clip locali in EditorVideo, chiarisce il brief, allinea video, musica e scritte, prepara la timeline e la bozza con sei PNG di controllo ed esporta una versione approvata.
---

# Montaggio locale

Lavora dalla root del progetto. Leggi la [memoria](../../../docs/MEMORIA.md) ed esegui la [verifica dell'ambiente](../../../README.md#verifica-dellambiente) prima di analizzare o montare. Se trovi dipendenze mancanti, ripristinale secondo le autorizzazioni già concesse o chiedi il permesso per l'intervento necessario. Poi consulta il [brief](../../../docs/BRIEF-MONTAGGIO.md). Per i comandi e il formato della timeline consulta [README](../../../README.md).

1. Prima di un nuovo montaggio, chiedi insieme i punti del brief ancora aperti. Raccogli obiettivo, formato, durata, sorgenti, aspetti del riferimento da riprendere, gestione dell'audio, testi, font, intensità degli effetti e destinazione. Usa le risposte già date. Per una revisione chiarisci solo le nuove decisioni. Attendi prima di procedere con scelte editoriali che dipendono dalla risposta.
2. Usa `npm run probe` e verifica clip, orientamento, audio e durata. Usa `reference/` per l'analisi. Se servono intermedi, usa `npm run analyze` con formato, lingua e traccia del brief. Preserva una timeline esistente prima di usare `--replace`. Usa un modello multilingue per l'italiano.
3. Monta in `data/timeline.json` secondo lo [schema](../../../schemas/timeline.schema.json) e l'[esempio](../../../data/timeline.example.json). Aggiorna i tempi globali di parole e titoli dopo ogni spostamento o taglio. Usa i beat come punti di sincronizzazione quando il brief chiede un edit musicale. Confronta le scritte con l'audio originale del brano e segnala le parole dubbie. Se si deve sentire solo il brano, rimuovi l'audio delle riprese e controlla la traccia in uscita.
4. Metti in evidenza i tratti visivi concordati. Per effetti, font e caption consulta le skill Remotion locali. Verifica effetti, leggibilità, volumi, font e margini con `npm run validate -- --assets`. Se tocchi il codice esegui `npm run smoke` e `npm test`.
5. Presenta durata, formato, ritmo, audio, scritte ed effetti. Attendi la conferma della timeline prima di `npm run draft -- --confirm-timeline`. Ispeziona la bozza a metà risoluzione e tutti i sei PNG. Mostra bozza, PNG, eventuali anomalie e ID. Dopo una modifica, ripeti il controllo sulla nuova versione.
6. Esporta con `npm run final -- --approve ID` quando hai il via libera esplicito per la versione corrente e la bozza con i sei PNG ha passato i controlli. Verifica l'MP4 H.264/AAC e comunica il percorso in `output/final/`. Se l'utente approva direttamente il finale della revisione proposta, esegui comunque bozza e controlli prima di esportare.
7. Aggiorna la [memoria](../../../docs/MEMORIA.md) alla fine del lavoro. Registra le preferenze dichiarate come riutilizzabili, il risultato verificato e le eventuali attività aperte. Lascia i dettagli privati del singolo montaggio negli appunti locali ignorati da Git.

Mantieni media, font, LUT, transcript, output e credenziali fuori dal repository. Commit e push richiedono l'autorizzazione dell'utente per quella pubblicazione.
