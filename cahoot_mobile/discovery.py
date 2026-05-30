"""Optional LAN mDNS discovery."""

from __future__ import annotations

from dataclasses import dataclass


class DiscoveryUnavailable(RuntimeError):
    pass


@dataclass(frozen=True)
class DiscoveredServer:
    name: str
    host: str
    port: int

    @property
    def url(self) -> str:
        return f"ws://{self.host}:{self.port}/ws/operator"


def discover(timeout_s: float = 2.0) -> list[DiscoveredServer]:
    try:
        from zeroconf import ServiceBrowser, ServiceListener, Zeroconf
    except ImportError as exc:
        raise DiscoveryUnavailable("install cahoot-mobile[discovery] for mDNS discovery") from exc

    found: list[DiscoveredServer] = []

    class Listener(ServiceListener):  # type: ignore[misc]
        def add_service(self, zc: Zeroconf, type_: str, name: str) -> None:
            info = zc.get_service_info(type_, name)
            if info is None:
                return
            addresses = info.parsed_scoped_addresses()
            if addresses:
                found.append(DiscoveredServer(name=name, host=addresses[0], port=info.port))

        def update_service(self, zc: Zeroconf, type_: str, name: str) -> None:
            self.add_service(zc, type_, name)

        def remove_service(self, zc: Zeroconf, type_: str, name: str) -> None:
            return None

    import time

    zc = Zeroconf()
    try:
        ServiceBrowser(zc, "_cahoot._tcp.local.", Listener())
        time.sleep(timeout_s)
        return found
    finally:
        zc.close()
