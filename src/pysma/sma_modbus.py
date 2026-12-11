"""SMA Modbus/SunSpec support (Model 123 immediate controls, Model 124 storage).

Confirmed against SMA's official documentation (SunSpecModbus-TI-en-11.pdf,
covering Sunny Boy / Sunny Tripower / Sunny Highpower, and
STP60_SHP75_STPS60-SunSpec_Modbus-TI-en-15.pdf for the Tripower 60/Highpower
Peak1/Tripower Storage 60 + Inverter Manager line):

- SunSpec Modbus is a SEPARATE profile from SMA's own proprietary Modbus
  profile (the one input-register-based community libraries such as
  https://github.com/burmistrzak/sma-modbus-hacs use for telemetry). Both can
  be active on the same device at once, on different unit IDs.
- Modbus (and specifically the SunSpec profile) is disabled by default and
  must be enabled per-device via the installation assistant (Network
  configuration > Modbus).
- The SunSpec profile's unit ID is NOT the same as the proprietary profile's
  unit ID: it is the proprietary profile's unit ID + 123. SMA's own default
  proprietary-profile unit ID is 3, so the SunSpec unit ID defaults to 126 -
  NOT 1 or 3. Get this wrong and every SunSpec read fails with Modbus
  exception 0x02 (ILLEGAL_DATA_ADDRESS), which looks identical to "this
  device doesn't support SunSpec at all."
- The SunSpec profile version (1.0/1.1/2.0) is auto-selected by the device's
  configured country data set (2.0 for a data set based on SMA Grid Guard 10,
  i.e. year >= 2018; older/compatibility-mode systems get 1.0/1.1). Model 123
  (Immediate Controls) is supported in all versions. Model 124 (Storage) was
  DROPPED in profile 2.0 (see "Not Supported Information Models" in
  SunSpecModbus-TI-en-11.pdf) with no direct replacement yet - the 700-series
  successor (Model 713, DER Storage Capacity) is documented as planned for a
  future firmware version, not necessarily present yet. So _StorageControls
  below may simply not exist on a modern (2018+ country data set) device;
  get_control_schema/get_control/set_control already return None/raise for a
  model that discover() didn't find, so this degrades gracefully - but do not
  expect Model 124 support on a current-firmware, modern-dataset install.

Device info is read from SMA's own profile instead (input registers on
sma_unit_id), per SMA's Modbus Technical Information: a U32 NaN is
0xFFFFFFFF, and status/tag values use only the lower 24 bits, with NaN
0xFFFFFD.
"""

import asyncio
from dataclasses import dataclass, field
from enum import IntEnum, IntFlag
from typing import Any, Self

from modbus_connection import (
    IllegalDataAddressError,
    ModbusError,
    ModbusExceptionError,
    ModbusTcpParams,
    ModbusTimeoutError,
)
from modbus_connection.model import Component, ManualComponent, uint32
from modbus_connection.model.sunspec import (
    SunSpecComponent,
    bitfield16,
    enum16,
    int16,
    scan,
    sunssf,
    uint16,
)
from modbus_connection.model.sunspec.errors import SunSpecError
from modbus_connection.tmodbus import ModbusConnection

from .const import DEFAULT_LANG
from .definitions import modbus as modbus_defs
from .definitions.modbus import NAN_TAG, NAN_U32
from .exceptions import (
    SmaConnectionException,
    SmaReadException,
    SmaSunSpecException,
    SmaTimeoutException,
    SmaWriteException,
)
from .helpers import DeviceInfo, load_l10n, version_int_to_string
from .modbus_controls import ModbusControl
from .sensor import Sensors

MODEL_ID_IMMEDIATE_CONTROLS = 123
MODEL_ID_STORAGE_CONTROLS = 124

#: Per SMA's documented convention: the SunSpec profile's unit ID is the
#: proprietary "SMA Modbus profile" unit ID + 123 - NOT the same unit ID.
SUNSPEC_UNIT_ID_OFFSET = 123
#: SMA's own default unit ID for the proprietary profile (and thus, + 123,
#: for SunSpec) - see module docstring.
DEFAULT_SMA_UNIT_ID = 3


class InverterConnAction(IntEnum):
    """SunSpec Model 123 `Conn` point values."""

    DISCONNECT = 0
    CONNECT = 1


class WMaxLimEna(IntEnum):
    """SunSpec Model 123 `WMaxLim_Ena` point values - gates `w_max_lim_pct`."""

    DISABLED = 0
    ENABLED = 1


class OutPFSetEna(IntEnum):
    """SunSpec Model 123 `OutPFSet_Ena` point values - gates `out_pf_set`."""

    DISABLED = 0
    ENABLED = 1


class VArPctMod(IntEnum):
    """SunSpec Model 123 `VArPct_Mod` - which VAr-percent basis is live.

    Read-only on SMA devices, per SMA's own SunSpec Modbus Technical
    Information (Table IC 123): fixed at WMAX. SMA does not let this be
    switched to VAR_MAX/VAR_AVAL, so v_ar_max_pct/v_ar_aval_pct are read-only
    telemetry on SMA hardware, not settable controls - only v_ar_w_max_pct
    is ever actually live.
    """

    NONE = 0
    WMAX = 1
    VAR_MAX = 2
    VAR_AVAL = 3


class VArPctEna(IntEnum):
    """SunSpec Model 123 `VArPct_Ena` point values - gates `v_ar_w_max_pct`."""

    DISABLED = 0
    ENABLED = 1


class _ImmediateControls(SunSpecComponent):
    """SunSpec Model 123 - subset of fields pysma uses.

    Read/write access per SMA's own SunSpec Modbus Technical Information
    (Table IC 123), not just the generic SunSpec spec: `v_ar_max_pct`,
    `v_ar_aval_pct`, and `v_ar_pct_mod` are documented RO on SMA devices
    (VArPct_Mod is fixed at "1 = % of WMax") - only `v_ar_w_max_pct` among
    the three VAr-percent points is actually writable.
    """

    conn = enum16(4, InverterConnAction, writable=True)
    w_max_lim_pct = uint16(5, scale_register=23, writable=True, unit="% WMax")
    w_max_lim_ena = enum16(9, WMaxLimEna, writable=True)
    out_pf_set = int16(10, scale_register=24, writable=True, unit="cos()")
    out_pf_set_ena = enum16(14, OutPFSetEna, writable=True)
    v_ar_w_max_pct = int16(15, scale_register=25, writable=True, unit="% WMax")
    v_ar_max_pct = int16(16, scale_register=25, unit="% VArMax")  # RO on SMA devices
    v_ar_aval_pct = int16(17, scale_register=25, unit="% VArAval")  # RO on SMA devices
    v_ar_pct_mod = enum16(21, VArPctMod)  # RO on SMA devices, fixed at WMAX
    v_ar_pct_ena = enum16(22, VArPctEna, writable=True)
    _w_max_lim_pct_sf = sunssf(23)
    _out_pf_set_sf = sunssf(24)
    _var_pct_sf = sunssf(25)


class StorageControlMode(IntFlag):
    """Bit values for SunSpec Model 124 `StorCtl_Mod` (not itself exposed as a control)."""

    CHARGE_ENABLED = 1
    DISCHARGE_ENABLED = 2


class _StorageControls(SunSpecComponent):
    """SunSpec Model 124 - subset of fields pysma uses.

    Confirmed NOT discovered on a real Sunny Tripower 5.0 SE (SunSpec profile
    2.0 dropped Model 124, per SMA's SunSpecModbus-TI-en-11.pdf - see module
    docstring); discover() correctly leaves storage controls unavailable
    rather than erroring. Kept for devices still on an older SunSpec profile
    version, but the offsets themselves remain UNVERIFIED against any real
    Model 124 data - confirm before relying on them.
    """

    wcha_max = uint16(2, scale_register=18, writable=True)  # WChaMax
    stor_ctl_mod = bitfield16(5, StorageControlMode, writable=True)  # StorCtl_Mod
    min_rsv_pct = uint16(7, scale_register=21, writable=True)  # MinRsvPct
    out_w_rte = int16(12, scale_register=25, writable=True)  # OutWRte
    in_w_rte = int16(13, scale_register=25, writable=True)  # InWRte
    _cha_sf = sunssf(18)
    _rsv_sf = sunssf(21)
    _rte_sf = sunssf(25)


class _TypeLabel(Component):
    """SMA profile type label (Nameplate.*), read from the SMA unit ID."""

    register_space = "input"

    model = uint32(30053, nan=NAN_TAG)  # Nameplate.Model, TAGLIST
    vendor = uint32(30055, nan=NAN_TAG)  # Nameplate.Vendor, TAGLIST
    serial = uint32(30057, nan=NAN_U32)  # Nameplate.SerNum, RAW
    sw_version = uint32(30059, nan=NAN_U32)  # Nameplate.PkgRev, FW


@dataclass(frozen=True)
class _ControlSpec:
    """Where a control lives, its valid range, and any one-time gates to arm first."""

    component_cls: type[SunSpecComponent]
    field: str
    range: tuple[float, float]
    #: (gate field name, required value) pairs. set_control ensures each gate
    #: already holds its required value before writing `field`, writing a
    #: gate only when it doesn't already match - never on every call. See
    #: _ImmediateControls' docstring for why (flash-wear).
    gates: tuple[tuple[str, IntEnum], ...] = ()


#: Every control this class knows how to serve, keyed by ModbusControl.
_CONTROL_SPECS: dict[ModbusControl, _ControlSpec] = {
    ModbusControl.INVERTER_ENABLED: _ControlSpec(_ImmediateControls, "conn", (0, 1)),
    ModbusControl.POWER_LIMIT: _ControlSpec(
        _ImmediateControls,
        "w_max_lim_pct",
        (0, 100),
        gates=(("w_max_lim_ena", WMaxLimEna.ENABLED),),
    ),
    ModbusControl.POWER_FACTOR: _ControlSpec(
        _ImmediateControls,
        "out_pf_set",
        (-1.0, 1.0),
        gates=(("out_pf_set_ena", OutPFSetEna.ENABLED),),
    ),
    ModbusControl.REACTIVE_POWER_WMAX_PCT: _ControlSpec(
        _ImmediateControls,
        "v_ar_w_max_pct",
        (-100, 100),
        # No v_ar_pct_mod gate: it's read-only and fixed at WMAX on SMA
        # devices (see VArPctMod's docstring) - there is nothing to arm.
        gates=(("v_ar_pct_ena", VArPctEna.ENABLED),),
    ),
    # REACTIVE_POWER_VARMAX_PCT/VARAVAL_PCT: read-only telemetry on SMA
    # devices (see _ImmediateControls' docstring) - no gates, since there is
    # nothing to arm for a control that can never be written. get_control()
    # still works; set_control() cleanly raises SmaWriteException because
    # the underlying field itself is not writable.
    ModbusControl.REACTIVE_POWER_VARMAX_PCT: _ControlSpec(
        _ImmediateControls, "v_ar_max_pct", (-100, 100)
    ),
    ModbusControl.REACTIVE_POWER_VARAVAL_PCT: _ControlSpec(
        _ImmediateControls, "v_ar_aval_pct", (-100, 100)
    ),
    ModbusControl.STORAGE_CHARGE_RATE: _ControlSpec(
        _StorageControls, "in_w_rte", (0, 100)
    ),
    ModbusControl.STORAGE_DISCHARGE_RATE: _ControlSpec(
        _StorageControls, "out_w_rte", (0, 100)
    ),
    ModbusControl.STORAGE_RESERVE_SOC: _ControlSpec(
        _StorageControls, "min_rsv_pct", (0, 100)
    ),
}


@dataclass
class SMAModbus:
    """Connect to an SMA device over Modbus/SunSpec and read/write controls.

    Construction does no I/O and does not create the connection - call
    ``connect()`` explicitly once before ``discover()``/``get_control()``/
    ``set_control()``. Keeping this out of ``__init__`` lets a caller (e.g.
    Home Assistant's ``async_setup_entry``) construct the object cheaply
    ahead of time and control exactly when the connection is established.

    Owns its Modbus TCP connection by default - built from ``host``/``port``
    inside ``connect()``, so a caller doesn't need to build one separately.
    Call ``close()`` (or use ``async with SMAModbus(...) as sma_modbus:``,
    which calls ``connect()`` on enter and ``close()`` on exit) when done.
    Pass an existing ``connection`` instead to reuse one you already opened
    (e.g. shared with another client on the same device, or in tests);
    ``host``/``port`` are then ignored, and SMAModbus will never close a
    connection it did not create itself.

    ``sma_unit_id`` is the proprietary "SMA Modbus profile" unit ID (SMA's
    own default is 3, matching e.g. burmistrzak/sma-modbus-hacs's
    ``default_unit_id`` for telemetry) - NOT the SunSpec unit ID. The SunSpec
    unit ID is derived automatically as ``sma_unit_id + SUNSPEC_UNIT_ID_OFFSET``
    per SMA's documented convention, unless ``sunspec_unit_id`` is given
    explicitly to override a device that deviates from the default.
    """

    host: str | None = None
    port: int = 502
    sma_unit_id: int = DEFAULT_SMA_UNIT_ID
    sunspec_unit_id: int | None = None
    connection: ModbusConnection | None = field(default=None, repr=False)
    lang: str = DEFAULT_LANG
    """Language used to translate the device type and manufacturer."""

    _close_connection: bool = field(default=False, init=False, repr=False)
    _unit: Any = field(default=None, init=False, repr=False)
    _sma_unit: Any = field(default=None, init=False, repr=False)
    _l10n: dict | None = field(default=None, init=False, repr=False)
    _immediate: _ImmediateControls | None = field(default=None, init=False, repr=False)
    _storage: _StorageControls | None = field(default=None, init=False, repr=False)

    async def connect(self) -> None:
        """Create (or reuse) the Modbus connection, and open the TCP link.

        Must be called once before discover()/get_control()/set_control().
        Safe to call more than once - a no-op if already connected. :)

        Raises:
            SmaConnectionException: the device could not be reached.

        """
        if self.connection is None:
            if self.host is None:
                raise ValueError(
                    "SMAModbus requires either host or an existing connection"
                )
            self.connection = ModbusConnection(
                ModbusTcpParams(host=self.host, port=self.port)
            )
            self._close_connection = True
        uid = (
            self.sunspec_unit_id
            if self.sunspec_unit_id is not None
            else self.sma_unit_id + SUNSPEC_UNIT_ID_OFFSET
        )
        self._unit = self.connection.for_unit(uid)
        self._sma_unit = self.connection.for_unit(self.sma_unit_id)
        try:
            await self.connection.connect()
        except ModbusTimeoutError as exc:
            raise SmaTimeoutException(str(exc)) from exc
        except ModbusError as exc:
            raise SmaConnectionException(str(exc)) from exc

    async def device_info(self) -> DeviceInfo:
        """Read the device's type label from the SMA profile.

        The serial matches SMAWebConnect.device_info()'s, so it identifies the
        same device across both transports. The device name is not available
        over Modbus, so DeviceInfo's fallback name is used.

        Raises:
            SmaReadException: the unit rejected the read or has no serial, e.g.
                sma_unit_id points at a unit without device data.
            SmaTimeoutException: the device did not answer in time.
            SmaConnectionException: the device could not be reached.

        """
        label = _TypeLabel(self._sma_unit)
        try:
            await label.async_update()
        except ModbusExceptionError as exc:
            raise SmaReadException(str(exc)) from exc
        except ModbusTimeoutError as exc:
            raise SmaTimeoutException(str(exc)) from exc
        except ModbusError as exc:
            raise SmaConnectionException(str(exc)) from exc
        if label.serial is None:
            raise SmaReadException(f"No device info on unit ID {self.sma_unit_id}")

        l10n = await self._read_l10n()
        return DeviceInfo(
            serial=str(label.serial),
            type=l10n.get(str(label.model), ""),
            manufacturer=l10n.get(str(label.vendor), ""),
            sw_version=version_int_to_string(label.sw_version),
        )

    @classmethod
    async def probe(
        cls, host: str, port: int = 502, sma_unit_id: int = DEFAULT_SMA_UNIT_ID
    ) -> DeviceInfo:
        """Connect, read device_info() and close again.

        A cheap check that a Modbus device answers and which device it is,
        e.g. to compare its serial with the WebConnect serial.

        Raises:
            SmaReadException: the unit rejected the read or has no serial.
            SmaTimeoutException: the device did not answer in time.
            SmaConnectionException: the device could not be reached.

        """
        sma = cls(host=host, port=port, sma_unit_id=sma_unit_id)
        try:
            await sma.connect()
            return await sma.device_info()
        finally:
            await sma.close()

    async def get_sensors(self) -> Sensors:
        """Get the sensors whose register exists on this device.

        Like SMAWebConnect.get_sensors(), a sensor is included when the device
        knows it, even if it has no value right now (NaN). A register outside
        the device's profile is answered with ILLEGAL_DATA_ADDRESS and skipped.
        Reads each register on its own, so call it once at setup.

        Raises:
            SmaReadException: the device rejected a read for another reason,
                e.g. it was busy.
            SmaTimeoutException: the device did not answer in time.
            SmaConnectionException: the device could not be reached.

        """
        device_sensors = Sensors()
        for sensor, register in modbus_defs.sensor_map:
            try:
                await self._sma_unit.read_input_registers(
                    register.address, register.count
                )
            except IllegalDataAddressError:
                continue
            except ModbusExceptionError as exc:
                raise SmaReadException(str(exc)) from exc
            except ModbusTimeoutError as exc:
                raise SmaTimeoutException(str(exc)) from exc
            except ModbusError as exc:
                raise SmaConnectionException(str(exc)) from exc
            device_sensors.add(sensor)
        return device_sensors

    async def read(self, sensors: Sensors) -> bool:
        """Read the enabled sensors that have a Modbus register.

        Sensors without a register are left untouched, so another transport
        can fill them.

        Raises:
            SmaReadException: the device rejected a read.
            SmaTimeoutException: the device did not answer in time.
            SmaConnectionException: the device could not be reached.

        Returns:
            bool: reading was successful

        """
        component = ManualComponent(self._sma_unit)
        targets = []
        for sensor in sensors:
            if sensor.enabled and (register := modbus_defs.registers.get(sensor.name)):
                component.add(sensor.name, register.field(), space="input")
                targets.append(sensor)
        if not targets:
            return True

        try:
            await component.async_update()
        except ModbusExceptionError as exc:
            raise SmaReadException(str(exc)) from exc
        except ModbusTimeoutError as exc:
            raise SmaTimeoutException(str(exc)) from exc
        except ModbusError as exc:
            raise SmaConnectionException(str(exc)) from exc
        l10n = await self._read_l10n()
        for sensor in targets:
            sensor.set_raw_value(component.get(sensor.name), l10n)
        return True

    async def _read_l10n(self) -> dict:
        if self._l10n is None:
            self._l10n = await asyncio.to_thread(load_l10n, self.lang)
        return self._l10n

    async def discover(self, base_address: int = 40000) -> None:
        """Probe for supported SunSpec models. Idempotent; safe to re-call.

        Populates whichever of Model 123/124 are present, independently - a
        device without Model 124 (dropped in SunSpec profile 2.0, see module
        docstring) still gets Model 123 support.

        Raises:
            SmaSunSpecException: no SunSpec marker found at base_address on
                this unit ID, or the model chain is malformed. If you get
                this, double check: (1) Modbus/SunSpec is actually enabled on
                the device, (2) the unit ID - it's sma_unit_id + 123, not
                sma_unit_id itself (see class docstring).
            SmaConnectionException: the device could not be reached at all
                (as opposed to reached but not answering SunSpec).

        """
        try:
            models = await scan(self._unit, base_address)
        except SunSpecError as exc:
            raise SmaSunSpecException(str(exc)) from exc
        except ModbusError as exc:
            raise SmaConnectionException(str(exc)) from exc

        if (found := models.first(MODEL_ID_IMMEDIATE_CONTROLS)) is not None:
            self._immediate = _ImmediateControls(self._unit, found)
        if (found := models.first(MODEL_ID_STORAGE_CONTROLS)) is not None:
            self._storage = _StorageControls(self._unit, found)

    def _component_for(self, control: ModbusControl) -> SunSpecComponent | None:
        cls = _CONTROL_SPECS[control].component_cls
        return self._immediate if cls is _ImmediateControls else self._storage

    def get_control_schema(self, control: ModbusControl) -> tuple[float, float] | None:
        """Return control's valid (min, max), or None if unsupported on this device."""
        if self._component_for(control) is None:
            return None
        return _CONTROL_SPECS[control].range

    async def get_control(self, control: ModbusControl) -> float | None:
        """Return control's current value, reading fresh from the device.

        Returns None if control is unsupported on this device (model not
        discovered).

        Raises:
            SmaReadException: the read failed (communication error).

        """
        component = self._component_for(control)
        if component is None:
            return None
        try:
            await component.async_update()
        except (ModbusExceptionError, ModbusError) as exc:
            raise SmaReadException(str(exc)) from exc
        value = getattr(component, _CONTROL_SPECS[control].field)
        return float(value) if value is not None else None

    async def set_control(self, control: ModbusControl, value: float) -> None:
        """Set control to value.

        If the control has one-time gate fields (e.g. WMaxLim_Ena for
        POWER_LIMIT), each is armed first - but only if it doesn't already
        hold its required value, per the flash-wear warning in
        _ImmediateControls' docstring. Arming reads the component fresh, so
        this costs one extra round trip only when a gate isn't already set.

        Raises:
            SmaWriteException: unsupported on this device, value outside
                get_control_schema()'s range, or the write failed.

        """
        spec = _CONTROL_SPECS[control]
        component = self._component_for(control)
        if component is None:
            raise SmaWriteException(f"This device does not support {control}")
        low, high = spec.range
        if not low <= value <= high:
            raise SmaWriteException(
                f"{value} is outside {control}'s range ({low}, {high})"
            )
        try:
            if spec.gates:
                await component.async_update()
                for gate_field, required in spec.gates:
                    if getattr(component, gate_field) != required:
                        await component.write(gate_field, required)
            await component.write(spec.field, value)
        except (AttributeError, ValueError, ModbusError) as exc:
            raise SmaWriteException(str(exc)) from exc

    async def close(self) -> None:
        """Close the Modbus connection, if this instance created it."""
        if self.connection is not None and self._close_connection:
            await self.connection.close()

    async def __aenter__(self) -> Self:
        """Connect, then enter as an async context manager."""
        await self.connect()
        return self

    async def __aexit__(self, *exc_info: object) -> None:
        """Close the connection on exit, if this instance created it."""
        await self.close()
