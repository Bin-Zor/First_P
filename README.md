# PeopleDesk — Employee Management System

A compact full-stack portfolio demo for employee administration, built with C# / ASP.NET Core (.NET 10), a REST API and a responsive German-language web UI. No external NuGet or JavaScript packages are required.

## Deutsch

- Mitarbeitende anlegen, bearbeiten, löschen und suchen (CRUD).
- Übersicht über Mitarbeitende und Abteilungen.
- Serverseitige Eingabevalidierung und HTTP-Statuscodes.
- Lokale JSON-Persistenz mit synchronisierten Schreibzugriffen.
- Responsive Oberfläche ohne JavaScript-Framework.

### Starten

Voraussetzungen: .NET 10 SDK; Python 3 optional für den Smoke-Test.

    dotnet restore
    dotnet run --urls http://127.0.0.1:5080

Im Browser http://127.0.0.1:5080 öffnen.

In einem zweiten Terminal:

    python tests/smoke.py

Der Test erstellt einen Demo-Datensatz, prüft CRUD und Validierung und entfernt ihn wieder.

### Automatische Tests und Download

[GitHub Actions](https://github.com/Bin-Zor/First_P/actions) builds, publishes and tests the application. A successful run includes the **PeopleDesk-portable** artifact. See [Startanleitung](docs/RUN.md) and [Qualitätssicherung](docs/QUALITY.md).

## English

PeopleDesk separates HTTP endpoints, input validation, persistence and the web UI. Data is saved in App_Data/employees.json, excluded from Git. The project is intended as a local learning demo, not a production HR system.

### API

| Method | Path | Success |
| --- | --- | --- |
| GET | /api/employees | 200 |
| GET | /api/employees/{id} | 200 |
| POST | /api/employees | 201 |
| PUT | /api/employees/{id} | 200 |
| DELETE | /api/employees/{id} | 204 |

Invalid input returns 400; missing records return 404.

### Architecture

Browser (HTML/CSS/JS) → ASP.NET Core Minimal API → EmployeeStore → JSON file.

### Limitations

No authentication, authorization, database migrations, or multi-instance coordination. Use only synthetic data and keep the service on localhost. A production deployment would require access control, HTTPS, a relational database, auditing and privacy safeguards. The initial GitHub Actions build and smoke test passed. Expanded integration and browser checks run in CI; consult the latest run for its actual result.

This portfolio demo was developed with AI assistance; review and understand the implementation before presenting it.
