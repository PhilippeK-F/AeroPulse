# ✈️ AeroPulse

> **Pipeline de télémétrie de vols avec détection d'anomalies en quasi temps réel.**
> Ingestion IoT, séries temporelles et stream processing : de la trame capteur à l'alerte et au dashboard temps réel.

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![MQTT](https://img.shields.io/badge/Mosquitto-MQTT-3C5280)
![Kafka](https://img.shields.io/badge/Apache_Kafka-231F20?logo=apachekafka&logoColor=white)
![TimescaleDB](https://img.shields.io/badge/TimescaleDB-FDB515?logoColor=black)
![Grafana](https://img.shields.io/badge/Grafana-F46800?logo=grafana&logoColor=white)
![Docker](https://img.shields.io/badge/Docker_Compose-2496ED?logo=docker&logoColor=white)

Projet personnel : stack IoT / temps réel, orienté supervision de données de vol.

---

## Problème

Un aéronef émet une télémétrie haute fréquence (altitude, vitesse, température, pression) qu'il faut ingérer, stocker et surveiller en continu pour détecter des comportements anormaux dès qu'ils apparaissent. Les difficultés réelles ne sont pas le « hello world » du pipeline, mais :

- le **désordre des événements** (horloges embarquées désynchronisées, réseau) ;
- le **désordre des régimes de vol** : une transition montée → croisière est une variation brutale *normale*, qu'un détecteur naïf signale à tort ;
- le **volume** : plusieurs centaines de messages par seconde à absorber sans perte, avec une latence de détection bornée.

AeroPulse traite ces trois points explicitement.

---

## Architecture

```mermaid
flowchart LR
    subgraph Edge[Simulateur de vol]
        SIM[FlightSimulator<br/>modèle physique par phase]
        INJ[AnomalyInjector<br/>scénarios YAML]
        SIM --> INJ
    end

    INJ -->|QoS 1| MQTT[(Mosquitto<br/>MQTT broker)]
    MQTT --> ING[Ingest<br/>validation + watermarks]
    ING -->|lz4, batch| KAFKA[(Kafka<br/>aeropulse.telemetry)]

    KAFKA --> PIPE[Pipeline<br/>COPY batch, late events]
    PIPE --> TS[(TimescaleDB<br/>hypertable + CAg)]

    KAFKA --> DET[Detection<br/>règles + z-score + ML]
    DET -->|alertes dédupliquées| AL[(table alerts)]

    TS --> GRAF[(Grafana<br/>temps réel)]
```

**Flux :** producteur → MQTT → Kafka → TimescaleDB, avec une branche de détection qui consomme Kafka en parallèle et un dashboard qui lit TimescaleDB.

---

## Stack

| Rôle | Composant | Justification |
|---|---|---|
| Ingestion | Mosquitto (MQTT) | Protocole léger, adapté aux capteurs / IoT, QoS 1 |
| Bus de stream | Apache Kafka | Débit soutenu, persistance, rejeu, découpage par partitions |
| Stockage temps réel | TimescaleDB | SQL + hypertables + continuous aggregates + compression |
| Détection | Python (NumPy, scikit-learn) | Règles métier + z-score + Isolation Forest |
| Visualisation | Grafana | Provisioning as code, rafraîchissement temps réel |

---

## Arborescence

```text
aeropulse/
├── producer/    Générateur de trames (modèle physique par phase, injection d'anomalies)
├── ingest/      Pont MQTT → Kafka, validation de schéma, gestion event-time
├── pipeline/    Consommateur Kafka → écriture batch TimescaleDB
├── detection/   Règles métier + z-score phase-aware + Isolation Forest + alerting
├── storage/     Migrations SQL (hypertables, continuous aggregates, rétention)
├── dashboards/  Provisioning Grafana (datasource + dashboards JSON)
├── scenarios/   Scénarios d'injection YAML (nominal, engine_failure, ...)
└── scripts/     Entraînement du modèle ML, utilitaires
```

---

## Démarrage rapide

> Commandes `bash` (Linux, macOS, WSL ou Git Bash sous Windows).

```bash
# 1. Infra (Kafka, MQTT, TimescaleDB, Grafana)
docker compose up -d zookeeper kafka mosquitto timescaledb grafana

# 2. Schéma base de données
docker compose exec -T timescaledb psql -U aeropulse -d aeropulse < storage/init/000_extensions.sql
for f in storage/migrations/*.sql; do
  cat "$f" | docker compose exec -T timescaledb psql -U aeropulse -d aeropulse
done

# 3. Entraînement du modèle de détection
python scripts/train_model.py

# 4. Services applicatifs (un terminal chacun)
python -m producer.main
python -m ingest.main
python -m pipeline.main
python -m detection.main
```

**Dashboard :** <http://localhost:3000> (identifiants `admin` / `admin`), puis *Dashboards → Flight Overview*.

---

## Schéma de message

Trame JSON publiée sur MQTT puis relayée sur Kafka (clé de partition = `flight_id`, pour garantir l'ordre par vol) :

```json
{
  "flight_id": "FL0042",
  "event_time": "2026-12-02T09:33:12.418+00:00",
  "altitude_m": 10487.4,
  "speed_kmh": 836.9,
  "temperature_c": -57.56,
  "pressure_hpa": 219.8,
  "heading_deg": 274.1,
  "vertical_speed_ms": 0.21,
  "sensor_status": "OK"
}
```

`event_time` est le temps émis par le capteur, distinct du temps de traitement. C'est la clé de la gestion du désordre (voir [Contraintes temps réel](#contraintes-temps-réel-justifiées)).

---

## Modèle de données (TimescaleDB)

- **`telemetry_raw`** : hypertable, chunk d'1 h, clé primaire `(flight_id, event_time)`.
- **`telemetry_1min`** : continuous aggregate (moyenne, max et écart-type par vol et par minute). Le dashboard lit cette vue, pas la table brute : un point par vol-minute au lieu de milliers.
- **Compression** automatique au-delà de 7 jours, segmentée par `flight_id`.
- **Rétention** : 90 jours sur le brut, agrégats conservés au-delà.

```sql
SELECT create_hypertable('telemetry_raw', 'event_time',
    chunk_time_interval => INTERVAL '1 hour');

ALTER TABLE telemetry_raw SET (
    timescaledb.compress,
    timescaledb.compress_segmentby = 'flight_id'
);
SELECT add_compression_policy('telemetry_raw', INTERVAL '7 days');
SELECT add_retention_policy('telemetry_raw', INTERVAL '90 days');
```

---

## Détection d'anomalies : trois couches en vote

1. **Règles métier (déterministes).** Enveloppe de vol non négociable (altitude, vitesse, température moteur, vitesse verticale). Déclenchement immédiat en `critical`, sans vote : c'est la couche *safety*.
2. **Z-score rolling, par phase.** Baseline recalculée par régime de vol.
3. **Isolation Forest.** Détection multivariée, utilisée uniquement en confirmation d'un signal statistique, jamais comme déclencheur seul.

**Règle de vote :**

| Signal | Verdict |
|---|---|
| Règle métier violée | `critical` immédiat |
| Z-score et ML concordants | `high` |
| Z-score seul | `medium` |
| ML seul | ignoré (bruit inter-modes) |

### Trois enseignements de conception

**Le z-score brut est inadapté aux phases de vol.** Une série de télémétrie n'est pas stationnaire : au passage montée → croisière, l'altitude varie de plusieurs milliers de mètres en quelques secondes. Comparée à une moyenne glissante globale, cette transition légitime produit un z-score de 7 et plus, soit une fausse alerte garantie. Correction : une baseline par phase (taxi / takeoff / climb / cruise / descent / landing), le z-score étant calculé sur le résidu local.

**Un Isolation Forest multi-modal signale les inter-modes.** Entraîné sur les six phases mélangées, le modèle voit les points situés entre les modes comme anormaux, d'où des scores négatifs sur du nominal. D'où le choix d'architecture : la ML ne déclenche jamais seule, elle confirme.

**Calibration du seuil.** À 500 msg/s agrégés sur 4 métriques, un z-score de 3,0 sur une loi normale garantit 0,27 % de faux positifs, soit plus d'une alerte par seconde. Le seuil est calibré à 4,0 en fonction du volume et du taux de fausses alertes toléré, pas à l'aveugle.

---

## Contraintes temps réel justifiées

| Sujet | Choix |
|---|---|
| **Event time vs processing time** | Le pipeline raisonne en `event_time`, pas en temps d'arrivée. Un `EventTimeHandler` maintient un *watermark* (le `event_time` max vu) et tolère 5 s de latence. Un événement au-delà de `watermark - 5 s` est dévié (dead-letter en production) plutôt qu'inséré en désordre dans l'agrégat. |
| **Désordre** | La clé de partition Kafka est `flight_id` : l'ordre est préservé par vol, ce qui suffit à la détection fenêtrée par vol, sans imposer un ordre global coûteux. |
| **Backpressure et débit** | Écriture par lots (`executemany`, batch de 500) et commit d'offset seulement après écriture confirmée (*at-least-once*). Côté producteur, `linger.ms`, `batch.num.messages` et la compression lz4 réduisent le nombre d'appels réseau. |
| **Scalabilité** | Découpage en 6 partitions Kafka : on monte en charge en ajoutant des consommateurs au consumer group. Côté stockage, les chunks Timescale bornent la taille indexée par requête ; la compression borne le coût du long terme. |
| **Latence de détection** | La détection consomme Kafka en `latest` et évalue chaque trame à l'arrivée : la latence est dominée par le poll Kafka (quelques ms), pas par l'agrégation. |

---

## Volume de données simulé

| Paramètre | Valeur |
|---|---|
| Vols simultanés | 50 |
| Fréquence par vol | 10 Hz |
| Débit | 500 msg/s |
| Taille d'une trame | ~200 octets |
| Débit brut | ~100 Ko/s |
| Volume par jour | ~8,6 Go de JSON brut |
| Volume par jour, compressé | 0,5 à 1 Go (compression Timescale, ratio observé 10:1) |

Le simulateur couvre les six phases de vol et permet d'injecter des anomalies contrôlées (surchauffe moteur, dérive capteur, cisaillement) pour tester la détection de façon reproductible.

---

## Limites et prochaines étapes

- Le simulateur est un modèle physique simplifié, pas un modèle aéro complet.
- La ML est entraînée en mode global ; un modèle par régime améliorerait la précision et supprimerait le dernier faux positif résiduel.
- Les événements trop tardifs sont aujourd'hui ignorés ; en production, ils alimenteraient un topic dead-letter avec rejeu.
- L'alerting sort sur stdout ; les sinks Kafka et webhook (PagerDuty, Slack) sont en place mais non branchés sur un canal réel.

---

## Auteur

**Philippe Kirstetter-Fender**, Data Engineer. Projet personnel : télémétrie IoT, séries temporelles, stream processing.
