# Atelier — Observabilité avec Spring Boot Actuator

**Architecture Web Distribuée — ESPRIT, année universitaire 2026–2027**  
**Équipe :** _(ajouter les noms des membres)_

Ce dépôt regroupe les microservices utilisés pour l'atelier d'observabilité : Candidat, Job, Candidature, Meeting et Notification, ainsi que le serveur Eureka et la Gateway.

## 1. Architecture et ports

| Microservice | Technologie | Port | Supervision |
|---|---|---:|---|
| Eureka Server | Spring Boot / Eureka | 8761 | Dashboard du registre |
| Gateway | Spring Boot WebFlux / Spring Cloud Gateway | 8093 | Routage Eureka protégé par JWT Keycloak |
| Candidat | Spring Boot, H2 | 8088 | Actuator : health, info, metrics, loggers |
| Job | Spring Boot, MySQL | 8082 | Actuator + indicateur personnalisé `jobDatabase` |
| Candidature | Spring Boot | 8085 | Actuator : health, info, metrics, loggers |
| Meeting | Node.js / Express | 8083 | Routes `/health` et `/info` déclarées dans Eureka |
| Notification | Python / FastAPI | 8084 | Routes `/health` et `/info` déclarées dans Eureka |

## 2. Prérequis

- Java 17 ou version compatible avec les projets Maven.
- Maven, Node.js 18 ou plus, Python 3.10 ou plus.
- MySQL démarré (XAMPP, WAMP ou installation locale) pour le service Job.
- Le serveur Eureka doit être démarré avant les microservices.

## 3. Démarrage

Démarrer MySQL, puis lancer chaque service dans un terminal distinct.

### Serveur Eureka

```bash
cd backend/microservices/eureka
mvn spring-boot:run
```

Dashboard : <http://localhost:8761>

### Services Spring Boot

```bash
cd backend/microservices/candidat
mvn spring-boot:run
```

```bash
cd backend/microservices/job
mvn spring-boot:run
```

```bash
cd backend/microservices/canditature
mvn spring-boot:run
```

Pour Job, importer au préalable le script `backend/microservices/job/database/job_db.sql` dans MySQL si la base et les tables ne sont pas encore créées. Vérifier ensuite les paramètres de connexion dans `job/src/main/resources/application.properties`.

### Gateway (Keycloak et routage Eureka)

Démarrer Eureka et Keycloak (realm `JobBoardKeycloack` sur le port 8080), puis lancer la Gateway :

```bash
cd backend/microservices/gateway
mvn spring-boot:run
```

Les services enregistrés dans Eureka sont accessibles sous `/service-id/**` (vérifier le service-id dans Eureka). Les requêtes autres que `/eureka/**` doivent inclure un jeton Bearer JWT émis par le realm Keycloak configuré.

### Meeting (Node.js)

```bash
cd backend/microservices/meeting
npm install
npm start
```

Pour démarrer une deuxième instance sur le port 8095 :

```bash
# Linux / macOS
PORT=8095 npm start

# Windows PowerShell
$env:PORT=8095; npm start
```

### Notification (Python / FastAPI)

```bash
cd backend/microservices/notification
python -m venv .venv

# Windows PowerShell
.venv\Scripts\Activate.ps1

# Linux / macOS
source .venv/bin/activate

pip install -r requirements.txt
python -m app.main
```

Pour une deuxième instance sur le port 8094 :

```bash
# Linux / macOS
PORT=8094 python -m app.main

# Windows PowerShell
$env:PORT=8094; python -m app.main
```

## 4. Vérification de Spring Boot Actuator

Les projets Candidat, Job et Candidature exposent les endpoints suivants :

| Endpoint | Utilité | Exemple |
|---|---|---|
| `/actuator/health` | État global et état des composants | `http://localhost:8082/actuator/health` |
| `/actuator/info` | Métadonnées du microservice | `http://localhost:8088/actuator/info` |
| `/actuator/metrics` | Liste des métriques disponibles | `http://localhost:8088/actuator/metrics` |
| `/actuator/metrics/jvm.memory.used` | Mémoire JVM utilisée | `http://localhost:8088/actuator/metrics/jvm.memory.used` |
| `/actuator/metrics/http.server.requests` | Mesures des requêtes HTTP | `http://localhost:8088/actuator/metrics/http.server.requests` |
| `/actuator/loggers` | Configuration des niveaux de logs | `http://localhost:8088/actuator/loggers` |

### Test de santé et panne MySQL

1. Ouvrir `http://localhost:8082/actuator/health` lorsque MySQL fonctionne : le résultat global doit être `UP`.
2. Arrêter MySQL depuis XAMPP/WAMP.
3. Recharger l'endpoint : le contrôle `db` et l'indicateur personnalisé `jobDatabase` doivent passer à `DOWN`; le statut global de Job devient `DOWN`.
4. Vérifier le statut de Job dans le dashboard Eureka, puis redémarrer MySQL et vérifier le retour à `UP`.

Le fichier `JobDatabaseHealthIndicator.java` exécute `SELECT 1` pour vérifier qu'une requête SQL peut réellement être exécutée. Il complète le contrôle de base de données natif d'Actuator.

### Informations du service

Les valeurs affichées dans `/actuator/info` sont définies par les propriétés `info.app.*` dans les fichiers `application.properties`. Remplacer `info.app.team=Équipe du projet` par le nom réel de l'équipe.

### Métriques HTTP

Effectuer plusieurs appels aux endpoints REST de Candidat, puis consulter :

```text
http://localhost:8088/actuator/metrics/http.server.requests
http://localhost:8088/actuator/metrics/http.server.requests?tag=status:200
```

Dans la réponse JSON :

- `COUNT` donne le nombre d'observations correspondant à la métrique et aux tags sélectionnés.
- `MAX` donne la durée maximale observée. L'unité est indiquée dans le champ `baseUnit` ou le nom de la mesure retournée.

**Les valeurs de COUNT et MAX dépendent des requêtes réellement exécutées sur chaque instance.** Elles ne sont donc pas inscrites en dur dans ce README : relever les valeurs affichées dans votre propre exécution.

### Modifier le niveau des logs sans redémarrer

Exemple pour activer temporairement le niveau `DEBUG` sur les classes du service Candidat :

```bash
curl -X POST "http://localhost:8088/actuator/loggers/com.esprit.microservice.candidat" \
  -H "Content-Type: application/json" \
  -d '{"configuredLevel":"DEBUG"}'
```

Consulter le niveau :

```text
http://localhost:8088/actuator/loggers/com.esprit.microservice.candidat
```

Réinitialiser le niveau pour revenir à la configuration héritée :

```bash
curl -X POST "http://localhost:8088/actuator/loggers/com.esprit.microservice.candidat" \
  -H "Content-Type: application/json" \
  -d '{"configuredLevel":null}'
```

> Les endpoints Actuator sont volontairement exposés pour cet atelier local. En production, il faut limiter leur exposition et protéger les endpoints sensibles, en particulier `loggers` et les détails de `health`.

## 5. Santé des services Node.js et Python

Meeting et Notification ne sont pas des applications Spring Boot. Ils implémentent donc leurs propres routes de supervision, déclarées dans le registre Eureka.

| Service | Port | Endpoint santé | Endpoint informations |
|---|---:|---|---|
| Meeting | 8083 | <http://localhost:8083/health> | <http://localhost:8083/info> |
| Notification | 8084 | <http://localhost:8084/health> | <http://localhost:8084/info> |

Réponses attendues :

```json
{"status":"UP"}
```

```json
{"name":"meeting","version":"1.0.0"}
```

Pour Notification, le champ `name` vaut `notification`. Les URL `healthCheckUrl` et `statusPageUrl` dans Meeting, ainsi que `health_check_url` et `status_page_url` dans Notification, pointent respectivement vers `/health` et `/info`.

## 6. Exécution des tests

### Meeting

```bash
cd backend/microservices/meeting
npm install
npm test
```

### Notification

```bash
cd backend/microservices/notification
pip install -r requirements-dev.txt
pytest
```

## 7. Captures d'écran

Les captures ci-dessous sont stockées dans le dossier `captures/`. Elles documentent la configuration d'Eureka, les modifications des microservices et les tests/réponses HTTP déjà effectués.

### 7.1 Configuration du serveur Eureka et des microservices

<p align="center">
  <img src="captures/01a-eureka-server-pom.png" width="48%" alt="Dépendances Maven du serveur Eureka" />
  <img src="captures/01b-eureka-server-code.png" width="48%" alt="Code du serveur Eureka" />
</p>
<p align="center"><em>Serveur Eureka : dépendances et classe de démarrage.</em></p>

<p align="center">
  <img src="captures/02a-candidat-diff.png" width="48%" alt="Dépendance Eureka de Candidat" />
  <img src="captures/02b-candidat-app-diff.png" width="48%" alt="Activation du client Eureka dans Candidat" />
</p>
<p align="center"><img src="captures/02c-candidat-props-diff.png" width="65%" alt="Configuration Eureka de Candidat" /></p>
<p align="center"><em>Candidat : dépendance, activation du client et propriétés de connexion au registre.</em></p>

<p align="center">
  <img src="captures/03a-job-diff.png" width="48%" alt="Dépendance Eureka de Job" />
  <img src="captures/03b-job-app-diff.png" width="48%" alt="Activation du client Eureka dans Job" />
</p>
<p align="center"><img src="captures/03c-job-props-diff.png" width="65%" alt="Configuration Eureka de Job" /></p>
<p align="center"><em>Job : intégration et configuration d'Eureka.</em></p>

<p align="center">
  <img src="captures/04a-candidature-pom-diff.png" width="48%" alt="Dépendance Eureka de Candidature" />
  <img src="captures/04b-candidature-props-diff.png" width="48%" alt="Configuration Eureka de Candidature" />
</p>
<p align="center"><img src="captures/04c-candidature-app-diff.png" width="65%" alt="Classe de démarrage Candidature" /></p>
<p align="center"><em>Candidature : intégration du client Eureka et propriétés associées.</em></p>

### 7.2 Configuration de Meeting et Notification

<p align="center">
  <img src="captures/05a-meeting-eureka-js.png" width="48%" alt="Configuration eureka-js-client pour Meeting" />
  <img src="captures/05b-meeting-server-js.png" width="48%" alt="Serveur Express Meeting" />
</p>
<p align="center"><img src="captures/06a-notification-main-py.png" width="65%" alt="Configuration FastAPI et client Eureka de Notification" /></p>
<p align="center"><img src="captures/06b-notification-requirements.png" width="48%" alt="Dépendances Python Notification" /></p>
<p align="center"><em>Meeting : client Eureka et serveur Express. Notification : application FastAPI et dépendances Python.</em></p>

### 7.3 Réponses HTTP et documentation API

<p align="center">
  <img src="captures/11a-meeting-8083-hello.png" width="48%" alt="Réponse HTTP de Meeting sur le port 8083" />
  <img src="captures/11b-meeting-8093-hello.png" width="48%" alt="Réponse HTTP de la deuxième instance Meeting sur le port 8093" />
</p>
<p align="center">
  <img src="captures/12a-notification-8084-hello.png" width="48%" alt="Réponse HTTP de Notification sur le port 8084" />
  <img src="captures/12b-notification-8094-hello.png" width="48%" alt="Réponse HTTP de la deuxième instance Notification sur le port 8094" />
</p>
<p align="center"><img src="captures/13-meeting-swagger.png" width="65%" alt="Documentation Swagger de Meeting" /></p>
<p align="center"><img src="captures/14-registre-api-rest-apps.png" width="80%" alt="Réponse REST du registre Eureka" /></p>
<p align="center"><em>Vérification des réponses HTTP, des deux instances et de la documentation Swagger. La réponse REST illustre les informations d'enregistrement du registre.</em></p>

### 7.4 Journaux, tests et arrêt d'instances

<p align="center"><img src="captures/15a-log-registre.png" width="75%" alt="Journal du registre Eureka" /></p>
<p align="center">
  <img src="captures/15b-log-meeting-8083.png" width="48%" alt="Journal Meeting instance 8083" />
  <img src="captures/15c-log-meeting-8093.png" width="48%" alt="Journal Meeting instance 8093" />
</p>
<p align="center">
  <img src="captures/15d-log-notification-8084.png" width="48%" alt="Journal Notification instance 8084" />
  <img src="captures/15e-log-notification-8094.png" width="48%" alt="Journal Notification instance 8094" />
</p>
<p align="center">
  <img src="captures/16-curl-hello.png" width="48%" alt="Vérification des endpoints avec curl" />
  <img src="captures/18a-desenregistrement-log.png" width="48%" alt="Journal de désenregistrement d'une instance" />
</p>
<p align="center">
  <img src="captures/17a-tests-meeting.png" width="48%" alt="Tests Meeting" />
  <img src="captures/17b-tests-notification.png" width="48%" alt="Tests Notification" />
</p>
<p align="center"><em>Journaux des instances, appels curl, tests et désenregistrement lors de l'arrêt.</em></p>

### 7.5 Registre de démonstration (banc d'essai)

> **Attention :** les captures `10-*` et `18b-*` proviennent du registre de test autonome `banc-essai/fake_eureka.py`. Elles ne représentent pas le dashboard du serveur Spring Eureka réel. Elles servent uniquement à démontrer le format du registre et la disparition d'une instance après son arrêt.

<p align="center">
  <img src="captures/10-registre-standin-2-instances.png" width="75%" alt="Registre de test avec deux instances de Meeting et Notification" />
  <img src="captures/18b-registre-apres-arret-1-instance.png" width="75%" alt="Registre de test après l'arrêt d'une instance" />
</p>

### 7.6 Captures Actuator à ajouter après l'exécution locale

Les captures du dossier fourni ne montrent pas encore les réponses réelles des endpoints Actuator. Pour compléter la preuve de l'atelier, ajouter ici vos propres captures après exécution des services :

- `GET /actuator/health` sur Job avec MySQL actif (`UP`), puis après l'arrêt de MySQL (`DOWN`).
- Dashboard Eureka montrant le passage de Job à `DOWN`, puis son retour à `UP`.
- `GET /actuator/info` sur Candidat.
- `GET /actuator/metrics/http.server.requests` après plusieurs requêtes, en faisant apparaître `COUNT` et `MAX`.
- `GET /actuator/loggers/com.esprit.microservice.candidat` avant et après le changement du niveau de logs.
- `GET /health` et `GET /info` pour Meeting et Notification.

Ne pas utiliser de captures simulées pour ces résultats : les valeurs des métriques et les statuts dépendent de l'exécution réelle.

## 8. RabbitMQ et OpenFeign

### 8.1 RabbitMQ

Ordre de démarrage : RabbitMQ, Eureka, Candidat, puis Job.

```bash
docker compose up -d
```

L'interface de gestion est disponible sur <http://localhost:15672> avec `guest` / `guest`.

Lors de la création d'un Job via `POST /api/jobs`, Job affiche :

```text
Notification envoyée à RabbitMQ : Nouvelle offre disponible : <nom du job>
```

Candidat affiche :

```text
===========================
    NOUVELLE NOTIFICATION
===========================
Nouvelle offre disponible : <nom du job>
===========================
```

La queue est déclarée par Candidat avec le nom durable `jobQueue`.

### 8.2 OpenFeign

Feign utilise directement `http://localhost:8082` pour appeler les routes réelles du JobController :

- `GET /api/jobs`
- `GET /api/jobs/{id}`

Depuis Candidat :

```text
GET  /api/candidates/jobs
GET  /api/candidates/jobs/{id}
GET  /api/candidates/{id}/favorite-jobs
POST /api/candidates/{id}/favorite-jobs/{jobId}
```

Le préfixe historique `/mic1/candidates` est conservé comme alias.

### 8.3 Résultats vérifiés

- Candidat : compilation Maven réussie.
- Candidat : 9 tests réussis.
- Job : compilation Maven réussie.
- Job : 7 tests réussis.
- Docker, RabbitMQ, MySQL, les ports 5672/15672/3306 et les applications en fonctionnement n'étaient pas disponibles dans cet environnement.
- Les captures RabbitMQ, Swagger/Postman, consoles et démarrages réels ne sont donc pas inventées.

## 8. Structure utile du dépôt

```text
codeSource_correctionProsit/
├── backend/
│   └── microservices/
│       ├── eureka/
│       ├── candidat/
│       ├── job/
│       ├── canditature/
│       ├── meeting/
│       └── notification/
├── captures/
├── banc-essai/
├── documentation/
└── README.md
```
