# Münsterländer Lesebuch

Android-App mit einem täglichen Blatt Ortsgeschichte aus Ochtrup und dem Münsterland, vom 24. Dezember 2026 bis zum 21. Februar 2027. Dazu Namenstag, Wetter für Ochtrup (mit Plattdeutsch und historischem DWD-Rückblick) und die Gedenkseiten von Volkery Bestattungen.

Leseseite im Browser: https://michaellenz666.github.io/muensterlaender-lesebuch/

## Aufbau

| Pfad | Inhalt |
| --- | --- |
| `Quellcode/` | WebView-App (Java), Manifest, Ressourcen, Leseseite in `app/src/main/assets/` |
| `Quellcode/app/src/main/assets/content/` | `NN.json` Tagesblätter, `extra-NN.json` Vertiefungen, `feast-NN.json` Festgeschichten, `index.json`, `wetter.json`, `namenstage.json` |
| `docs/` | Veröffentlichte Leseseite für GitHub Pages, erzeugt von `Werkzeuge/web-veroeffentlichen.py` |
| `Werkzeuge/` | `web-veroeffentlichen.py` (docs/ erzeugen und signieren), `browser-export.py` (HTML-Einzeldatei) |

## Updates ohne neue APK (ab Version 1.8)

Die App lädt beim Start `manifest.json` und `manifest.sig` von GitHub Pages. Sie übernimmt eine neue Fassung nur, wenn die Signatur zum eingebauten Schlüssel passt und jede Datei ihre SHA-256 trägt. Die neue Fassung erscheint beim nächsten Öffnen. Ohne Netz bleibt die letzte gültige oder die mitgelieferte Fassung aktiv.

1. Dateien in `Quellcode/app/src/main/assets/` ändern.
2. `python3 Werkzeuge/web-veroeffentlichen.py --key PFAD/lesebuch-update-privat.pem`
3. Commit und Push. GitHub Pages veröffentlicht `docs/`.

Eine neue APK ist nur nötig, wenn sich Java-Teil oder Manifest ändern.

## Nicht im Repository

- `assets/privat/`: vier Abbildungen aus urheberrechtlich geschützten Drucken und Reproduktionen. Sie liegen nur in der APK. Die Leseseite zeigt an ihrer Stelle einen Hinweis auf die Quelle.
- Signierschlüssel der APK (`lesebuch-test-signatur.p12`) und Update-Schlüssel (`lesebuch-update-privat.pem`).

## APK bauen

Voraussetzungen: JDK, `android.jar` (API 34), `aapt`, `d8` oder `dx`, `zipalign`, `apksigner`.

    APK_KEYSTORE=PFAD/lesebuch-test-signatur.p12 ANDROID_PLATFORM_JAR=PFAD/android.jar Quellcode/build-apk.sh

App-ID `de.muensterland.lesebuch.weihnachten`. Für Updates einer installierten App denselben Schlüssel und einen höheren `VERSION_CODE` verwenden.

## Quellen

Texte mit Quellen und Bildnachweisen pro Blatt. Wetter: Open-Meteo (CC BY 4.0), Deutscher Wetterdienst. Namenstage: Paket namedays (MIT). Gedenkseiten: Volkery Bestattungen.
