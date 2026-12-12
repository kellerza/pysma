# pysma library

[![Workflow Status](https://github.com/kellerza/pysma/actions/workflows/ci.yml/badge.svg?branch=master)](https://github.com/kellerza/pysma/actions)
[![Codecov](https://codecov.io/gh/kellerza/pysma/branch/master/graph/badge.svg)](https://codecov.io/gh/kellerza/pysma)
[![Documentation Status](https://readthedocs.org/projects/pysma/badge/?version=latest)](https://pysma.readthedocs.io/en/latest/?badge=latest)

SMA Webconnect library for Python 3. The library was created
to integrate SMA inverters with HomeAssistant

See <http://www.sma-solar.com> for more information on the SMA solar
inverters

Other SMA interfaces include [SBFspot](https://github.com/SBFspot/SBFspot/) and a
Python [adaptation](https://github.com/TD22057/T-Home/)

## Example usage

See [example.py](./example.py) for a basic usage and tests

# Home Assistant

The Home Assistant sma sensor documentation can be found
[here](https://www.home-assistant.io/components/sma)

> ---
>
> **This library uses Webconnect.** ~Modbus~ is not supported
>
> **If you can access your SMA via your browser, this might work for you.**
>
> ---

If you access your SMA WebConnect via `https://` you should set both
`ssl: true` and `verify_ssl: false`.

Daily usage is not always available from the SMA WebConnect interface.
It is possible to get around this by using a
[utility meter](https://www.home-assistant.io/components/utility_meter)
or more recently from the Energy management feature in Home Assistant

### How to debug this addon

1. Ensure you can access your SMA from your browser

To enable detailed logging in Home Assistant, you can add the following to your configuration

```yaml
logger:
  default: info
  logs:
    homeassistant.components.sma: debug
    pysma: debug
```

## Energy Meter

This library can read the second version of the emnergy meter, there is a separate Home Assistant OS Addon that could also read older Energy Meters directly. See [Energy Meter](https://github.com/kellerza/hassio-sma-em)

### Speedwire multicast (Energy Meter and Sunny Home Manager 2.0)

SMA Energy Meters and the Sunny Home Manager 2.0 push their measurements about once per
second to the Speedwire multicast group `239.12.255.254`, UDP port `9522`. The
`pysma.speedwire` module decodes these telegrams without a password or polling:

```python
import asyncio

from pysma.speedwire import async_discover, async_listen


async def main() -> None:
    # Find the meters on the network, keyed by serial number
    meters = await async_discover(duration=3)
    print({serial: t.values["power_net"] for serial, t in meters.items()})

    # Receive every telegram; pass source_ips on hosts with several networks
    transport = await async_listen(lambda t: print(t.serial, t.values["power_net"]))
    await asyncio.sleep(10)
    transport.close()


asyncio.run(main())
```

Each telegram has the serial, SUSy ID (device type) and software version, and a
`values` dict with power (W), reactive / apparent power (var / VA), power factor,
frequency (Hz), energy counters (kWh), and per phase (`L1_`, `L2_`, `L3_`) power,
voltage (V) and current (A). `power_net` is import minus export.
