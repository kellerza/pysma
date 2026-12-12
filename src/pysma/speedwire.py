r"""SMA Speedwire energy meter support (SMA Energy Meter and Sunny Home Manager 2.0).

SMA Energy Meters and the Sunny Home Manager 2.0 push a measurement telegram
about once per second to the Speedwire multicast group 239.12.255.254 on UDP
port 9522. There is no request/response: a client joins the group and decodes
what arrives. One network can carry telegrams from several meters, told apart
by their serial number.

Telegram layout (all values big endian):

- 0..3: ``SMA\0`` magic
- 12..13: payload length, the data ends at this value + 16
- 16..17: protocol id, 0x6069 for energy meter data
- 18..19: SUSy ID (device type), e.g. 270 Energy Meter, 349 Energy Meter 2.0,
  372 Sunny Home Manager 2.0
- 20..23: serial number
- 24..27: milliseconds since device start
- 28..: OBIS records ``channel (u16), type (u8), tariff (u8), value``

Record types: 4 is an actual value (u32), 8 is a counter (u64, in Ws for
energy), 0 with channel 0x9000 is the software version. Total values use
channels 1..14, phase L1/L2/L3 use the same channel plus 20/40/60.
"""

import asyncio
import logging
import socket
import struct
from collections.abc import Callable, Iterable
from dataclasses import dataclass, field
from typing import override

from .exceptions import SmaConnectionException

_LOGGER = logging.getLogger(__name__)

SPEEDWIRE_MCAST_GROUP = "239.12.255.254"
SPEEDWIRE_PORT = 9522
SPEEDWIRE_MAGIC = b"SMA\x00"

PROTOCOL_EM_DATA = 0x6069
"""Protocol id of energy meter data. Inverters use other ids, e.g. 0x6065."""

SUSY_ID_ENERGY_METER = 270
SUSY_ID_ENERGY_METER_2 = 349
SUSY_ID_HOME_MANAGER_2 = 372

_OFFSET_LENGTH = 12
_OFFSET_PROTOCOL = 16
_OFFSET_SUSY_ID = 18
_OFFSET_SERIAL = 20
_OFFSET_TIMESTAMP = 24
_OFFSET_RECORDS = 28

_TYPE_ACTUAL = 0x04
_TYPE_COUNTER = 0x08
_TYPE_VERSION = 0x00
_CHANNEL_VERSION = 0x9000

_PHASES = ("L1", "L2", "L3")
_PHASE_CHANNEL_OFFSET = 20

# Channel within a block -> (key, divisor). Actual power values are in 0.1 W
# (var, VA), power factor, voltage and current in 0.001 units.
_ACTUAL_CHANNELS: dict[int, tuple[str, int]] = {
    1: ("power_import", 10),
    2: ("power_export", 10),
    3: ("reactive_power_import", 10),
    4: ("reactive_power_export", 10),
    9: ("apparent_power_import", 10),
    10: ("apparent_power_export", 10),
    13: ("power_factor", 1000),
}
_TOTAL_ONLY_ACTUAL_CHANNELS: dict[int, tuple[str, int]] = {
    14: ("frequency", 1000),
}
_PHASE_ONLY_ACTUAL_CHANNELS: dict[int, tuple[str, int]] = {
    11: ("current", 1000),
    12: ("voltage", 1000),
}
# Counters are in watt seconds (or var / VA seconds), reported in kWh (kvarh, kVAh).
_COUNTER_CHANNELS: dict[int, str] = {
    1: "energy_import",
    2: "energy_export",
    3: "reactive_energy_import",
    4: "reactive_energy_export",
    9: "apparent_energy_import",
    10: "apparent_energy_export",
}
_WS_PER_KWH = 3_600_000


@dataclass(slots=True)
class EnergyMeterTelegram:
    """A decoded energy meter / Sunny Home Manager 2.0 data telegram.

    ``values`` maps keys such as ``power_import`` (W), ``energy_export`` (kWh),
    ``frequency`` (Hz) or ``L1_voltage`` (V) to their value. ``power_net`` and
    ``L1_power_net`` etc. are import minus export. A key is missing if the
    device did not send that channel.
    """

    susy_id: int
    serial: int
    timestamp: int
    software_version: str | None = None
    values: dict[str, float] = field(default_factory=dict)


def parse_telegram(data: bytes) -> EnergyMeterTelegram | None:
    """Decode a Speedwire energy meter data telegram.

    Return None if the datagram is not an energy meter telegram, e.g. one
    from an inverter. Unknown channels are skipped and a truncated record
    ends decoding, keeping the values read so far.
    """
    if len(data) < _OFFSET_RECORDS or not data.startswith(SPEEDWIRE_MAGIC):
        return None
    (protocol,) = struct.unpack_from(">H", data, _OFFSET_PROTOCOL)
    if protocol != PROTOCOL_EM_DATA:
        return None

    (payload_length,) = struct.unpack_from(">H", data, _OFFSET_LENGTH)
    end = min(payload_length + 16, len(data))
    susy_id, serial, timestamp = struct.unpack_from(">HII", data, _OFFSET_SUSY_ID)
    telegram = EnergyMeterTelegram(susy_id=susy_id, serial=serial, timestamp=timestamp)

    pos = _OFFSET_RECORDS
    while pos + 4 <= end:
        channel, rec_type = struct.unpack_from(">HB", data, pos)
        if rec_type == _TYPE_COUNTER:
            if pos + 12 > end:
                break
            (raw,) = struct.unpack_from(">Q", data, pos + 4)
            _store(telegram.values, channel, raw, _counter_key)
            pos += 12
            continue
        if pos + 8 > end:
            break
        if rec_type == _TYPE_ACTUAL:
            (raw,) = struct.unpack_from(">I", data, pos + 4)
            _store(telegram.values, channel, raw, _actual_key)
        elif rec_type == _TYPE_VERSION and channel == _CHANNEL_VERSION:
            major, minor, build, release = data[pos + 4 : pos + 8]
            telegram.software_version = f"{major}.{minor}.{build}.{chr(release)}"
        elif channel == 0 and rec_type == 0:
            break  # end of data marker
        pos += 8

    _add_net_power(telegram.values)
    return telegram


def _actual_key(channel: int, phase: str | None) -> tuple[str, int] | None:
    """Return the key and divisor of an actual value channel."""
    if channel in _ACTUAL_CHANNELS:
        return _ACTUAL_CHANNELS[channel]
    if phase is None:
        return _TOTAL_ONLY_ACTUAL_CHANNELS.get(channel)
    return _PHASE_ONLY_ACTUAL_CHANNELS.get(channel)


def _counter_key(channel: int, _phase: str | None) -> tuple[str, int] | None:
    """Return the key and divisor of a counter channel."""
    if channel in _COUNTER_CHANNELS:
        return _COUNTER_CHANNELS[channel], _WS_PER_KWH
    return None


def _store(
    values: dict[str, float],
    channel: int,
    raw: int,
    lookup: Callable[[int, str | None], tuple[str, int] | None],
) -> None:
    """Scale a raw value and store it under its (phase prefixed) key."""
    phase: str | None = None
    block, offset = divmod(channel, _PHASE_CHANNEL_OFFSET)
    if 1 <= block <= len(_PHASES) and offset:
        phase = _PHASES[block - 1]
        channel = offset
    elif block:
        return
    if (spec := lookup(channel, phase)) is None:
        return
    key, divisor = spec
    values[f"{phase}_{key}" if phase else key] = raw / divisor


def _add_net_power(values: dict[str, float]) -> None:
    """Add import minus export power for the total and each phase."""
    for prefix in ("", *(f"{phase}_" for phase in _PHASES)):
        imp = values.get(f"{prefix}power_import")
        exp = values.get(f"{prefix}power_export")
        if imp is not None and exp is not None:
            values[f"{prefix}power_net"] = imp - exp


class _SpeedwireProtocol(asyncio.DatagramProtocol):
    """Datagram protocol that passes decoded telegrams to a callback."""

    def __init__(self, callback: Callable[[EnergyMeterTelegram], None]) -> None:
        self._callback = callback

    @override
    def datagram_received(self, data: bytes, addr: tuple[str, int]) -> None:
        """Decode an incoming datagram and pass it on."""
        try:
            telegram = parse_telegram(data)
        except struct.error:
            _LOGGER.debug("Malformed Speedwire telegram from %s", addr)
            return
        if telegram is not None:
            self._callback(telegram)


def _create_multicast_socket(source_ips: Iterable[str]) -> socket.socket:
    """Create a UDP socket joined to the Speedwire group on each IPv4 address.

    Raise OSError if no address accepts the membership.
    """
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM, socket.IPPROTO_UDP)
    try:
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        if hasattr(socket, "SO_REUSEPORT"):
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEPORT, 1)
        sock.bind(("", SPEEDWIRE_PORT))
        joined = 0
        for ip in source_ips:
            membership = struct.pack(
                "4s4s", socket.inet_aton(SPEEDWIRE_MCAST_GROUP), socket.inet_aton(ip)
            )
            try:
                sock.setsockopt(socket.IPPROTO_IP, socket.IP_ADD_MEMBERSHIP, membership)
            except OSError as err:
                _LOGGER.debug("Cannot join the Speedwire group on %s: %s", ip, err)
                continue
            joined += 1
        if not joined:
            raise OSError("Cannot join the Speedwire multicast group on any interface")
        sock.setblocking(False)
    except OSError:
        sock.close()
        raise
    return sock


async def async_listen(
    callback: Callable[[EnergyMeterTelegram], None],
    source_ips: Iterable[str] | None = None,
) -> asyncio.DatagramTransport:
    """Listen for energy meter telegrams and pass each one to ``callback``.

    ``source_ips`` are the local IPv4 addresses whose interfaces join the
    multicast group. The default lets the OS pick one interface, so pass all
    addresses on a host with several networks. The caller must close the
    returned transport. Raise SmaConnectionException if the port cannot be
    bound or no interface can join the group.
    """
    ips = list(source_ips) if source_ips is not None else ["0.0.0.0"]
    try:
        sock = _create_multicast_socket(ips)
    except OSError as err:
        raise SmaConnectionException(
            f"Cannot listen for Speedwire telegrams: {err}"
        ) from err
    loop = asyncio.get_running_loop()
    transport, _ = await loop.create_datagram_endpoint(
        lambda: _SpeedwireProtocol(callback), sock=sock
    )
    return transport


async def async_discover(
    duration: float = 3.0,
    source_ips: Iterable[str] | None = None,
) -> dict[int, EnergyMeterTelegram]:
    """Listen for ``duration`` seconds and return the last telegram per serial.

    Meters send about once per second, so a few seconds find all of them.
    """
    found: dict[int, EnergyMeterTelegram] = {}

    def _on_telegram(telegram: EnergyMeterTelegram) -> None:
        found[telegram.serial] = telegram

    transport = await async_listen(_on_telegram, source_ips)
    try:
        await asyncio.sleep(duration)
    finally:
        transport.close()
    return found
