from typing import Final

import pytest

from typed_registry import (
    DuplicateServiceError,
    FrozenRegistryError,
    MissingServiceError,
    OptionalToken,
    ServiceRegistry,
    ServiceToken,
)


class EventBus:
    pass


class Mailer:
    pass


class Services:
    event_bus: Final = ServiceToken[EventBus]()
    mailer: Final = OptionalToken[Mailer]()
    named: Final = ServiceToken[EventBus]("custom.event_bus")


def test_registers_and_resolves_by_token_identity() -> None:
    first = ServiceToken[EventBus]("event_bus")
    same_name = ServiceToken[EventBus]("event_bus")
    registry = ServiceRegistry()
    event_bus = EventBus()

    first.register(registry, event_bus)

    assert first in registry
    assert same_name not in registry
    assert registry.get(first) is event_bus
    assert registry.get_optional(first) is event_bus
    assert registry.get_optional(same_name) is None
    with pytest.raises(MissingServiceError) as exc_info:
        registry.get(same_name)
    assert exc_info.value.service_name == "event_bus"


def test_duplicate_register_raises_and_override_replaces() -> None:
    token = ServiceToken[EventBus]("event_bus")
    registry = ServiceRegistry()
    first = EventBus()
    replacement = EventBus()

    token.register(registry, first)
    with pytest.raises(DuplicateServiceError) as exc_info:
        token.register(registry, replacement)
    assert exc_info.value.service_name == "event_bus"
    assert registry.get(token) is first

    token.override(registry, replacement)
    assert registry.get(token) is replacement

    token.unregister(registry)
    assert token not in registry
    token.unregister(registry)


def test_optional_token_returns_none_when_unregistered() -> None:
    registry = ServiceRegistry()
    assert Services.mailer not in registry
    assert registry.get(Services.mailer) is None
    assert registry.get_optional(Services.mailer) is None

    mailer = Mailer()
    Services.mailer.register(registry, mailer)
    assert Services.mailer in registry
    assert registry.get(Services.mailer) is mailer


def test_set_name_derives_qualified_name_when_omitted() -> None:
    assert Services.event_bus.name == "Services.event_bus"
    assert Services.mailer.name == "Services.mailer"
    assert Services.named.name == "custom.event_bus"
    assert isinstance(Services.event_bus, ServiceToken)
    assert not isinstance(Services.event_bus, OptionalToken)
    assert isinstance(Services.mailer, OptionalToken)
    assert not isinstance(Services.mailer, ServiceToken)


def test_freeze_blocks_mutations_and_copy_returns_mutable_clone() -> None:
    registry = ServiceRegistry()
    bus = EventBus()
    Services.event_bus.register(registry, bus)
    assert registry.frozen is False

    registry.freeze()
    assert registry.frozen is True

    with pytest.raises(FrozenRegistryError):
        Services.mailer.register(registry, Mailer())
    with pytest.raises(FrozenRegistryError):
        Services.event_bus.override(registry, EventBus())
    with pytest.raises(FrozenRegistryError):
        Services.event_bus.unregister(registry)

    clone = registry.copy()
    assert clone.frozen is False
    assert clone.get(Services.event_bus) is bus

    replacement = EventBus()
    Services.event_bus.override(clone, replacement)
    assert clone.get(Services.event_bus) is replacement
    assert registry.get(Services.event_bus) is bus
