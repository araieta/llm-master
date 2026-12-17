# Domande aperte

Decisioni da prendere prima o durante la Fase 1. Ogni voce indica quale passo blocca.

## Blocca 1.2 (on-game / off-game)

1. **Sintassi off-game**: `((testo))`, `// testo`, o solo i comandi `/off` e `/on`?
   *Proposta*: tutte e tre, con `/on` come predefinito.

## Blocca 1.3 (scheda personaggio)

2. **Metodo di creazione delle caratteristiche**: tiro automatico (4d6 scartando il più basso), array standard, distribuzione a punti, o scelta del giocatore?
   *Proposta*: tutte e tre, scelte dal giocatore all'inizio.
3. **Profondità delle regole**: nucleo (caratteristiche, PF, CA, competenze, inventario), oppure anche incantesimi, slot e privilegi di classe?
   *Proposta*: solo il nucleo nella Fase 1; incantesimi e privilegi nella Fase 4.
4. **Avanzamento di livello**: a XP o a milestone decisa dal master?
   *Proposta*: XP, perché il codice può verificarli; milestone come opzione.
5. **Classi e razze disponibili** all'inizio: tutte quelle del manuale base, o un sottoinsieme (per esempio 4 classi e 4 razze) per partire?
   *Proposta*: sottoinsieme, per avere dati completi e controllati.

## Blocca 1.5 (manuali)

6. **Formato e lingua dei manuali**: PDF, epub o testo? Italiano o inglese?
7. **Quanti sono e quanto sono grandi**, indicativamente?
8. **Solo regole, o anche un'ambientazione pubblicata?** L'ambientazione si legge come testo narrativo e si divide in modo diverso dalle regole.
9. **Diritti**: i manuali sono tuoi e restano locali. Non vanno committati. `manuals.db` va nel `.gitignore`.

## Blocca 1.1 (campagne)

10. **Giocatori per campagna**: nella Fase 1 uno solo, con struttura già pronta per più. Va bene?
11. **Migrazione**: le campagne già create vanno convertite alla nuova struttura. Ne esistono di importanti da non perdere?

## Verifiche tecniche

12. **Tool su Ollama Cloud**: `deepseek-v4.1-flash` chiama le skill in modo affidabile, anche con 5-6 skill disponibili? Va misurato quando aumentano.
13. **Costi e limiti** dell'account Ollama Cloud: quanti messaggi al giorno? Il riassunto progressivo aggiunge chiamate.
14. **Affidabilità dell'imparzialità**: un modello piccolo cede se il giocatore insiste. Servono prove con giocatori che spingono: se cede, spostare più regole nel codice (per esempio il codice rifiuta le azioni non consentite dalla scheda).
