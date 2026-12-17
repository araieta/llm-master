# Roadmap

Obiettivo: un Dungeon Master LLM (Ollama Cloud) che gioca a D&D 5e in italiano, imparziale, con tiri di dado gestiti dal codice e partite persistenti.

## Principi

- **Il codice è la fonte di verità, il modello narra.** Dadi, PF, inventario e avanzamento li gestisce Python tramite skill. Il modello non scrive mai numeri di stato.
- **Il modello non dà ragione a priori.** Arbitro imparziale: l'esito dipende da regole, tiri e difficoltà.
- **Poche dipendenze.** Libreria standard dove basta (`urllib`, `sqlite3`, `json`).
- **Ogni logica non banale ha un self-check** nel blocco `__main__` del suo file.

## Stato attuale

Fatto:
- `src/client.py`: chat in streaming con Ollama Cloud, token da `.env`, prompt di sistema da Dungeon Master imparziale.
- `src/skills.py`: `roll_dice`, `ability_check`, con schema dei tool per il modello.
- `src/campaigns.py`: salvataggio di più campagne in `campaigns/<nome>.json`.

Da verificare: il modello `deepseek-v4.1-flash` chiama davvero i tool? (provato a mano: sembra funzionare)

## Fase 1: master LLM completamente funzionale (corrente)

Quattro funzionalità richieste. Ordine di sviluppo consigliato, perché ciascun passo si appoggia al precedente.

| # | Passo | Funzionalità | Dettagli in |
|---|-------|--------------|-------------|
| 1.1 | Nuova struttura di campagne e giocatori | 3. Creare campagne e giocatori | ARCHITETTURA.md, sez. 2 |
| 1.2 | Modalità on-game / off-game | 4. Distinguere off-game e on-game | ARCHITETTURA.md, sez. 3 |
| 1.3 | Scheda personaggio + creazione assistita | 1. Aiutare e suggerire nella creazione | ARCHITETTURA.md, sez. 4 |
| 1.4 | Memoria a livelli e riassunto | (trasversale) | ARCHITETTURA.md, sez. 1 |
| 1.5 | Consultazione dei manuali | 2. Consultare i manuali | ARCHITETTURA.md, sez. 5 |

Un passo è finito quando: ha un self-check che passa, è stato provato in una partita vera, e la sezione di architettura corrispondente è aggiornata.

## Fasi successive (non iniziare prima di aver chiuso la Fase 1)

- **Fase 2: regole di gioco nel codice.** Combattimento a turni (iniziativa, tiro per colpire contro la CA, danni), riposi, condizioni.
- **Fase 3: più giocatori nella stessa campagna.** Ordine dei turni, un master per tavolo.
- **Fase 4: contenuti.** Incantesimi e slot, bestiario con statistiche dai manuali, ambientazioni pubblicate.
- **Fase 5: interfaccia.** Fuori dal terminale (web o Discord).

## Tabella di marcia della Fase 1

- [ ] 1.1 `campaigns/<slug>/` con `campaign.json`, `players/`, `history.jsonl`; migrazione dei vecchi salvataggi
- [ ] 1.2 Comandi `/off` e `/on`, marcatura dei messaggi, regole nel prompt
- [ ] 1.3 Modulo `character.py`, skill di stato, flusso di creazione guidata
- [ ] 1.4 Riassunto progressivo e iniezione dello stato a ogni turno
- [ ] 1.5 Script di importazione dei manuali, indice SQLite FTS5, skill `search_rules`
