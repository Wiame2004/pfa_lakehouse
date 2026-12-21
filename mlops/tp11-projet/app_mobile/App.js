// Ecran unique : formulaire -> bouton -> resultat. Quatre etats : saisie, attente, resultat, erreur.
import React, { useState } from 'react';
import { ActivityIndicator, Button, StyleSheet, Text, TextInput, View } from 'react-native';
import { API } from './src/config';
import { predire } from './src/service';

const PRODUITS = ['Headphones', 'Keyboard', 'Laptop', 'Monitor', 'Mouse', 'Printer', 'Smartphone', 'Tablet'];

export default function App() {
  const [produit, setProduit] = useState('Laptop');
  const [pays, setPays] = useState('France');
  const [quantite, setQuantite] = useState('2');
  const [mois, setMois] = useState('11');
  const [jour, setJour] = useState('2');
  const [etat, setEtat] = useState('saisie');   // saisie | attente | resultat | erreur
  const [resultat, setResultat] = useState(null);
  const [message, setMessage] = useState('');

  async function calculer() {
    setEtat('attente');                          // bouton grise : pas de double envoi
    try {
      const p = await predire(API, {
        product: produit, country: pays, quantity: Number(quantite), month: Number(mois), dayofweek: Number(jour),
      });
      setResultat(p);
      setEtat('resultat');
    } catch (e) {
      setMessage(e.message);
      setEtat('erreur');
    }
  }

  return (
    <View style={s.page}>
      <Text style={s.titre}>Prix conseille</Text>
      <Text>Produit ({PRODUITS.join(', ')})</Text>
      <TextInput style={s.champ} value={produit} onChangeText={setProduit} />
      <Text>Pays</Text>
      <TextInput style={s.champ} value={pays} onChangeText={setPays} />
      <Text>Quantite</Text>
      <TextInput style={s.champ} value={quantite} onChangeText={setQuantite} keyboardType="numeric" />
      <Text>Mois (1-12)</Text>
      <TextInput style={s.champ} value={mois} onChangeText={setMois} keyboardType="numeric" />
      <Text>Jour (0 = lundi)</Text>
      <TextInput style={s.champ} value={jour} onChangeText={setJour} keyboardType="numeric" />
      <Button title="Calculer le prix" onPress={calculer} disabled={etat === 'attente'} />
      {etat === 'attente' && <ActivityIndicator style={{ marginTop: 16 }} />}
      {etat === 'resultat' && (
        <Text style={s.ok}>Prix : {resultat.prix} EUR{'\n'}modele {resultat.version_modele} - ref {resultat.id_requete}</Text>
      )}
      {etat === 'erreur' && <Text style={s.ko}>{message}</Text>}
    </View>
  );
}

const s = StyleSheet.create({
  page: { flex: 1, padding: 24, paddingTop: 48 },
  titre: { fontSize: 24, fontWeight: 'bold', marginBottom: 12 },
  champ: { borderWidth: 1, borderColor: '#999', padding: 8, marginBottom: 8, borderRadius: 4 },
  ok: { marginTop: 16, fontSize: 18, color: '#0a6b2d' },
  ko: { marginTop: 16, fontSize: 16, color: '#b00020' },
});
