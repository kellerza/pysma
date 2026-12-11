"""Test sma_webconnect."""

import json
import logging
import re
from collections.abc import Callable, Generator
from unittest.mock import MagicMock, patch

import aiohttp
import pytest
from aioresponses import aioresponses

from pysma import (
    Control,
    SmaAuthenticationException,
    SmaConnectionException,
    SmaReadException,
    SMAWebConnect,
    SmaWriteException,
)
from pysma.definitions.webconnect import device_type as device_type_sensor
from pysma.sensor import Sensor, Sensor_Range, Sensors

from .conftest import (
    MOCK_DEVICE,
    MOCK_L10N,
    SMA_TESTDATA,
)


@pytest.fixture
def mock_aioresponse() -> Generator[aioresponses, None, None]:
    """Fixture for aioresponses."""
    with aioresponses() as m:
        yield m


_LOG = logging.getLogger(__name__)


class Test_SMA_class:
    """Test the SMA class."""

    host: str = "1.1.1.1"
    base_url: str = "http://1.1.1.1"

    def mock_login(self, aioresp: aioresponses) -> None:
        """Add login mocks."""
        aioresp.get(
            re.compile(f"{self.base_url}/data/l10n/en-US.json.*"),
            payload=MOCK_L10N,
            repeat=True,
        )
        aioresp.post(
            f"{self.base_url}/dyn/logout.json?sid=ABCD", payload={}, repeat=True
        )

    async def test_request_json_connect_error(
        self, mock_aioresponse: aioresponses
    ) -> None:
        """Test request_json with a SmaConnectionException."""
        mock_aioresponse.get(
            f"{self.base_url}/dummy-url",
            exception=aiohttp.ClientConnectionError("mocked error"),
        )
        session = aiohttp.ClientSession()
        sma = SMAWebConnect(session, self.host, "pass")
        with pytest.raises(SmaConnectionException):
            await sma._get_json("/dummy-url")

    async def test_request_json_server_disconnect_error(
        self, mock_aioresponse: aioresponses
    ) -> None:
        """Test request_json with a SmaConnectionException from ServerDisconnectedError."""
        mock_aioresponse.get(
            f"{self.base_url}/dummy-url",
            exception=aiohttp.ServerDisconnectedError("mocked error"),
            repeat=True,
        )
        session = aiohttp.ClientSession()
        sma = SMAWebConnect(session, self.host, "pass")
        with pytest.raises(SmaConnectionException):
            await sma._get_json("/dummy-url")

    async def test_timeout_error(self, mock_aioresponse: aioresponses) -> None:
        """Test request_json with a SmaConnectionException from TimeoutError."""
        mock_aioresponse.get(
            f"{self.base_url}/dummy-url",
            exception=TimeoutError("mocked error"),
            repeat=True,
        )
        session = aiohttp.ClientSession()
        sma = SMAWebConnect(session, self.host, "pass")
        with pytest.raises(SmaConnectionException):
            await sma._get_json("/dummy-url")

    @patch("pysma.sma_webconnect._LOG.warning")
    async def test_request_json_invalid_json(
        self,
        mock_warn: MagicMock,
        mock_aioresponse: aioresponses,
    ) -> None:
        """Test request_json with invalid json."""
        mock_aioresponse.get(
            f"{self.base_url}/dummy-url",
            body="THIS IS NOT A VALID JSON",
        )
        session = aiohttp.ClientSession()
        sma = SMAWebConnect(session, self.host, "pass")
        json = await sma._get_json("/dummy-url")
        assert isinstance(json, dict)
        assert json == {}
        assert mock_warn.call_count == 1

    @patch("pysma.sma_webconnect._LOG.warning")
    async def test_read_no_password(
        self, mock_warn: MagicMock, mock_aioresponse: aioresponses
    ) -> None:
        """Test read_body without password."""
        self.mock_login(mock_aioresponse)
        mock_aioresponse.post(
            f"{self.base_url}/dyn/getDashValues.json",
            payload={
                "result": {
                    "0199-xxxxx385": {
                        "6800_08822000": {
                            "1": [
                                {
                                    "validVals": [9401, 9402, 9403, 9404, 9405],
                                    "val": [{"tag": 9402}],
                                }
                            ]
                        },
                    }
                }
            },
        )
        session = aiohttp.ClientSession()
        sma = SMAWebConnect(session, self.host)
        sensors = Sensors(device_type_sensor)
        assert await sma.read(sensors)
        assert sensors["6800_08822000"].value == "Sunny Boy 3.6"
        assert mock_warn.call_count == 0

    @patch("pysma.sma_webconnect._LOG.warning")
    async def test_read_body_error(
        self, mock_warn: MagicMock, mock_aioresponse: aioresponses
    ) -> None:
        """Test read_body with SmaReadException."""
        self.mock_login(mock_aioresponse)
        mock_aioresponse.post(
            f"{self.base_url}/dyn/getValues.json?sid=ABCD", payload={"err": 401}
        )
        session = aiohttp.ClientSession()
        sma = SMAWebConnect(session, self.host, "pass")
        sma._sid = "ABCD"
        with pytest.raises(SmaReadException):
            await sma._read_body("/dyn/getValues.json", payload={"dummy": "payload"})
        assert mock_warn.call_count == 1

    @patch("pysma.sma_webconnect._LOG.warning")
    async def test_read_body_unexpected(
        self,
        mock_warn: MagicMock,
        mock_aioresponse: aioresponses,
    ) -> None:
        """Test read_body with unexpected body."""
        mock_aioresponse.post(
            f"{self.base_url}/dyn/getValues.json?sid=ABCD",
            payload={
                "result": {
                    "0199-xxxxx385": {},
                    "0199-yyyyy385": {},
                }
            },
        )
        session = aiohttp.ClientSession()
        sma = SMAWebConnect(session, self.host, "pass")
        sma._sid = "ABCD"
        result_body = await sma._read_body(
            "/dyn/getValues.json", payload={"dummy": "payload"}
        )
        assert result_body == {}
        assert mock_warn.call_count == 1

    async def test_read_dash_logger(self, mock_aioresponse: aioresponses) -> None:
        """Test read_dash_logger."""
        mock_aioresponse.post(
            f"{self.base_url}/dyn/getDashLogger.json",
            payload={
                "result": {
                    "0199-xxxxx385": {
                        "7000": {
                            "1": [
                                {"t": 1622569500, "v": 4565239},
                                {"t": 1622569800, "v": 4565249},
                            ]
                        },
                        "7020": {
                            "1": [
                                {"t": 1622498400, "v": 4542749},
                                {"t": 1622584800, "v": 4565355},
                            ]
                        },
                    }
                }
            },
        )

        session = aiohttp.ClientSession()
        sma = SMAWebConnect(session, self.host)
        read_dash_logger = await sma.read_dash_logger()
        assert read_dash_logger == {
            "7000": {
                "1": [
                    {"t": 1622569500, "v": 4565239},
                    {"t": 1622569800, "v": 4565249},
                ]
            },
            "7020": {
                "1": [
                    {"t": 1622498400, "v": 4542749},
                    {"t": 1622584800, "v": 4565355},
                ]
            },
        }

    async def test_read_logger(self, mock_aioresponse: aioresponses) -> None:
        """Test read_logger."""
        mock_aioresponse.post(
            f"{self.base_url}/dyn/login.json", payload={"result": {"sid": "ABCD"}}
        )
        mock_aioresponse.post(
            f"{self.base_url}/dyn/getLogger.json?sid=ABCD",
            payload={
                "result": {
                    "0199-xxxxx385": [
                        {"t": 1622498400, "v": 4542749},
                        {"t": 1622584800, "v": 4565355},
                    ]
                }
            },
        )

        session = aiohttp.ClientSession()
        sma = SMAWebConnect(session, self.host, "pass")
        read_logger = await sma.read_logger(28704, 1622592000, 1622491200)
        assert read_logger == [
            {"t": 1622498400, "v": 4542749},
            {"t": 1622584800, "v": 4565355},
        ]

    async def test_read_logger_error(self, mock_aioresponse: aioresponses) -> None:
        """Test read_logger with SmaReadException."""
        mock_aioresponse.post(
            f"{self.base_url}/dyn/login.json", payload={"result": {"sid": "ABCD"}}
        )
        mock_aioresponse.post(
            f"{self.base_url}/dyn/getLogger.json?sid=ABCD",
            payload={"result": {"0199-xxxxx385": "NOT A LIST"}},
        )

        session = aiohttp.ClientSession()
        sma = SMAWebConnect(session, self.host, "pass")

        with pytest.raises(SmaReadException):
            await sma.read_logger(28704, 1622592000, 1622491200)

    async def test_set_parameter(self, mock_aioresponse: aioresponses) -> None:
        """Test set_parameter."""
        mock_aioresponse.post(
            f"{self.base_url}/dyn/setParamValues.json?sid=ABCD", payload={}
        )
        session = aiohttp.ClientSession()
        sma = SMAWebConnect(session, self.host, "pass")
        sma._sid = "ABCD"
        sensor = Sensor("1234_00000000", "test_sensor")
        sensor.webconnect_device_id = "1"

        await sma.set_parameter(sensor, 1)

    async def test_set_parameter_out_of_range(
        self, mock_aioresponse: aioresponses
    ) -> None:
        """Test set_parameter with SmaWriteException when value is out of range."""
        session = aiohttp.ClientSession()
        sma = SMAWebConnect(session, self.host, "pass")
        sensor = Sensor("1234_00000000", "test_sensor")
        sensor.webconnect_device_id = "1"
        sensor.range = Sensor_Range("min/max", [0, 100])

        with pytest.raises(SmaWriteException):
            await sma.set_parameter(sensor, 500)

    async def test_set_parameter_no_device_id(
        self, mock_aioresponse: aioresponses
    ) -> None:
        """Test set_parameter with SmaWriteException when device id is unknown."""
        session = aiohttp.ClientSession()
        sma = SMAWebConnect(session, self.host, "pass")
        sensor = Sensor("1234_00000000", "test_sensor")

        with pytest.raises(SmaWriteException):
            await sma.set_parameter(sensor, 1)

    async def test_set_parameter_error(self, mock_aioresponse: aioresponses) -> None:
        """Test set_parameter with SmaWriteException from device error."""
        mock_aioresponse.post(
            f"{self.base_url}/dyn/setParamValues.json?sid=ABCD", payload={"err": 401}
        )
        session = aiohttp.ClientSession()
        sma = SMAWebConnect(session, self.host, "pass")
        sma._sid = "ABCD"
        sensor = Sensor("1234_00000000", "test_sensor")
        sensor.webconnect_device_id = "1"

        with pytest.raises(SmaWriteException):
            await sma.set_parameter(sensor, 1)

    async def test_get_control_schema(self, mock_aioresponse: aioresponses) -> None:
        """Test get_control_schema reflects only writable, present sensors."""
        session = aiohttp.ClientSession()
        sma = SMAWebConnect(session, self.host, "pass")

        power_limit = Sensor("6800_00832A00", "inverter_power_limit", unit="W")
        power_limit.range = Sensor_Range("min/max", [0, 5000])
        sensors = Sensors([power_limit])
        assert sma.get_control_schema(sensors, Control.POWER_LIMIT) == Sensor_Range(
            "min/max", [0, 5000]
        )
        assert sma.get_control_schema(sensors, Control.INVERTER_ENABLED) is None
        assert sma.get_control_schema(sensors, Control.ACTIVE_POWER_LIMITATION) is None
        assert (
            sma.get_control_schema(sensors, Control.ACTIVE_POWER_LIMITATION_GCP) is None
        )

    async def test_get_control(self, mock_aioresponse: aioresponses) -> None:
        """Test get_control returns raw_value, not the l10n-translated value."""
        session = aiohttp.ClientSession()
        sma = SMAWebConnect(session, self.host, "pass")

        sensor = Sensor("6800_08831E00", "operating_mode", l10n_translate=True)
        sensor.raw_value = 1467
        sensor.value = "Start"
        sensors = Sensors([sensor])

        assert sma.get_control(sensors, Control.INVERTER_ENABLED) == 1467
        assert sma.get_control(sensors, Control.POWER_LIMIT) is None

    async def test_set_control(self, mock_aioresponse: aioresponses) -> None:
        """Test set_control."""
        mock_aioresponse.post(
            f"{self.base_url}/dyn/setParamValues.json?sid=ABCD", payload={}
        )
        session = aiohttp.ClientSession()
        sma = SMAWebConnect(session, self.host, "pass")
        sma._sid = "ABCD"
        sensor = Sensor("6800_00832A00", "inverter_power_limit", unit="W")
        sensor.webconnect_device_id = "9"
        sensor.range = Sensor_Range("min/max", [0, 5000])

        await sma.set_control(Sensors([sensor]), Control.POWER_LIMIT, 3000)

    async def test_set_control_unsupported(
        self, mock_aioresponse: aioresponses
    ) -> None:
        """Test set_control with SmaWriteException when unsupported."""
        session = aiohttp.ClientSession()
        sma = SMAWebConnect(session, self.host, "pass")

        with pytest.raises(SmaWriteException):
            await sma.set_control(Sensors(), Control.POWER_LIMIT, 3000)

    @patch("pysma.sma_webconnect._LOG.warning")
    async def test_new_session(
        self, mock_warn: MagicMock, mock_aioresponse: aioresponses
    ) -> None:
        """Test new_session."""
        self.mock_login(mock_aioresponse)
        mock_aioresponse.post(
            f"{self.base_url}/dyn/login.json", payload={"result": {"sid": "ABCD"}}
        )
        session = aiohttp.ClientSession()
        sma = SMAWebConnect(session, self.host, "extralongpassword")
        assert await sma.new_session()

        assert mock_warn.call_count == 1
        await sma.close_session()
        await sma.close_session()

        assert mock_warn.call_count == 1

    async def test_new_session_invalid_group(
        self, mock_aioresponse: aioresponses
    ) -> None:
        """Test new_session with invalid group."""
        session = aiohttp.ClientSession()
        with pytest.raises(KeyError):
            SMAWebConnect(session, self.host, "pass", "invalid-group")

    async def test_new_session_fail(self, mock_aioresponse: aioresponses) -> None:
        """Test new_session with empty result."""
        mock_aioresponse.post(f"{self.base_url}/dyn/login.json", payload={"result": {}})

        session = aiohttp.ClientSession()
        sma = SMAWebConnect(session, self.host, "pass")
        with pytest.raises(SmaAuthenticationException):
            await sma.new_session()

    @patch("pysma.sma_webconnect._LOG.error")
    async def test_new_session_error(
        self, mock_error: MagicMock, mock_aioresponse: aioresponses
    ) -> None:
        """Test new_session with error."""
        session = aiohttp.ClientSession()
        sma = SMAWebConnect(session, self.host, "pass")

        mock_aioresponse.post(
            f"{self.base_url}/dyn/login.json", payload={"err": "dummy-error"}
        )
        with pytest.raises(SmaAuthenticationException):
            await sma.new_session()
        assert mock_error.call_count == 1

        mock_aioresponse.post(f"{self.base_url}/dyn/login.json", payload={"err": 404})
        with pytest.raises(SmaAuthenticationException):
            await sma.new_session()
        assert mock_error.call_count == 2

        # Temporary update the URL to have https
        sma.url = f"https://{self.host}"
        mock_aioresponse.post(
            f"https://{self.host}/dyn/login.json", payload={"err": 404}
        )
        with pytest.raises(SmaAuthenticationException):
            await sma.new_session()
        sma.url = f"http://{self.host}"
        assert mock_error.call_count == 3

        mock_aioresponse.post(f"{self.base_url}/dyn/login.json", payload={"err": 503})
        with pytest.raises(SmaAuthenticationException):
            await sma.new_session()
        assert mock_error.call_count == 4

    async def test_device_info(self, mock_aioresponse: aioresponses) -> None:
        """Test device_info."""
        self.mock_login(mock_aioresponse)
        mock_aioresponse.post(
            f"{self.base_url}/dyn/login.json", payload={"result": {"sid": "ABCD"}}
        )
        mock_aioresponse.post(
            f"{self.base_url}/dyn/getValues.json?sid=ABCD",
            payload={
                "result": {
                    "0199-xxxxx385": {
                        "6800_08822B00": {
                            "1": [{"validVals": [461], "val": [{"tag": 461}]}]
                        },
                        "6800_00A21E00": {
                            "1": [{"low": 0, "high": None, "val": MOCK_DEVICE.serial}]
                        },
                        "6800_08822000": {
                            "1": [
                                {
                                    "validVals": [9401, 9402, 9403, 9404, 9405],
                                    "val": [{"tag": 9402}],
                                }
                            ]
                        },
                        "6800_10821E00": {"1": [{"val": MOCK_DEVICE.name}]},
                        "6800_00823400": {"1": [{"val": 67643140}]},
                    }
                }
            },
        )
        session = aiohttp.ClientSession()
        sma = SMAWebConnect(session, self.host, "pass")
        result = await sma.device_info()
        assert result == MOCK_DEVICE

    async def test_device_info_fallback(self, mock_aioresponse: aioresponses) -> None:
        """Test device_info fallback."""
        self.mock_login(mock_aioresponse)
        mock_aioresponse.post(
            f"{self.base_url}/dyn/login.json", payload={"result": {"sid": "ABCD"}}
        )
        mock_aioresponse.post(
            f"{self.base_url}/dyn/getValues.json?sid=ABCD",
            payload={
                "result": {
                    "0199-xxxxx385": {
                        "6800_08822B00": {
                            "1": [{"validVals": [461], "val": [{"tag": 461}]}]
                        },
                        "6800_10821E00": {"1": [{"val": MOCK_DEVICE.name}]},
                    }
                }
            },
        )
        session = aiohttp.ClientSession()
        sma = SMAWebConnect(session, self.host, "pass")
        assert await sma.new_session()
        result = await sma.device_info()
        assert result
        assert result.manufacturer == "SMA"
        assert result.name == MOCK_DEVICE.name
        assert result.type == ""
        assert result.serial == "9999999999"
        assert result.sw_version == "0.0.0.E"

    async def test_device_info_fail(self, mock_aioresponse: aioresponses) -> None:
        """Test device_info with SmaReadException."""
        mock_aioresponse.post(
            f"{self.base_url}/dyn/login.json", payload={"result": {"sid": "ABCD"}}
        )
        mock_aioresponse.post(
            f"{self.base_url}/dyn/getValues.json?sid=ABCD",
            payload={},
        )
        session = aiohttp.ClientSession()
        sma = SMAWebConnect(session, self.host, "pass")
        assert await sma.new_session()
        with pytest.raises(SmaReadException):
            await sma.device_info()

    @pytest.mark.parametrize(
        "get_all_onl_values,get_all_param_values,number_of_sensors", SMA_TESTDATA
    )
    async def test_get_sensors(
        self,
        get_all_onl_values: Callable,
        get_all_param_values: Callable,
        number_of_sensors: int,
        mock_aioresponse: aioresponses,
    ) -> None:
        """Test get_sensors."""
        mock_aioresponse.post(
            f"{self.base_url}/dyn/getAllOnlValues.json?sid=ABCD",
            payload=get_all_onl_values,
            repeat=True,
        )
        mock_aioresponse.post(
            f"{self.base_url}/dyn/getAllParamValues.json?sid=ABCD",
            payload=get_all_param_values,
            repeat=True,
        )

        mock_aioresponse.post(
            f"{self.base_url}/dyn/login.json", payload={"result": {"sid": "ABCD"}}
        )
        mock_aioresponse.post(
            f"{self.base_url}/dyn/getValues.json?sid=ABCD",
            payload={
                "result": {
                    "0199-xxxxx385": {
                        "6180_08214800": {
                            "1": [{"val": [{"tag": "123"}]}],
                        },
                        "6800_008AA300": {
                            "1": [{"val": "0123456"}],
                        },
                        "6800_10852600": {
                            "1": [
                                {"val": "1"},
                                {"val": "2"},
                                {"val": None},
                            ]
                        },
                    }
                }
            },
            repeat=True,
        )

        session = aiohttp.ClientSession()
        sma = SMAWebConnect(session, self.host, "pass")
        assert len(await sma.get_sensors()) == number_of_sensors

    @pytest.mark.parametrize(
        ("energy_meter", "meter_values", "expected"),
        [
            pytest.param(
                {"1": [{"low": 0, "high": None, "val": 1234567890}]},
                {"1": [{"val": None}]},
                True,
                id="serial",
            ),
            pytest.param(
                {"1": [{"low": 0, "high": None, "val": None}] * 10},
                {"1": [{"val": 639}]},
                True,
                id="no_serial_with_meter_values",
            ),
            pytest.param(
                {"1": [{"low": 0, "high": None, "val": None}] * 10},
                {"1": [{"val": None}]},
                False,
                id="no_serial_no_meter_values",
            ),
            pytest.param(
                None,
                {"1": [{"val": 0}]},
                False,
                id="no_serial_key_zero_meter_values",
            ),
        ],
    )
    async def test_get_sensors_energy_meter(
        self,
        energy_meter: dict | None,
        meter_values: dict,
        expected: bool,
        mock_aioresponse: aioresponses,
        caplog: pytest.LogCaptureFixture,
    ) -> None:
        """Test the Energy Meter is detected from its serial or its values."""
        params = {} if energy_meter is None else {"6800_008AA300": energy_meter}
        mock_aioresponse.post(
            f"{self.base_url}/dyn/login.json", payload={"result": {"sid": "ABCD"}}
        )
        mock_aioresponse.post(
            f"{self.base_url}/dyn/getAllOnlValues.json?sid=ABCD",
            payload={
                "result": {
                    "0199-xxxxx385": {
                        "6100_40463600": meter_values,
                        "6100_40463700": meter_values,
                        "6400_00462400": meter_values,
                    }
                }
            },
        )
        mock_aioresponse.post(
            f"{self.base_url}/dyn/getAllParamValues.json?sid=ABCD",
            payload={"result": {"0199-xxxxx385": params}},
        )

        session = aiohttp.ClientSession()
        sma = SMAWebConnect(session, self.host, "pass")
        sensors = await sma.get_sensors()

        assert ("metering_power_absorbed" in sensors) is expected
        assert "Not found" not in caplog.text

    async def test_get_capabilities(self, mock_aioresponse: aioresponses) -> None:
        """Test get_capabilities returns only writable, present sensors."""
        mock_aioresponse.post(
            f"{self.base_url}/dyn/login.json", payload={"result": {"sid": "ABCD"}}
        )
        mock_aioresponse.post(
            f"{self.base_url}/dyn/getAllOnlValues.json?sid=ABCD",
            payload={"result": {"0199-xxxxx385": {}}},
        )
        mock_aioresponse.post(
            f"{self.base_url}/dyn/getAllParamValues.json?sid=ABCD",
            payload={
                "result": {
                    "0199-xxxxx385": {
                        "6800_00832A00": {"9": [{"low": 0, "high": 5000, "val": 3000}]}
                    }
                }
            },
        )
        mock_aioresponse.post(
            f"{self.base_url}/dyn/getValues.json?sid=ABCD",
            payload={
                "result": {
                    "0199-xxxxx385": {
                        "6800_00832A00": {"9": [{"low": 0, "high": 5000, "val": 3000}]}
                    }
                }
            },
        )

        session = aiohttp.ClientSession()
        sma = SMAWebConnect(session, self.host, "pass")
        capabilities = await sma.get_capabilities()

        assert [sen.name for sen in capabilities] == ["inverter_power_limit"]
        assert sma.get_control_schema(
            capabilities, Control.POWER_LIMIT
        ) == Sensor_Range("min/max", [0, 5000])
        assert sma.get_control(capabilities, Control.POWER_LIMIT) == 3000

    async def test_post_json(self) -> None:
        """Test _post_json method."""
        session = aiohttp.ClientSession()
        sma = SMAWebConnect(session, self.host, "pass")

        with patch(
            "pysma.sma_webconnect.SMAWebConnect._request_json"
        ) as mock_request_json:
            await sma._post_json("dummy_url")
            mock_request_json.assert_called_once_with(
                "POST",
                "dummy_url",
                data="{}",
                headers={"content-type": "application/json"},
            )

        with patch(
            "pysma.sma_webconnect.SMAWebConnect._request_json"
        ) as mock_request_json:
            await sma._post_json("dummy_url", {"data": "dummy"})
            mock_request_json.assert_called_once_with(
                "POST",
                "dummy_url",
                data='{"data": "dummy"}',
                headers={"content-type": "application/json"},
            )

    @patch("pysma.helpers._LOG.warning")
    @patch("pkgutil.get_data")
    async def test_unsupported_lang(
        self,
        mock_get_data: MagicMock,
        mock_warn: MagicMock,
    ) -> None:
        """Test fallback language when requested language is not available locally."""

        def get_data_side_effect(package: str, resource: str) -> str | None:
            if resource.endswith("en-US.json"):
                return json.dumps({"key": "value"})

            return None

        mock_get_data.side_effect = get_data_side_effect

        session = aiohttp.ClientSession()
        sma = SMAWebConnect(session, self.host, "pass", lang="de-CH")

        l10n = await sma._read_l10n()

        # Warning should be logged once
        mock_warn.assert_called_once()
        assert mock_get_data.call_count == 2

        # Fallback language must be loaded
        assert l10n
        assert l10n["key"] == "value"

        # Verify the cached entry is returned on subsequent calls
        l10n2 = await sma._read_l10n()
        assert mock_get_data.call_count == 2
        assert l10n == l10n2
