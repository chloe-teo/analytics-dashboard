# Architecture and coding rules

- Follow the existing architecture and layering patterns in this repository.
- Keep business logic in the appropriate service/domain layer, not in controllers or endpoints, handlers, UI components, or data-access code.
- Do not introduce new architectural patterns unless explicitly requested.
- Prefer small, focused changes that match the surrounding codebase style.

# Environment variables and configuration

- All required environment variables must be validated at application startup.
- If any required environment variable is missing, empty, or invalid, the application must fail fast with a clear error message and exit immediately.
- Do not add fallback defaults for required configuration.
- Only optional configuration may use sensible defaults, and those defaults must be explicit.

# Code quality

- Reuse existing utilities, helpers, and patterns where possible.
- Avoid unnecessary abstractions or extra layers.
- Keep changes minimal and consistent with the current repository conventions.
- If a request conflicts with these rules, ask for clarification before proceeding.