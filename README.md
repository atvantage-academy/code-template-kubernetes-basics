# Musterlösungen · Kubernetes-Grundlagen

Dieses Repository hält die **Musterlösungen** zu den Übungen der Schulung
„Kubernetes – Grundlagen für Entwickler“ der ATVANTAGE Academy. Die Übungen selbst stehen in der
[Lernenden-Unterlage](https://atvantage-academy.github.io/training-material-container-technologies/kubernetes-grundlagen/).

**Sieh hier erst nach, wenn Du es selbst versucht hast.** Der Wert einer Übung
liegt im Suchen, nicht im Ergebnis – und im Kurs wird nach dem Weg gefragt, nicht
nach der Lösung.

## Die Lösungen stehen in den Pull Requests

Zu jeder Übung gehört ein Branch `loesung/«übung»` und ein Pull Request. Er baut auf
dem der vorherigen Übung auf, und sein Diff zeigt genau das, was **diese eine** Übung
hinzufügt.

➜ [Alle Lösungen ansehen](https://github.com/atvantage-academy/code-template-kubernetes-basics/pulls)

Dieselben Lösungen gibt es als Seiten – je Pull Request eine Version mit Dateibaum und
Diff. Sie sind auch dort erreichbar, wo github.com gesperrt ist:

➜ [Musterlösungen als Seiten](https://atvantage-academy.github.io/code-template-kubernetes-basics/)

Gebaut werden sie aus den offenen Pull Requests mit dem Werkzeug aus [academy-toolbox](https://github.com/atvantage-academy/academy-toolbox)
(Aufruf in `.github/workflows/pages.yml`) – bei jedem Push auf `main`, bei jeder Änderung an
einem Pull Request und von Hand mit `gh workflow run pages.yml`. Die Seite einer Lösung liegt
unter ihrem Branch, etwa `…/code-template-kubernetes-basics/loesung/backend-deployment/`; Reihenfolge und Titel der
Lösungen stehen in [`.github/pages/config.yml`](.github/pages/config.yml). Die lokale
Vorschau beschreibt die [README der Toolbox](https://github.com/atvantage-academy/academy-toolbox#lokale-vorschau).

Der Verweis auf den passenden Pull Request steht außerdem in jeder
Übungsbeschreibung.

## Die Manifeste wachsen mit

Die Rezeptverwaltung besteht aus drei Komponenten, und jede hat ihren Ordner:
`backend/`, `frontend/` und `postgres/`, ab dem Modul Helm zusätzlich
`helm-charts/`. Die Dateien darin werden von Übung zu Übung **fortgeschrieben** – das
Deployment des Backends aus der ersten Übung ist dasselbe, das in der Übung zu den
Health Checks seine Probes bekommt. Der Branch einer Übung enthält deshalb den
vollständigen Stand danach; anwenden lässt er sich je Komponente:

```bash
kubectl apply -f backend
```

## Hostnamen

Die Ingresse tragen die Hostnamen für **Minikube** (`recipes-backend.127.0.0.1.nip.io`,
`recipes-frontend.127.0.0.1.nip.io`). Arbeitest Du im bereitgestellten Cluster, gelten dort
andere Hostnamen – welche, steht in der Schulungsumgebung; trag sie im Ingress und in der
Adresse des Backends im Frontend ein.

## OpenShift

Die Lösungen des Schwesterkurses für OpenShift liegen in
[`code-template-openshift-basics`](https://github.com/atvantage-academy/code-template-openshift-basics) – gleiche Übungen,
gleiche Ordner, anderer Zugang von außen. Ändert sich eine Übung beider Kurse, werden
beide Repos nachgezogen.

## Was hier nicht liegt

Zugangsdaten, Registry-Konten, kundenspezifische Adressen. Das Passwort der Datenbank
(`recipes-secret-pw`) ist Kursmaterial und ausdrücklich keine Empfehlung.

Die Übung „Erste Schritte mit kubectl“ hat keine Musterlösung – in ihr entsteht keine
Datei. Die Übung „Eine PostgreSQL-Datenbank bereitstellen“ hat ihre Lösung zusätzlich
aufdeckbar in der Übung selbst.
