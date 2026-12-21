// Essai de la couche service sans ecran : node essai.mjs
import { API } from './src/config.js';
import { predire } from './src/service.js';
const cas = { product: 'Laptop', country: 'France', quantity: 2, month: 11, dayofweek: 2 };
async function essayer(nom, api, commande, delaiMs) {
  const debut = Date.now();
  try {
    const p = await predire(api, commande, delaiMs);
    console.log(`${nom} -> prix=${p.prix} version=${p.version_modele} ref=${p.id_requete}`);
  } catch (e) {
    console.log(`${nom} -> message affiche : "${e.message}"`);
  }
  console.log(`      (${Date.now() - debut} ms)`);
}
await essayer('1. cas du cours Laptop   ', API, cas);
await essayer('2. quantite = -5         ', API, { ...cas, quantity: -5 });
await essayer('3. mauvaise cle          ', { ...API, cle: 'cle-perdue' }, cas);
await essayer('4. API arretee           ', { ...API, url: 'http://localhost:8999' }, cas);
await essayer('5. API muette (3 s)      ', { ...API, url: 'http://localhost:8998' }, cas, 3000);
