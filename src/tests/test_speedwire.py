"""Test the Speedwire energy meter support."""

import asyncio
import socket
import struct
from unittest.mock import MagicMock, patch

import pytest

from pysma import SmaConnectionException
from pysma.speedwire import (
    SPEEDWIRE_PORT,
    SUSY_ID_HOME_MANAGER_2,
    EnergyMeterTelegram,
    _create_multicast_socket,
    _SpeedwireProtocol,
    async_discover,
    async_listen,
    parse_telegram,
)

# Same channel layout as a telegram captured from a Sunny Home Manager 2.0,
# with invented values and serial number.
HOME_MANAGER_2 = bytes.fromhex(
    "534d4100000402a000000001024c0010"  # "SMA\0", tag 0x02a0, group 1, length, tag 0x0010
    "60690174715289870001e240"  # protocol 0x6069, SUSy ID 372, serial, timestamp
    "0001040000001388"  # ch 1: power import 500 W
    "000108000000000861c46800"  # ch 1: power import counter 10000 kWh
    "0002040000000000"  # ch 2: power export 0 W
    "0002080000000010c388d000"  # ch 2: power export counter 20000 kWh
    "0003040000000000"  # ch 3: reactive import 0 var
    "0003080000000000d693a400"  # ch 3: reactive import counter 1000 kvarh
    "00040400000009c4"  # ch 4: reactive export 250 var
    "000408000000000283baec00"  # ch 4: reactive export counter 3000 kvarh
    "00090400000015e0"  # ch 9: apparent import 560 VA
    "000908000000000a0eebb000"  # ch 9: apparent import counter 12000 kVAh
    "000a040000000000"  # ch 10: apparent export 0 VA
    "000a080000000014f46b0400"  # ch 10: apparent export counter 25000 kVAh
    "000d04000000037d"  # ch 13: power factor 0.893
    "000e04000000c35c"  # ch 14: frequency 50.012 Hz
    "00150400000007d0"  # ch 21: L1 power import 200 W
    "001508000000000283baec00"  # ch 21: L1 power import counter 3000 kWh
    "0016040000000000"  # ch 22: L1 power export 0 W
    "0016080000000005de097c00"  # ch 22: L1 power export counter 7000 kWh
    "0017040000000000"  # ch 23: L1 reactive import 0 var
    "0017080000000000405f7e00"  # ch 23: L1 reactive import counter 300 kvarh
    "0018040000000320"  # ch 24: L1 reactive export 80 var
    "0018080000000000d693a400"  # ch 24: L1 reactive export counter 1000 kvarh
    "001d040000000898"  # ch 29: L1 apparent import 220 VA
    "001d0800000000035a4e9000"  # ch 29: L1 apparent import counter 4000 kVAh
    "001e040000000000"  # ch 30: L1 apparent export 0 VA
    "001e080000000006b49d2000"  # ch 30: L1 apparent export counter 8000 kVAh
    "001f040000000384"  # ch 31: L1 current 0.9 A
    "0020040000038270"  # ch 32: L1 voltage 230 V
    "0021040000000384"  # ch 33: L1 power factor 0.9
    "00290400000005dc"  # ch 41: L2 power import 150 W
    "0029080000000002ef04be00"  # ch 41: L2 power import counter 3500 kWh
    "002a040000000000"  # ch 42: L2 power export 0 W
    "002a08000000000572bfaa00"  # ch 42: L2 power export counter 6500 kWh
    "002b040000000000"  # ch 43: L2 reactive import 0 var
    "002b0800000000004b1a1300"  # ch 43: L2 reactive import counter 350 kvarh
    "002c040000000384"  # ch 44: L2 reactive export 90 var
    "002c080000000000d693a400"  # ch 44: L2 reactive export counter 1000 kvarh
    "00310400000006a4"  # ch 49: L2 apparent import 170 VA
    "00310800000000035a4e9000"  # ch 49: L2 apparent import counter 4000 kVAh
    "0032040000000000"  # ch 50: L2 apparent export 0 VA
    "00320800000000071fe6f200"  # ch 50: L2 apparent export counter 8500 kVAh
    "00330400000002bc"  # ch 51: L2 current 0.7 A
    "0034040000038658"  # ch 52: L2 voltage 231 V
    "0035040000000370"  # ch 53: L2 power factor 0.88
    "003d0400000005dc"  # ch 61: L3 power import 150 W
    "003d080000000002ef04be00"  # ch 61: L3 power import counter 3500 kWh
    "003e040000000000"  # ch 62: L3 power export 0 W
    "003e08000000000572bfaa00"  # ch 62: L3 power export counter 6500 kWh
    "003f040000000000"  # ch 63: L3 reactive import 0 var
    "003f0800000000004b1a1300"  # ch 63: L3 reactive import counter 350 kvarh
    "0040040000000320"  # ch 64: L3 reactive export 80 var
    "0040080000000000d693a400"  # ch 64: L3 reactive export counter 1000 kvarh
    "00450400000006a4"  # ch 69: L3 apparent import 170 VA
    "00450800000000035a4e9000"  # ch 69: L3 apparent import counter 4000 kVAh
    "0046040000000000"  # ch 70: L3 apparent export 0 VA
    "00460800000000071fe6f200"  # ch 70: L3 apparent export counter 8500 kVAh
    "004704000000028a"  # ch 71: L3 current 0.65 A
    "004804000003807c"  # ch 72: L3 voltage 229.5 V
    "004904000000037a"  # ch 73: L3 power factor 0.89
    "9000000002140452"  # ch 0x9000: software version 2.20.4.R
    "00000000"  # end of data
)
SERIAL = 1901234567


def _actual(channel: int, raw: int) -> bytes:
    return struct.pack(">HBBI", channel, 4, 0, raw)


def _counter(channel: int, raw: int) -> bytes:
    return struct.pack(">HBBQ", channel, 8, 0, raw)


def _telegram(records: bytes, protocol: int = 0x6069, serial: int = SERIAL) -> bytes:
    header = b"SMA\x00" + struct.pack(">HHIHH", 4, 0x02A0, 1, len(records) + 12, 0x0010)
    return header + struct.pack(">HHII", protocol, 349, serial, 1000) + records


def test_parse_home_manager_telegram() -> None:
    """A Home Manager 2.0 telegram decodes to the expected values."""
    telegram = parse_telegram(HOME_MANAGER_2)

    assert telegram is not None
    assert telegram.susy_id == SUSY_ID_HOME_MANAGER_2
    assert telegram.serial == SERIAL
    assert telegram.software_version == "2.20.4.R"
    values = telegram.values
    assert values["power_import"] == pytest.approx(500.0)
    assert values["power_export"] == 0
    assert values["power_net"] == pytest.approx(500.0)
    assert values["reactive_power_export"] == pytest.approx(250.0)
    assert values["apparent_power_import"] == pytest.approx(560.0)
    assert values["power_factor"] == pytest.approx(0.893)
    assert values["frequency"] == pytest.approx(50.012)
    assert values["energy_import"] == pytest.approx(10000.0)
    assert values["energy_export"] == pytest.approx(20000.0)
    assert values["apparent_energy_export"] == pytest.approx(25000.0)
    assert values["L1_power_import"] == pytest.approx(200.0)
    assert values["L1_power_net"] == pytest.approx(200.0)
    assert values["L1_current"] == pytest.approx(0.9)
    assert values["L1_voltage"] == pytest.approx(230.0)
    assert values["L1_power_factor"] == pytest.approx(0.9)
    assert values["L2_voltage"] == pytest.approx(231.0)
    assert values["L3_voltage"] == pytest.approx(229.5)
    assert values["L3_energy_import"] == pytest.approx(3500.0)
    assert "L1_frequency" not in values
    assert "current" not in values


def test_parse_rejects_other_data() -> None:
    """Datagrams that are not energy meter telegrams return None."""
    assert parse_telegram(b"SMA\x00") is None
    assert parse_telegram(b"XYZ\x00" + HOME_MANAGER_2[4:]) is None
    assert parse_telegram(_telegram(_actual(1, 10), protocol=0x6065)) is None


def test_parse_skips_unknown_channels() -> None:
    """Unknown channels, record types and phase blocks are skipped."""
    telegram = parse_telegram(
        _telegram(
            _actual(99, 1)  # beyond the phases
            + _actual(40, 1)  # phase block without a channel
            + _actual(34, 1)  # frequency is not sent per phase
            + _actual(11, 1)  # current is not sent as a total
            + _counter(14, 1)  # no counter on this channel
            + struct.pack(">HBBI", 5, 7, 0, 1)  # unknown record type
            + _actual(2, 25)
        )
    )

    assert telegram is not None
    assert telegram.values == {"power_export": 2.5}
    assert telegram.software_version is None


def test_parse_stops_at_end_marker() -> None:
    """Records after the end of data marker are ignored."""
    telegram = parse_telegram(
        _telegram(_actual(1, 10) + struct.pack(">I", 0) + _actual(2, 10))
    )

    assert telegram is not None
    assert telegram.values == {"power_import": 1.0}


@pytest.mark.parametrize(
    "record", [_actual(2, 10)[:4], _actual(2, 10)[:6], _counter(1, 36_000)[:8]]
)
def test_parse_truncated_records(record: bytes) -> None:
    """A truncated record ends decoding and keeps the earlier values."""
    telegram = parse_telegram(_telegram(_actual(1, 10) + record))

    assert telegram is not None
    assert telegram.values == {"power_import": 1.0}


def test_parse_honours_payload_length() -> None:
    """Bytes after the announced payload length are not decoded."""
    data = bytearray(_telegram(_actual(1, 10)) + _actual(2, 10))
    telegram = parse_telegram(bytes(data))

    assert telegram is not None
    assert "power_export" not in telegram.values


def test_protocol_forwards_valid_telegrams() -> None:
    """The protocol passes decoded telegrams on and drops others."""
    received: list[EnergyMeterTelegram] = []
    protocol = _SpeedwireProtocol(received.append)

    protocol.datagram_received(HOME_MANAGER_2, ("192.0.2.1", SPEEDWIRE_PORT))
    protocol.datagram_received(b"garbage", ("192.0.2.1", SPEEDWIRE_PORT))
    with patch("pysma.speedwire.parse_telegram", side_effect=struct.error):
        protocol.datagram_received(HOME_MANAGER_2, ("192.0.2.1", SPEEDWIRE_PORT))

    assert [t.serial for t in received] == [SERIAL]


def test_socket_joins_group_on_each_address() -> None:
    """The socket joins the multicast group once per source address."""
    sock = MagicMock()
    with patch("socket.socket", return_value=sock):
        result = _create_multicast_socket(["192.0.2.10", "198.51.100.5"])

    assert result is sock
    sock.bind.assert_called_once_with(("", SPEEDWIRE_PORT))
    joins = [
        c.args[2]
        for c in sock.setsockopt.call_args_list
        if c.args[1] == socket.IP_ADD_MEMBERSHIP
    ]
    assert [j[4:] for j in joins] == [
        socket.inet_aton("192.0.2.10"),
        socket.inet_aton("198.51.100.5"),
    ]
    sock.setblocking.assert_called_once_with(False)


def test_socket_skips_failing_address() -> None:
    """An address that cannot join is skipped when another one works."""
    sock = MagicMock()

    def _setsockopt(_level: int, option: int, value: object) -> None:
        if option == socket.IP_ADD_MEMBERSHIP and value == struct.pack(
            "4s4s", socket.inet_aton("239.12.255.254"), socket.inet_aton("192.0.2.10")
        ):
            raise OSError("no such device")

    sock.setsockopt.side_effect = _setsockopt
    with patch("socket.socket", return_value=sock):
        assert _create_multicast_socket(["192.0.2.10", "198.51.100.5"]) is sock
    sock.close.assert_not_called()


def test_socket_fails_without_any_address() -> None:
    """The socket is closed if no address can join the group."""
    sock = MagicMock()
    with (
        patch("socket.socket", return_value=sock),
        pytest.raises(OSError, match="any interface"),
    ):
        _create_multicast_socket([])
    sock.close.assert_called_once()


async def test_listen_raises_connection_exception() -> None:
    """A bind failure is reported as SmaConnectionException."""
    with (
        patch(
            "pysma.speedwire._create_multicast_socket",
            side_effect=OSError("address in use"),
        ),
        pytest.raises(SmaConnectionException, match="address in use"),
    ):
        await async_listen(lambda _t: None)


async def test_listen_and_discover() -> None:
    """Listening delivers telegrams and discovery returns them by serial."""
    sockets: list[socket.socket] = []

    def _local_socket(source_ips: list[str]) -> socket.socket:
        assert source_ips == ["0.0.0.0"]
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.bind(("127.0.0.1", 0))
        sock.setblocking(False)
        sockets.append(sock)
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sender:
            sender.sendto(HOME_MANAGER_2, sock.getsockname())
        return sock

    with patch("pysma.speedwire._create_multicast_socket", _local_socket):
        found = await async_discover(duration=0.2)
    await asyncio.sleep(0)  # let the transport close its socket

    assert list(found) == [SERIAL]
    assert found[SERIAL].values["power_import"] == pytest.approx(500.0)
    assert sockets[0].fileno() == -1
