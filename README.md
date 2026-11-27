# typed-registry

A tiny, zero-dependency, fully typed service registry for Python — ~35 lines of code, no casts.

```python
event_bus = registry.get(Services.event_bus)  # type checker knows: EventBus
```

## Why

Most service locators key services by string or class and hand back `Any`, forcing `cast(...)` at every call site. `typed-registry` keys services by **typed tokens** instead. Each token carries the type of the service it names:

- `registry.get(token)` returns the exact type, inferred by MyPy, ty, and Zuban.
- `token.register(registry, value)` rejects values of the wrong type at type-check time.
- Two tokens with the same name never collide, because tokens compare by identity.

## Install

Requires Python 3.14+.

```sh
uv add typed-registry
```

## Quick start

Declare a catalogue of tokens owned by your application:

```python
from typing import Final

from typed_registry import ServiceToken


class Services:
    event_bus: Final = ServiceToken[EventBus]("platform.event_bus")
    settings: Final = ServiceToken[Settings]("platform.settings")
```

Wire concrete services in your composition root:

```python
from typed_registry import ServiceRegistry

registry = ServiceRegistry()
Services.settings.register(registry, Settings.from_env())
Services.event_bus.register(registry, EventBus())
```

Resolve them where you assemble the rest of the application:

```python
event_bus = registry.get(Services.event_bus)  # EventBus
settings = registry.get(Services.settings)    # Settings
```

Type mismatches fail before your code runs:

```python
Services.event_bus.register(registry, Settings())
# error: Argument 2 to "register" of "ServiceToken" has incompatible type "Settings"; expected "EventBus"
```

Requesting an unregistered token raises `MissingServiceError` (a `LookupError` subclass) exposing `service_name`:

```python
from typed_registry import MissingServiceError

try:
    registry.get(Services.event_bus)
except MissingServiceError as error:
    print(error.service_name)  # "platform.event_bus"
```

## Testing

Registering a token again replaces its value, so tests can reuse production wiring and swap in a fake for a single service — still type-checked against the token:

```python
registry = build_registry()
Services.event_bus.register(registry, FakeEventBus())
```

## Design notes

`typed-registry` belongs in the **composition root** — the single place where an application builds its object graph. Keep the registry there and pass narrow dependencies into domain code as plain arguments.

Deliberate non-features:

- **No autowiring or reflection.** Construct services yourself, in order.
- **No scopes or lifecycles.** Create one registry per scope if needed.
- **No global registry.** Instantiate and pass `ServiceRegistry` explicitly.

## API

| Name | Description |
| --- | --- |
| `ServiceToken[T](name)` | Typed, identity-compared key (`name` is used only in error messages). |
| `ServiceToken.register(registry, service)` | Store `service: T`, replacing any previous value. |
| `ServiceRegistry.get(token) -> T` | Resolve a service, or raise `MissingServiceError`. |
| `MissingServiceError` | `LookupError` subclass with a `service_name` attribute. |

## Development

See [docs/development.md](docs/development.md) for local setup, checks, and release procedures.

## License

MIT. See [LICENSE](LICENSE).
