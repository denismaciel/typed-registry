from typing import Final, assert_type

from typed_registry import OptionalToken, ServiceRegistry, ServiceToken


class EventBus:
    pass


class Settings:
    pass


class Mailer:
    pass


class Services:
    event_bus: Final = ServiceToken[EventBus]()
    settings: Final = ServiceToken[Settings]("platform.settings")
    mailer: Final = OptionalToken[Mailer]()


def typecheck_registry() -> None:
    registry = ServiceRegistry()
    event_bus_token = ServiceToken[EventBus]("event_bus")
    settings_token = ServiceToken[Settings]("settings")
    mailer_token = OptionalToken[Mailer]("mailer")

    event_bus_token.register(registry, EventBus())
    settings_token.register(registry, Settings())
    mailer_token.register(registry, Mailer())

    Services.event_bus.register(registry, EventBus())
    Services.event_bus.override(registry, EventBus())
    Services.settings.register(registry, Settings())
    Services.mailer.register(registry, Mailer())

    assert_type(registry.get(event_bus_token), EventBus)
    assert_type(registry.get(settings_token), Settings)
    assert_type(registry.get(mailer_token), Mailer | None)
    assert_type(registry.get(Services.event_bus), EventBus)
    assert_type(registry.get(Services.settings), Settings)
    assert_type(registry.get(Services.mailer), Mailer | None)
    assert_type(registry.get_optional(Services.event_bus), EventBus | None)
    assert_type(registry.get_optional(Services.mailer), Mailer | None)
    assert_type(registry.copy(), ServiceRegistry)
    assert_type(registry.frozen, bool)
    assert_type(Services.event_bus in registry, bool)
