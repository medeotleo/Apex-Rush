/* Scuderie di Apex Rush: nomi ispirati alla locandina F1 2026 (ogni auto prende il nome della scuderia con la livrea dell'immagine). Una voce = una auto in griglia.
   Qui si modificano nomi, numeri, colori, statistiche (1-10) e prezzi.
   L'immagine dell'auto è il file assets/cars/<key>.png (vedi assets/cars/README.md): sostituiscilo con una tua immagine.
   Se il file non c'è, l'auto viene disegnata da codice usando body, accent, helmet, pattern e shape.
     name   nome completo          short  nome breve (classifica in gara)      num  numero
     body / accent / helmet  colori (anche per classifiche e schede del Garage)
     img    (facoltativo) percorso di un'immagine diversa da assets/cars/<key>.png
     show / side3d / prof / spin   (facoltativi, solo giostra 3D della Home) show: livrea vista dall'alto (220 x 82) · side3d: i due fianchi (110 x 48) · prof: 'classic' = vecchia forma generica
                          dell'immagine dell'auto invece della forma SF-26 condivisa · spin: 'always' = gira sempre a 360 gradi
     Nella giostra 3D tutte le auto hanno la forma SF-26; i colori vengono da show e side3d. Senza queste immagini si usano body, accent, helmet e pattern.
     pattern (solo auto disegnata da codice): chevron | chevron2 | split | stripe | stripe2 | sides | bands | nose | checker | dots | wing
     shape   (solo auto disegnata da codice): 0.9 = pance sottili, 1 = normali, 1.12 = larghe
     spd / acc / grip  velocità, accelerazione, tenuta
   Le statistiche sono bilanciate (somma 18-20) cosi' ogni auto ha un carattere diverso. */
window.APEX_TEAMS = [
  { key: 'aurora',   name: 'Aston Martin Aramco', short: 'ASTON M.',   num: 7,  body: '#0c7a63', accent: '#f3d34a', helmet: '#f3d34a', pattern: 'chevron',  shape: 1.0,  show: 'assets/cars/aurora_3d.png', side3d: 'assets/cars/aurora_side.png',  spd: 6, acc: 6, grip: 6 },
  { key: 'vortex',   name: 'Audi Revolut F1 Team', short: 'AUDI',   num: 21, body: '#7d838c', accent: '#e5322d', helmet: '#e5322d', pattern: 'split',    shape: 0.92, show: 'assets/cars/vortex_3d.png', side3d: 'assets/cars/vortex_side.png',  spd: 5, acc: 7, grip: 6 },
  { key: 'solaris',  name: 'Atlassian Williams F1 Team', short: 'WILLIAMS',  num: 33, body: '#1f4fd8', accent: '#ffffff', helmet: '#ffffff', pattern: 'stripe',   shape: 1.0,  show: 'assets/cars/solaris_3d.png', side3d: 'assets/cars/solaris_side.png',  spd: 7, acc: 5, grip: 6 },
  { key: 'titan',    name: 'BWT Alpine F1 Team', short: 'ALPINE',    num: 48, body: '#2a8fe8', accent: '#ff7fc0', helmet: '#ff7fc0', pattern: 'sides',    shape: 1.12, show: 'assets/cars/titan_3d.png', side3d: 'assets/cars/titan_side.png',  spd: 8, acc: 4, grip: 6 },
  { key: 'cobalt',   name: 'McLaren Mastercard F1 Team', short: 'MCLAREN',   num: 12, body: '#ff8000', accent: '#1b1d22', helmet: '#1b1d22', pattern: 'bands',    shape: 0.95, show: 'assets/cars/cobalt_3d.png', side3d: 'assets/cars/cobalt_side.png',  spd: 6, acc: 5, grip: 8 },
  { key: 'ember',    name: 'Mercedes AMG Petronas F1 Team', short: 'MERCEDES',    num: 66, body: '#33c7b3', accent: '#1b1d22', helmet: '#1b1d22', pattern: 'nose',     shape: 1.05, show: 'assets/cars/ember_3d.png', side3d: 'assets/cars/ember_side.png',  spd: 5, acc: 8, grip: 6 },
  { key: 'zephyr',   name: 'Oracle Red Bull Racing F1 Team', short: 'RB RACING',   num: 9,  body: '#f2f4fa', accent: '#1c2e8a', helmet: '#e8262b', pattern: 'checker',  shape: 0.9,  show: 'assets/cars/zephyr_3d.png', side3d: 'assets/cars/zephyr_side.png',  spd: 7, acc: 6, grip: 6 },
  { key: 'mistral',  name: 'Scuderia Ferrari HP', short: 'FERRARI',  num: 58, body: '#d6241f', accent: '#ffffff', helmet: '#ffffff', pattern: 'dots',     shape: 1.0,  show: 'assets/cars/mistral_3d.png', side3d: 'assets/cars/mistral_side.png', prof: 'sf26', spin: 'always',  spd: 5, acc: 6, grip: 8 },
  { key: 'obsidian', name: 'TGR Haas F1 Team', short: 'HAAS', num: 91, body: '#f2f2f2', accent: '#e5242b', helmet: '#e5242b', pattern: 'stripe2',  shape: 1.08, show: 'assets/cars/obsidian_3d.png', side3d: 'assets/cars/obsidian_side.png',  spd: 7, acc: 6, grip: 7 },
  { key: 'falcon',   name: 'Oracle Red Bull F1 Team', short: 'RED BULL',   num: 4,  body: '#1b2a6b', accent: '#e8262b', helmet: '#ffcc1a', pattern: 'wing',     shape: 0.94, show: 'assets/cars/falcon_3d.png', side3d: 'assets/cars/falcon_side.png',  spd: 8, acc: 5, grip: 7 },
  { key: 'orion',    name: 'Cadillac F1 Team', short: 'CADILLAC',    num: 27, body: '#202228', accent: '#d9dce2', helmet: '#d9dce2', pattern: 'chevron2', shape: 1.1,  show: 'assets/cars/orion_3d.png', side3d: 'assets/cars/orion_side.png',  spd: 7, acc: 7, grip: 6 }
];
