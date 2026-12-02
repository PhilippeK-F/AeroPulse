# AeroPulse

Pipeline de télémétrie de vols avec détection d'anomalies en quasi temps réel.

Ingestion IoT, séries temporelles et stream processing : de la trame capteur à l'alerte et au dashboard temps réel.

Projet personnel — stack IoT / temps réel, orienté supervision de données de vol.

---

## Problème

Un aéronef émet une télémétrie haute fréquence (altitude, vitesse, température, pression) qu'il faut ingérer, stocker et surveiller en continu pour détecter des comportements anormaux dès qu'ils apparaissent. Les difficultés réelles ne sont pas le "hello world" du pipeline, mais :

- le **désordre des événements** (horloges embarquées désynchronisées, réseau) ;
- le **désordre des régimes de vol** : une transition montée → croisière est une
  variation brutale *normale*, qu'un détecteur naïf signale à tort ;
- le **volume** : plusieurs centaines de messages par seconde à absorber sans
  perte, avec une latence de détection bornée.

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

## Auteur
Philippe Kirstetter-Fender, Data Engineer, en recherche de poste en France et à l'étranger.