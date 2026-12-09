# Apex Rush — installazione PWA offline su iPhone

## Cosa è stato aggiunto

- `manifest.webmanifest`: nome, icone, colori e modalità standalone.
- `sw.js`: service worker che precarica HTML, CSS, JavaScript, immagini, font e audio locali.
- `icon-180.png`, `icon-192.png`, `icon-512.png`: icone per iOS e installazione PWA.
- Metadati Apple e registrazione automatica del service worker in `index.html`.

## Pubblicazione necessaria

Una PWA non si installa direttamente aprendo lo ZIP o un file HTML locale. Deve essere servita da un indirizzo HTTPS. Pubblica il contenuto della cartella `game2` su un hosting statico HTTPS (ad esempio GitHub Pages). Mantieni la struttura delle cartelle e dei file.

## Installazione su iPhone

1. Apri l'indirizzo HTTPS del gioco in Safari (non in una scheda interna di un'altra app).
2. Attendi che la pagina abbia caricato e che il service worker abbia terminato il precaricamento. Il pacchetto di risorse è di circa 26 MB.
3. Ricarica la pagina una volta mentre sei ancora online.
4. Tocca **Condividi** in Safari → **Aggiungi alla schermata Home** → **Aggiungi**.
5. Avvia Apex Rush dalla nuova icona. Dopo il primo precaricamento riuscito, le risorse locali sono disponibili offline.

## Note e limiti

- La prima apertura e il primo precaricamento richiedono Internet.
- Per aggiornare il gioco, aprilo online: il service worker aggiorna la cache quando viene pubblicata una nuova versione (`CACHE_NAME` in `sw.js`). Se pubblichi modifiche manuali al service worker, incrementa `apex-rush-v1`.
- I progressi continuano a usare `localStorage` del browser/PWA.
- Questa è una PWA installabile dalla schermata Home, non un file `.ipa` né un'app distribuita tramite App Store.
- Il comportamento offline effettivo va verificato sul dispositivo dopo il primo caricamento online. La cache include tutte le risorse locali del progetto; le funzionalità che richiedono servizi esterni, se aggiunte in futuro, non funzioneranno offline.
