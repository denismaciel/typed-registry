"""Typed runtime service composition primitives."""

from __future__ import annotations

from dataclasses import dataclass
from typing import cast, overload


class MissingServiceError(LookupError):
    def __init__(self, service_name: str) -> None:
        super().__init__(f"service is not registered: {service_name}")
        self.service_name = service_name


class DuplicateServiceError(ValueError):
    def __init__(self, service_name: str) -> None:
        super().__init__(f"service is already registered: {service_name}")
        self.service_name = service_name


class FrozenRegistryError(RuntimeError):
    def __init__(self) -> None:
        super().__init__("service registry is frozen")


@dataclass(frozen=True, slots=True, eq=False)
class _Token[T]:
    name: str = ""

    def __set_name__(self, owner: type[object], name: str) -> None:
        if not self.name:
            object.__setattr__(self, "name", f"{owner.__name__}.{name}")

    def register(self, registry: ServiceRegistry, service: T) -> None:
        registry._register(self, service)

    def override(self, registry: ServiceRegistry, service: T) -> None:
        registry._override(self, service)

    def unregister(self, registry: ServiceRegistry) -> None:
        registry._unregister(self)


@dataclass(frozen=True, slots=True, eq=False)
class ServiceToken[T](_Token[T]):
    pass


@dataclass(frozen=True, slots=True, eq=False)
class OptionalToken[T](_Token[T]):
    pass


class ServiceRegistry:
    def __init__(self) -> None:
        self._services: dict[object, object] = {}
        self._frozen = False

    @property
    def frozen(self) -> bool:
        return self._frozen

    def freeze(self) -> None:
        self._frozen = True

    def copy(self) -> ServiceRegistry:
        clone = ServiceRegistry()
        clone._services = dict(self._services)
        return clone

    def _ensure_mutable(self) -> None:
        if self._frozen:
            raise FrozenRegistryError()

    def _register[T](self, token: _Token[T], service: T) -> None:
        self._ensure_mutable()
        if token in self._services:
            raise DuplicateServiceError(token.name)
        self._services[token] = service

    def _override[T](self, token: _Token[T], service: T) -> None:
        self._ensure_mutable()
        self._services[token] = service

    def _unregister[T](self, token: _Token[T]) -> None:
        self._ensure_mutable()
        self._services.pop(token, None)

    def __contains__(self, token: object) -> bool:
        return token in self._services

    @overload
    def get[T](self, token: ServiceToken[T]) -> T: ...

    @overload
    def get[T](self, token: OptionalToken[T]) -> T | None: ...

    def get[T](self, token: ServiceToken[T] | OptionalToken[T]) -> T | None:
        if isinstance(token, OptionalToken):
            return self.get_optional(token)
        try:
            service = self._services[token]
        except KeyError:
            raise MissingServiceError(token.name) from None
        return cast(T, service)

    def get_optional[T](self, token: _Token[T]) -> T | None:
        if token not in self._services:
            return None
        return cast(T, self._services[token])
