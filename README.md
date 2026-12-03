# Musterlösungen · Kubernetes- und OpenShift-Grundlagen

Dieses Repository hält die **Musterlösungen** zu den Übungen der Schulungen
„Kubernetes – Grundlagen für Entwickler“ und „OpenShift – Grundlagen für Entwickler“
der ATVANTAGE Academy. Die Übungen selbst stehen in den Lernenden-Unterlagen:
[Kubernetes](https://atvantage-academy.github.io/training-material-container-technologies/kubernetes-grundlagen/)
und [OpenShift](https://atvantage-academy.github.io/training-material-container-technologies/openshift-grundlagen/).

**Sieh hier erst nach, wenn Du es selbst versucht hast.** Der Wert einer Übung
liegt im Suchen, nicht im Ergebnis – und im Kurs wird nach dem Weg gefragt, nicht
nach der Lösung.

## Die Lösungen stehen in den Pull Requests

Zu jeder Übung gehört ein Branch `loesung/«übung»` und ein Pull Request. Er baut auf
dem der vorherigen Übung auf, und sein Diff zeigt genau das, was **diese eine** Übung
hinzufügt.

➜ [Alle Lösungen ansehen](https://github.com/atvantage-academy/code-template-kubernetes-basics/pulls)

Dieselben Lösungen gibt es als Seiten – je Pull Request eine Version mit Dateibaum und
Diff, für Kubernetes und OpenShift. Sie sind auch dort erreichbar, wo github.com gesperrt ist:

➜ [Musterlösungen als Seiten](https://atvantage-academy.github.io/code-template-kubernetes-basics/)

Gebaut werden sie aus den offenen Pull Requests (`.github/workflows/pages.yml`,
Generator unter `.github/pages/`) – bei jedem Push auf `main`, bei jeder Änderung an einem
Pull Request und von Hand mit `gh workflow run pages.yml`. Die lokale Vorschau beschreibt
[`.github/pages/README-local.md`](.github/pages/README-local.md).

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

## Kubernetes und OpenShift

Die Kette der `loesung/…`-Branches ist die **Kubernetes**-Fassung. Zu jedem Branch
gibt es einen Ableger `loesung/«übung»-openshift` mit genau einem Commit: **Route statt
Ingress** und die Adresse des Backends mit `https`. Alles andere ist auf beiden
Plattformen gleich. Der Pull Request eines Ablegers geht gegen den Kubernetes-Branch –
sein Diff zeigt also genau den Unterschied der Plattformen.

Auf OpenShift heißt das Werkzeug `oc` statt `kubectl`; die Befehle selbst sind gleich.

## Hostnamen

Die Ingresse tragen die Hostnamen für **Minikube** (`recipes-backend.127.0.0.1.nip.io`,
`recipes-frontend.127.0.0.1.nip.io`). Im bereitgestellten Cluster gelten die Namen nach
dem Schema der Schulungsumgebung – trag sie dort ein. Auf OpenShift vergibt der Cluster
den Hostnamen der Route selbst; die Adresse des Backends im Frontend steht deshalb als
Platzhalter `<backend-host>` da.

## Was hier nicht liegt

Zugangsdaten, Registry-Konten, kundenspezifische Adressen. Das Passwort der Datenbank
(`recipes-secret-pw`) ist Kursmaterial und ausdrücklich keine Empfehlung.

Die Übung „Erste Schritte mit kubectl“ hat keine Musterlösung – in ihr entsteht keine
Datei. Die Übung „Eine PostgreSQL-Datenbank bereitstellen“ hat ihre Lösung zusätzlich
aufdeckbar in der Übung selbst.
