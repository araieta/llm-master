# Architettura

Documento di progetto. Descrive come intendiamo strutturare memoria, campagne, modalità on/off-game, scheda personaggio e manuali. Dove una scelta è aperta è segnalato con **[APERTO]**, e l'elenco è in `DOMANDE_APERTE.md`.

## 1. Memoria

Il modello non ricorda nulla tra una chiamata e l'altra: a ogni turno riceve esattamente ciò che costruiamo noi. Se mandassimo l'intera cronologia, dopo molti turni supereremmo la finestra di contesto e il master dimenticherebbe i fatti importanti. Per questo la memoria è divisa in livelli, dal più stabile al più volatile.

| Livello | Contenuto | Dove sta | Chi lo scrive | Entra nel prompt |
|---------|-----------|----------|---------------|------------------|
| 1. Regole del master | Ruolo, imparzialità, formato, regole on/off-game | `SYSTEM` in `client.py` | noi | sempre |
| 2. Stato strutturato | Scheda personaggio, PF, inventario, oro, posizione | `players/<id>.json` | **solo skill Python** | sempre, in forma compatta |
| 3. Cronaca della campagna | Riassunto progressivo della storia | `campaign.json` (campo `summary`) | modello, su richiesta del codice | sempre |
| 4. Fatti chiave | PNG, luoghi, missioni, promesse, segreti | `campaign.json` (campo `facts`) | modello tramite skill, validate dal codice | sempre se brevi, altrimenti su richiesta |
| 5. Cronologia recente | Ultimi N messaggi | `history.jsonl` | codice | sempre (finestra scorrevole) |
| 6. Manuali | Regole, mostri, incantesimi | `manuals.db` | importazione | solo su richiesta, via `search_rules` |

### Costruzione del prompt a ogni turno

```
[1. regole del master]
[2. stato dei giocatori]
[3. cronaca]  [4. fatti chiave]
[5. ultimi N messaggi]
[messaggio del giocatore, con marcatura on/off-game]
```

### Riassunto progressivo

Quando la cronologia supera una soglia (messaggi o token stimati), il codice:
1. prende i messaggi più vecchi, fuori dalla finestra recente;
2. chiede al modello di aggiornare `summary` con quei fatti;
3. li marca come riassunti, senza cancellarli: `history.jsonl` resta il registro completo.

Il riassunto non deve mai contenere numeri di stato (PF, oro): quelli vivono solo nel livello 2.

## 2. Campagne e giocatori

Oggi ogni campagna è un solo file `campaigns/<nome>.json` con la cronologia. Passiamo a una cartella per campagna:

```
campaigns/
  <slug>/
    campaign.json     nome, creata il, fase, summary, facts, impostazioni
    history.jsonl     un messaggio per riga, append-only
    players/
      <id>.json       scheda e stato di un personaggio
```

- **`history.jsonl` append-only**: si aggiunge una riga per messaggio, senza riscrivere il file. Più robusto e più veloce di salvare tutto il JSON a ogni turno.
- **`campaign.json`**: campo `phase` con valori `creazione` o `gioco`. Una campagna nuova parte in `creazione` finché esiste almeno un personaggio completo.
- **Giocatori**: nella Fase 1 un giocatore per campagna è il caso normale, ma la struttura a cartella `players/` accetta già più personaggi, per non rifare tutto nella Fase 3.
- **Migrazione**: i vecchi file `campaigns/<nome>.json` vanno convertiti alla nuova struttura al primo avvio, senza perdere la cronologia.
- **Nomi**: restano ripuliti per formare il nome della cartella (niente uscita dalla cartella `campaigns/`).

Comandi previsti all'avvio: elenca campagne, nuova campagna, continua, aggiungi giocatore.

## 3. On-game e off-game

Il problema: il giocatore a volte parla **come personaggio** ("Chiedo all'oste dove dormire") e a volte **come persona** ("Aspetta, come funziona il vantaggio?"). Se il master li confonde, narra risposte in-world a domande di regole, oppure tratta una battuta fuori gioco come un'azione.

**Decisione di principio: lo decide il codice, non il modello.** Un modello che indovina la modalità sbaglia ogni tanto; un prefisso esplicito no.

- Modalità **on-game** (predefinita): ciò che il giocatore scrive è un'azione o una battuta del personaggio. Il master narra, fa tirare i dadi, avanza il tempo della storia.
- Modalità **off-game**: ciò che il giocatore scrive è una domanda o una richiesta fuori dalla finzione. Il master risponde in modo diretto, come un arbitro, senza narrare e senza far avanzare il tempo.

### Come si passa da una all'altra

- Comando `/off` e `/on` per cambiare modalità stabilmente.
- Prefisso `((testo))` o `// testo` per un singolo messaggio off-game senza cambiare modalità. **[APERTO]** quale sintassi preferisci.

### Come lo sa il modello

Il codice antepone a ogni messaggio del giocatore un marcatore, per esempio `[ON-GAME]` o `[OFF-GAME]`, e il prompt di sistema spiega le due regole. I messaggi in cronologia conservano il campo `mode`.

### Effetti pratici

- I messaggi off-game **non** entrano nel riassunto della storia (non è accaduto nella finzione), tranne le decisioni che cambiano le regole del tavolo (es. "usiamo la regola X"), che vanno nei `facts`.
- La **creazione del personaggio** è off-game per natura: la campagna in fase `creazione` forza la modalità off-game.
- Le skill di tiro funzionano in entrambe le modalità, ma un tiro off-game (es. "tira una prova di prova") non modifica lo stato.

## 4. Scheda personaggio

Un file per personaggio: `players/<id>.json`. D&D 5e semplificato.

```json
{
  "id": "aria",
  "nome": "Aria",
  "razza": "Elfo",
  "classe": "Ladro",
  "livello": 1,
  "xp": 0,
  "caratteristiche": {"FOR": 8, "DES": 16, "COS": 12, "INT": 13, "SAG": 10, "CAR": 14},
  "pf": {"attuali": 9, "massimi": 9},
  "ca": 14,
  "competenze": ["furtività", "percezione", "scassinare"],
  "inventario": [{"nome": "Pugnale", "quantita": 2}],
  "oro": 15,
  "storia": "…",
  "registro": [{"turno": 12, "evento": "ferita", "dettaglio": "-3 PF"}]
}
```

- **I modificatori non si salvano**: si calcolano dalle caratteristiche (`(valore - 10) // 2`). Una sola fonte di verità.
- **Bonus di competenza**: dipende dal livello, calcolato.
- **`registro`**: ogni modifica fatta da una skill lascia una riga. Serve per capire cosa è successo e per annullare errori.

### Creazione assistita (funzionalità 1)

Fase `creazione`, sempre off-game. Il flusso è una conversazione guidata, con il codice come autorità sulle regole:

1. Il master chiede come si immagina il personaggio (concetto, tono).
2. Propone razza e classe adatte, spiegando brevemente perché (consulta i manuali, vedi sez. 5).
3. Caratteristiche: metodo scelto dal giocatore (tiro automatico 4d6 scartando il più basso, array standard, o distribuzione a punti). Il **tiro lo fa il codice**.
4. Il codice calcola PF, CA e competenze dalla classe.
5. Il master aiuta con equipaggiamento, nome e storia.
6. Il giocatore conferma: la scheda viene scritta e la campagna passa a `gioco`.

Il modello **suggerisce**, il codice **valida**: se il modello propone un valore illegale (es. FOR 22 al livello 1), la skill di creazione lo rifiuta e il modello deve riproporre.

### Avanzamento

Tutte le modifiche passano da skill, mai dal testo del modello:

| Skill | Effetto |
|-------|---------|
| `apply_damage(n)` / `heal(n)` | PF, con limiti 0 e massimo |
| `add_item` / `remove_item` | Inventario |
| `spend_gold` / `add_gold` | Oro, mai sotto zero |
| `award_xp(n)` | XP, segnala se si raggiunge il livello |
| `level_up(scelte)` | Livello, PF, competenze; flusso off-game guidato |

Il livello si guadagna con XP o a discrezione del master (milestone). **[APERTO]** quale dei due.

### Come entra nel prompt

Ogni turno il codice inietta una versione compatta della scheda (nome, classe, livello, PF, CA, modificatori, competenze, inventario, oro). Una scheda di decine di righe non pesa sul contesto, e il master smette di inventare i modificatori: `ability_check(skill="furtività", dc=15)` li ricava dalla scheda.

## 5. Manuali

Il modello consulta i manuali su richiesta con la skill `search_rules`. Non vanno mai interi nel prompt.

1. **Importazione** (script una tantum): PDF in testo, suddiviso per titolo e sezione, non a lunghezza fissa. Ogni blocco ha: fonte (manuale, pagina), percorso di titoli, testo.
2. **Archivio**: SQLite con FTS5 (libreria standard), un file `manuals.db`, ignorato da git.
3. **Skill `search_rules(query)`**: restituisce i 3-5 blocchi migliori con titolo e fonte.
4. **Uso**: il master la chiama per regole, mostri, incantesimi, oggetti. Nella creazione del personaggio serve per suggerire razze e classi.

Perché parole chiave e non embedding: le query sui manuali sono termini precisi, e non sappiamo se Ollama Cloud offra embedding. Si possono aggiungere dopo cambiando solo l'archivio, non la skill.

Limiti noti: la ricerca per parole chiave non unisce singolare e plurale in italiano; i PDF a due colonne o con tabelle si convertono male. **[APERTO]** lingua e formato dei manuali.

## 6. Moduli previsti

| File | Responsabilità |
|------|----------------|
| `client.py` | Chiamata al modello, ciclo dei turni, costruzione del prompt |
| `skills.py` | Dadi e prove (esiste) |
| `campaigns.py` | Cartelle di campagna, history, migrazione (esiste, da riscrivere) |
| `character.py` | Scheda, calcoli, skill di stato, creazione |
| `memory.py` | Riassunto progressivo, fatti chiave, finestra recente |
| `manuals.py` | Importazione e ricerca (`search_rules`) |
| `modes.py` | Comandi `/on`, `/off`, marcatura dei messaggi (può restare in `client.py` se resta piccolo) |

Si crea un file solo quando serve davvero: `modes.py` in particolare probabilmente non nasce.
