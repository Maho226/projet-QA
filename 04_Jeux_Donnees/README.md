# Jeux de données fictifs

**Toutes les données sont fictives** (hypothèse H10) : elles sont générées par `generer_donnees.py` avec une graine fixe. Les noms sont des combinaisons aléatoires de prénoms et de noms courants ; toute ressemblance avec une personne réelle est fortuite. Les antécédents et observations médicaux sont préfixés `[FICTIF]`.

```bash
python 04_Jeux_Donnees/generer_donnees.py --exporter
```

La commande recrée `sigh.db` et exporte les tables dans `04_Jeux_Donnees/csv/`. Les dates sont calculées à partir du jour de génération (J), pour disposer de rendez-vous passés, du jour et futurs.

## Volumes

| Données | Volume | Cas particuliers prévus pour les tests |
|---|---|---|
| Spécialités | 5 | Cardiologie, Chirurgie générale, Gynécologie-obstétrique, Médecine générale, Pédiatrie |
| Services hospitaliers | 6 | Référentiel des affectations |
| Médecins | 10 | Médecin n° 10 **suspendu** |
| Patients | 30 | Patients n° 29 et 30 **archivés** ; adresse électronique absente pour un patient sur trois |
| Rendez-vous | 20 | 8 effectués (consultations passées) ; 4 le jour J dont 1 **annulé** (n° 12) ; 2 créneaux consécutifs du médecin n° 1 à J+1 (n° 13 : 10 h 00–10 h 30, n° 14 : 10 h 30–11 h 00) servant de référence aux **tests de chevauchement** ; 1 rendez-vous futur annulé |
| Dossiers médicaux | 10 | Patients n° 1 à 10, avec 8 observations |
| Hospitalisations | 10 | 4 **en cours** (dont patient n° 3), 6 terminées |
| Comptes utilisateurs | 6 | 4 profils + un second médecin + un compte réservé au verrouillage |

## Comptes de démonstration

Mots de passe de démonstration, conformes à la politique RG-AUT-04, sans aucun usage en dehors de l'environnement de test.

| Identifiant | Mot de passe | Profil | Remarque |
|---|---|---|---|
| `admin` | `Admin2026demo` | Administrateur | |
| `dr.diallo` | `Medecin2026demo` | Médecin | Médecin n° 1 (Médecine générale) |
| `dr.sarr` | `Medecin2026demo` | Médecin | Médecin n° 2 (Cardiologie) : patients différents de dr.diallo |
| `accueil` | `Accueil2026demo` | Agent d'accueil | |
| `responsable` | `Respons2026demo` | Responsable hospitalier | |
| `accueil.verrou` | `Verrou2026demo` | Agent d'accueil | Réservé aux tests de verrouillage |

## Boîte d'envoi simulée

La réinitialisation du mot de passe dépose le jeton dans une boîte d'envoi simulée (hypothèse H07), lisible uniquement depuis le poste du serveur :

```bash
python -m app.boite_envoi accueil
```
