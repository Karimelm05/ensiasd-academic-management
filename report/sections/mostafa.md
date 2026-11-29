# Mostafa — validation, conflits et analytique

> Sections du rapport v2. Le projet original est celui de l'équipe **G1**
> (tag `v1-g1-original`). Sauf mention contraire, les numéros de ligne
> « avant » renvoient au fichier d'origine ; les numéros « après » renvoient
> à la version corrigée de la branche correspondante.

## 1. Validation des entrées

### 1.1 Le problème

Les contrôleurs d'administration vérifiaient seulement la **présence** d'une
clé dans le JSON (`'name' not in data`, `if not data.get('email')`). Rien ne
vérifiait :

- le format d'un email (`create_professor` acceptait `email = "x"`) ;
- qu'une capacité de salle était un entier strictement positif ;
- qu'une session académique avait `start_date < end_date` ;
- qu'un `major_id` ou un `professor_type_id` était un identifiant valide.

Une mauvaise valeur atteignait donc la base, ou provoquait une erreur 500 peu
lisible au lieu d'une erreur 400 explicite.

### 1.2 La solution : `backend/app/utils/validators.py`

Un nouveau module rassemble des fonctions **pures**, testables sans Flask ni
base de données :

| Fonction | Règle | Valeur retournée |
|---|---|---|
| `validate_email(value)` | chaîne non vide, format `local@domaine.tld` | email nettoyé (minuscules) |
| `validate_positive_int(value, field)` | entier > 0 ; refuse les booléens, les flottants non entiers et `"abc"` | entier validé |
| `validate_date_range(start, end)` | dates valides et `start < end` | couple de `date` |
| `validate_required(data, fields)` | champs présents, non `None`, non vides | le dictionnaire validé |

Chaque fonction lève `ValidationError(ValueError)` avec un message lisible.
`register_error_handlers(app)` enregistre un gestionnaire global qui renvoie
`{"error": "..."}` avec le code **400**. Le format reste celui attendu par
`frontend/lib/api.ts` (`data.error || data.message`), donc aucun changement
côté frontend n'a été nécessaire.

### 1.3 Branchement dans les contrôleurs

Les quatre contrôleurs concernés appellent les validateurs sur le `create_*`
**et** sur le `update_*` :

| Fichier | Création (ligne d'origine) | Mise à jour (ligne d'origine) | Ce qui est validé |
|---|---|---|---|
| `controllers/admin/student_controller.py` | 180 | 667 | email (si fourni), `major_id` entier |
| `controllers/admin/professor_controller.py` | 74 | 269 | email obligatoire + format, `professor_type_id` |
| `controllers/admin/classroom_controller.py` | 6 | 89 | `name` non vide, `capacity` entier > 0 |
| `controllers/admin/academic_session_controller.py` | 7 | 139 | `start_date < end_date` |

Le point délicat est l'ordre des `except` : chaque fonction est enveloppée dans
un `try/except Exception` qui renvoyait 500. Un `ValidationError` aurait donc été
avalé. La correction ajoute, **avant** le `except Exception` :

```python
except ValidationError as e:
    db.session.rollback()
    return jsonify({'error': str(e)}), 400
```

### 1.4 Tests

`backend/tests/test_validators.py` contient 10 tests (et 19 sous-tests) :

- emails valides et invalides ;
- `capacity = 0`, `capacity = "abc"`, booléens, flottants non entiers ;
- `start_date` après `end_date` ;
- champs requis manquants ou vides ;
- le gestionnaire d'erreur renvoie bien 400.

Un test vérifie que le gestionnaire d'erreurs renvoie bien **400** avec un
message clair. Les tests d'API complets (professeur invalide → 400, professeur
valide → 201) restent à compléter avec la fixture `auth_headers` de T01 ; la
version actuelle couvre déjà les fonctions pures et le gestionnaire d'erreurs.
Les tests utilisent SQLite en mémoire et ne nécessitent pas MySQL.

**Bilan :** les données invalides sont rejetées à la frontière de l'API, avec
un message exploitable, au lieu d'atteindre la base ou de produire un 500.

## 2. Résolution des conflits

Le contrôleur `backend/app/controllers/admin/timetable_generation_controller.py`
contenait trois bugs vérifiés dans l'audit
(`CODE_ANALYSIS_AND_BUG_FIXES.md`, bugs 1, 2 et 4).

### 2.1 Avant : trois bugs

| Problème | Où (version d'origine) | Effet |
|---|---|---|
| `resolve_conflict` est défini **deux fois** | ligne 420 (stratégies) puis ligne 657 (note manuelle) | la seconde définition remplace la première ; la route `/conflicts/<id>/resolve` exécute la version manuelle, donc `change_room`, `shift_time`, `change_day` et `delete_schedule` ne sont **jamais** appliqués |
| Le statut `'resolved'` n'existe pas dans l'enum | affecté aux lignes 438, 449, 455, 461, 507, 521 ; filtré aux lignes 298 et 489 | l'enum de `models.py` vaut `pending / auto_resolved / manually_resolved / ignored` ; MySQL rejette ou tronque la valeur, et `!= 'resolved'` garde les conflits déjà traités dans la liste |
| `run_generation` ne fait qu'imprimer l'erreur | lignes 201-212 | si le solveur plante, la requête reste `queued` / `in_progress` et le frontend interroge indéfiniment |
| `request.get_json()` peut renvoyer `None` | ligne 423 | `data.get(...)` lève `AttributeError` si le corps est vide → 500 |

### 2.2 Après : une seule fonction, des statuts valides

La correction (branche `fix/conflict-resolution`) :

1. **Supprime la seconde définition** et garde une seule fonction
   `resolve_conflict` (ligne 432 de la version corrigée). Elle traite d'abord
   les stratégies, puis le cas manuel quand le corps ne contient pas
   `strategy`.
2. Utilise `data = request.get_json(silent=True)` (ligne 436) et renvoie
   **400** si le corps est vide ou nul (lignes 437-438).
3. Remplace tous les `'resolved'` par `'auto_resolved'` (lignes 457, 467, 472,
   480) ou par le statut manuel validé (`manually_resolved` ou `ignored`,
   lignes 489-498).
4. Filtre les conflits avec `ScheduleConflict.resolution_status == 'pending'`
   (lignes 310 et 524) : un conflit traité disparaît de la liste.
5. En cas d'échec de génération, `run_generation` (lignes 204-224) fait
   `db.session.rollback()`, charge la `TimetableGenerationRequest`, puis
   enregistre `status = 'failed'`, `error_message = str(e)` et
   `completed_at = datetime.now()` dans un `try/except` séparé.
6. Remplace les `print()` par `logging` / `current_app.logger`.

La réponse de la route reste `{'message', 'conflict_id', 'strategy'}` :
`frontend/components/conflicts-manager.tsx` et `frontend/lib/api.ts` continuent
de fonctionner sans modification.

### 2.3 Le cas `delete_schedule` et les clés étrangères

La stratégie `delete_schedule` supprime la séance pointée par le conflit. SQLite
n'applique pas les clés étrangères par défaut, MySQL oui. La version corrigée
détache d'abord les autres conflits qui référencent la même séance
(`conflicting_schedule_id = None`) avant le `delete`, puis valide le tout dans
la même transaction. Le test MySQL reste à faire sur une base réelle ; c'est
une limite connue documentée dans la PR.

### 2.4 Tests

`backend/tests/test_conflicts.py` contient 5 tests :

- `strategy='change_room'` laisse le conflit à `auto_resolved` et met à jour
  `schedule.room_id` ;
- un corps sans `strategy` laisse le conflit à `manually_resolved` ;
- `get_generation_conflicts` ne renvoie que les conflits `pending` après
  résolution ;
- `run_generation` avec un générateur qui lève une exception laisse la requête
  à `failed` avec un `error_message` ;
- un corps vide renvoie **400**, pas 500.

SQLite n'applique pas les enums : les tests vérifient donc la **valeur** du
statut, pas seulement le type.

**Bilan :** les stratégies sont réellement appliquées, les conflits traités
disparaissent, et un échec de génération est visible et exploitable.

## 3. Analytique pandas

### 3.1 Objectif

Le endpoint existant `GET /professors/workload-summary` calcule les heures
**affectées** à partir des affectations d'enseignement. La nouvelle analytique
mesure ce qui est **réellement planifié** dans les `Schedule`. Comparer les deux
est un résultat en soi : un professeur peut avoir 14 h affectées et seulement
12 h planifiées.

### 3.2 Données

`backend/app/services/analytics_service.py` construit un `DataFrame` à partir
d'une requête ORM portable MySQL / SQLite :

`Schedule` → `professor_module_element` → `professor.user.name` et
`module_element.module` → `major_id` ; `Schedule.room` → nom et capacité.

Colonnes : `date, start, end, hours, session_type, professor, room, capacity,
module, major_id`. Les statuts conservés sont `scheduled`, `published` et
`completed` ; `cancelled` est ignoré. Les anciennes lignes qui n'ont que le
champ texte `time` (« 08:30 - 10:15 ») sont analysées en fallback, comme dans
`get_schedules_by_student`.

### 3.3 Endpoint

`backend/app/routes/admin/analytics_routes.py` expose :

```
GET /api/v1/analytics/overview
```

avec la structure :

```json
{
  "teaching_hours_per_professor": [
    {"professor": "...", "scheduled_hours": 12.0, "assigned_hours": 14.0}
  ],
  "sessions_per_type": {"cours": 40, "td": 25, "tp": 12},
  "room_occupancy": {"rooms": ["..."], "slots": ["Mon 08:30"], "matrix": [[0]]},
  "efficiency": {"score": 78.4, "gap_ratio": 0.12, "waste_ratio": 0.31}
}
```

La matrice d'occupation est un
`pivot_table(index='room', columns=[weekday, slot], values='hours',
aggfunc='sum', fill_value=0)`.

### 3.4 Score d'efficacité

Le score est défini dans la docstring de `calculate_efficiency_score` :

- **G** = heures de trous / heures de séances. Un trou est un intervalle libre
  d'au moins **1 h** entre deux séances d'une même filière le même jour, en
  ignorant la pause déjeuner (12:15–14:30).
- **W** = moyenne, sur les séances de type `cours`, de
  `max(0, capacité − n_étudiants) / capacité`.

Avec `w1 = 0.6` et `w2 = 0.4` (constantes nommées `W1`, `W2`) :

```
score = 100 × (1 − (w1·min(G, 1) + w2·W)),  score ∈ [0, 100]
```

Le score mesure exactement ce que l'objectif pondéré des perspectives cherche à
**minimiser** : `Z = w1·Gaps + w2·Waste`. Sur le jeu de données synthétique des
tests, on obtient par exemple `G ≈ 0,26`, `W ≈ 0,20` et un score de **76,3/100**
(les ratios affichés sont arrondis ; le score est calculé avant arrondi).

### 3.5 Heatmap

`backend/scripts/make_heatmap.py` appelle la même fonction et enregistre
`docs/images/occupancy_heatmap.png`. L'image ci-dessous est un **exemple de
démonstration** (jeu de données synthétique) utilisé pour les slides ; le script
produit la même figure sur la base réelle.

![Exemple de heatmap d'occupation des salles](../../presentations/assets/occupancy_heatmap.png)

### 3.6 Tests

`backend/tests/test_analytics.py` contient 8 tests :

- heures planifiées et affectées par professeur ;
- comptage par type de séance ;
- forme de la matrice d'occupation ;
- score sur un petit `DataFrame` connu (heures, trou, gaspillage) ;
- une pause courte n'est pas un trou ;
- `DataFrame` vide ;
- génération du fichier heatmap ;
- forme du JSON de l'endpoint.

### 3.7 Limites

- La heatmap réelle dépend de la base seedée ; sans données, le script produit
  une image « No schedule data available ». L'image des slides est donc
  explicitement une démonstration.
- Le score est une **mesure**, pas encore un objectif d'optimisation : le
  solveur ne l'utilise pas pour choisir une solution.

## 4. Perspectives (non implémenté)

> **Statut : non implémenté.** Ces pistes sont documentées pour la suite du
> projet ; elles **dépassent le cadre du cours** de programmation Python.

### 4.1 Objectif pondéré dans OR-Tools CP-SAT

Aujourd'hui, le solveur cherche une solution **faisable** qui respecte les
contraintes. La perspective est de minimiser explicitement :

```
Z = w1·Gaps + w2·Discomfort + w3·Waste
```

avec `model.Minimize(...)`, où `Gaps` mesure les trous, `Discomfort` les
changements de salle ou les créneaux tardifs, et `Waste` la capacité non
utilisée. Le score d'efficacité de la section 3 est l'instrument de mesure de
cet objectif : il permet de comparer plusieurs emplois du temps.

### 4.2 Diagnostic d'infaisabilité

Quand CP-SAT ne trouve pas de solution, l'administrateur reçoit aujourd'hui un
échec peu explicite. La perspective est d'identifier **quelles contraintes se
contredisent** (par exemple une salle trop petite pour une filière, ou un
professeur indisponible sur tous les créneaux) et de proposer une correction
ciblée.

### 4.3 Replanification intelligente

Après un changement ponctuel (absence, salle fermée), régénérer tout l'emploi
du temps est coûteux et perturbe tout le monde. La perspective est de **geler
presque toutes les séances** et de déplacer seulement celles qui sont
affectées, avec un objectif de stabilité.

### 4.4 Suivi de progression de la génération

La génération asynchrone existe déjà : un thread lance le solveur et le
frontend interroge le statut (`queued`, `in_progress`, `completed`, `failed`).
L'amélioration serait un **suivi de progression** (pourcentage, étape courante,
temps estimé) au lieu d'un simple polling binaire.

## 5. Conclusion

Les trois chantiers présentés ici répondent à des problèmes vérifiés dans
l'audit :

- la validation empêche les mauvaises données d'entrer ;
- la résolution des conflits applique réellement les stratégies et enregistre
  les échecs ;
- l'analytique donne une mesure objective de la qualité de l'emploi du temps.

Les perspectives sont clairement séparées : elles ne sont pas implémentées et
ne sont pas présentées comme acquises. Le travail de l'équipe G1 reste crédité
comme point de départ (tag `v1-g1-original`).
