# Oscar
A movie listing platform, focused on clean UI and self hosted model.

# Backend Architecture

```
backend/
├── api/        # HTTP / routes
├── models/     # data models for validation
├── schemas/    # database schemas
├── service/    # Application logic
├── repos/      # Database access
├── db/         # DB connection / Base
├── logic/      # Scraping / processing
└── helpers/    # Shared utilities

                    ┌──────────────────┐
                    │      Client      │
                    └────────┬─────────┘
                             │
                             ▼
                    ┌──────────────────┐
                    │       API        │
                    │   FastAPI/Flask  │
                    └────────┬─────────┘
                             │
                ┌────────────┴────────────┐
                │                         │
                ▼                         ▼
         ┌──────────────┐         ┌──────────────┐
         │   Backend    │         │    Logic     │
         │              │         │              │
         │              │         │  Scraping    │
         │ services     │◄────────│  Processing  │
         │ repos        │         │              │
         │ db           │         │              │
         └──────┬───────┘         └──────────────┘
                │
                ▼
          ┌───────────┐
          │ Database  │
          └───────────┘
```


# Working Structure

```
                    ┌──────────┐
                    │  Client  │
                    └────┬─────┘
                         │
                         ▼
                    ┌──────────┐
                    │   API    │
                    └────┬─────┘
                         │
                         ▼
                    ┌──────────┐
                    │  Models  │
                    │ Pydantic │
                    └────┬─────┘
                         │
                         ▼
                    ┌──────────┐
                    │ Service  │
                    └────┬─────┘
                         │
                  ┌──────┴──────┐
                  ▼             ▼
             ┌─────────┐   ┌─────────┐
             │  Logic  │   │  Repos  │
             │ Scraping│   └────┬────┘
             └────┬────┘        │
                  │             ▼
                  │        ┌──────────┐
                  │        │ Schemas  │
                  │        │SQLAlchemy│
                  │        └────┬─────┘
                  │             │
                  │             ▼
                  │        ┌──────────┐
                  │        │    DB    │
                  │        └──────────┘
                  │
                  ▼
             External Sources
```
