# Frontend French to English Translation Guide

## Completed Translations:
✅ `components/workload-chart.tsx` - Teacher Workload
✅ `components/schedule-calendar.tsx` - Schedule calendar labels  
✅ `app/student/reports/page.tsx` - Recent Downloads
✅ `app/student/page.tsx` - No courses message
✅ `app/professor/workload/page.tsx` - Error message
✅ `app/professor/modules/page.tsx` - Error message
✅ `app/admin/workload/page.tsx` - Loading state, error, labels
✅ `app/admin/majors/page.tsx` - All labels and messages
✅ `app/page.tsx` - Login page (login/errors/role labels)

## Remaining Translations Needed:

### High Priority (Most User-Visible):

#### `frontend/app/admin/students/page.tsx` - Lines with French text:
```
Line 52: "Erreur" → "Error"
Line 53: "Erreur lors du chargement des données" → "Error loading data"
Line 89: "Succès" → "Success"
Line 90: "Étudiant modifié avec succès" → "Student updated successfully"
Line 105-106: "Étudiant créé avec succès" → "Student created successfully"
Line 121: "Erreur lors de l'enregistrement" → "Error saving data"
Line 123: "Erreur" → "Error"
Line 146: "Supprimer l'étudiant ${student.name} ?" → "Delete student ${student.name}?"
Line 152-153: "Étudiant supprimé avec succès" → "Student deleted successfully"
Line 157: "Erreur lors de la suppression" → "Error during deletion"
Line 176: "Gérer les Étudiants" → "Manage Students"
Line 176: "Créer et gérer les comptes étudiants" → "Create and manage student accounts"
Line 193: "Total Étudiants" → "Total Students"
Line 227: "Avec Numéro" → "With Number"
Line 242: "Rechercher par nom, email, numéro..." → "Search by name, email, number..."
Line 256: "Ajouter un Étudiant" → "Add a Student"
Line 262: "Modifier l'Étudiant" → "Edit Student"
Line 262: "Ajouter un Nouvel Étudiant" → "Add a New Student"
... (more form labels)
```

#### `frontend/app/admin/professors/page.tsx` - Similar pattern to students page

#### `frontend/app/student/courses/page.tsx` - Course listings
```
"Mes Cours" → "My Courses"
"Modules inscrits ce semestre" → "Modules enrolled this semester"
"Ce module a plusieurs éléments" → "This module has multiple elements"
"Créer cet élément" → "Create this element"
... (form labels for courses)
```

#### `frontend/app/admin/settings/page.tsx` - Settings page
```
"Paramètres" → "Settings"
"Configuration du système" → "System Configuration"
"Général" → "General"
"Notifications" → "Notifications"
... (all form labels and sections)
```

#### `frontend/app/student/schedule/page.tsx`
```
"Mon Emploi du Temps" → "My Timetable"
"Imprimer" → "Print"
"Exporter" → "Export"
... (schedule-related labels)
```

#### `frontend/app/professor/schedule/page.tsx`
```
"Mon Emploi du Temps" → "My Timetable"
"Visualisez toutes vos séances programmées" → "View all your scheduled sessions"
... (schedule labels)
```

#### `frontend/app/admin/professor-types/page.tsx` (if exists)

#### `frontend/app/admin/academic-sessions/page.tsx`
```
"Impossible de charger les sessions académiques." → "Unable to load academic sessions."
"Le nom de la session est obligatoire." → "Session name is mandatory."
... (form validations and messages)
```

#### `frontend/app/admin/classrooms/page.tsx`
```
"Le nom de la salle est obligatoire." → "Room name is mandatory."
"Erreur lors de l'enregistrement de la salle." → "Error while saving the room."
... (classroom form labels)
```

#### `frontend/app/admin/reports/page.tsx`
```
"Génération de Rapports" → "Report Generation"
"Génération Rapide" → "Quick Generation"
... (report type labels)
```

#### `frontend/app/student/notifications/page.tsx`
```
"Notifications" → "Notifications"
"Mises à jour et alertes importantes" → "Updates and important alerts"
"non lues" → "unread"
"Tout marquer comme lu" → "Mark all as read"
```

#### `frontend/app/professor/modules/page.tsx` (already partially translated)
```
"Mes Modules" → "My Modules"
... (module labels)
```

### Translation Pattern Examples:

**Error Messages:**
- "Erreur" → "Error"
- "Erreur lors de..." → "Error [action]..." (e.g., "Error loading...", "Error deleting...")
- "Impossible de..." → "Unable to..."
- "Le [field] est obligatoire" → "[Field] is mandatory" or "[Field] is required"

**Success Messages:**
- "Succès" → "Success"
- "[Item] créé/modifié/supprimé avec succès" → "[Item] [action] successfully"

**Buttons:**
- "Ajouter" → "Add"
- "Créer" → "Create"
- "Modifier" → "Edit" / "Update"
- "Supprimer" → "Delete"
- "Annuler" → "Cancel"
- "Enregistrer" → "Save"

**Titles & Headers:**
- "Gérer les [Plural]" → "Manage [Plural]"
- "Créer et gérer" → "Create and manage"

**Form Labels:**
- "Prénom" → "First Name"
- "Nom" → "Last Name"
- "Email" → "Email"
- "Année Académique" → "Academic Year"
- "Semestre" → "Semester"
- "Professeur" → "Professor" / "Teacher"

## Recommended Approach:

Since there are 150+ instances, you have two options:

1. **Manual Translation** - Use the patterns above and translate each file following the examples
2. **Automated Translation** - Use a find-and-replace script (see below)

### Quick Find & Replace Script (Use with Caution):

Run these in your editor's Find & Replace (Ctrl+H) or use a script:

```bash
# Common French → English replacements
Erreur → Error
Succès → Success
Connexion réussie → Login successful
Erreur de connexion → Login error
Gérer → Manage
Créer → Create
Modifier → Edit/Update
Supprimer → Delete
Annuler → Cancel
Enregistrer → Save
Ajouter → Add
Année Académique → Academic Year
Semestre → Semester
Professeur → Professor/Teacher
Étudiant → Student
Salle → Room
Module → Module
Emploi du temps → Timetable/Schedule
Cours → Lecture/Course
TD → Tutorial
TP → Lab/Practical
```

## Files Remaining to Translate (by priority):

1. **Critical (User-Visible UI):**
   - [ ] `app/admin/students/page.tsx`
   - [ ] `app/admin/professors/page.tsx`
   - [ ] `app/student/courses/page.tsx`
   - [ ] `app/admin/academic-sessions/page.tsx`
   - [ ] `app/admin/classrooms/page.tsx`

2. **Important (Admin Settings):**
   - [ ] `app/admin/settings/page.tsx`
   - [ ] `app/admin/reports/page.tsx`

3. **Good-to-Have (User Dashboards):**
   - [ ] `app/student/schedule/page.tsx`
   - [ ] `app/professor/schedule/page.tsx`
   - [ ] `app/student/notifications/page.tsx`
   - [ ] `app/professor/modules/page.tsx`

---

**Total Files with French Text:** ~15-20 pages
**Estimated Effort:** ~2-3 hours for complete translation
**Status:** 9/20 files completed (45%)
