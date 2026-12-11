# CHANGELOG

<!-- version list -->

## v1.1.16 (2026-12-11)

### 

- Read operating mode, temperature, insulation and power limits over Modbus
  ([#186](https://github.com/kellerza/pysma/pull/186),
  [`dacd701`](https://github.com/kellerza/pysma/commit/dacd701873e8e070ebb668c90b7a99b78a2ada4b))


## v1.1.15 (2026-12-11)

### 

- Fall back to en-US when a language is not packaged
  ([#185](https://github.com/kellerza/pysma/pull/185),
  [`eacd649`](https://github.com/kellerza/pysma/commit/eacd649322d968902c56ca4a9059f48450a4cf6a))


## v1.1.14 (2026-12-11)

### 

- Detect Energy Meter from its values when the serial is missing
  ([#184](https://github.com/kellerza/pysma/pull/184),
  [`0eae1ad`](https://github.com/kellerza/pysma/commit/0eae1adf3125d54c6ce1546859c7b34ca0cd69eb))


## v1.1.13 (2026-12-11)

### 

- Pin uv in the release build to the publishing version
  ([#183](https://github.com/kellerza/pysma/pull/183),
  [`600ba18`](https://github.com/kellerza/pysma/commit/600ba188924a7e96551442ee8c2a21d988398841))


## v1.1.12 (2026-12-11)

### 

- Lands https://github.com/kellerza/pysma/pull/176 on main; it was merged into its stacked base
  branch. ([#182](https://github.com/kellerza/pysma/pull/182),
  [`0356842`](https://github.com/kellerza/pysma/commit/035684209c6f59438d98647c1e9dbe10d6ac9f86))

- Read inverter measurements over Modbus ([#182](https://github.com/kellerza/pysma/pull/182),
  [`0356842`](https://github.com/kellerza/pysma/commit/035684209c6f59438d98647c1e9dbe10d6ac9f86))


## v1.1.11 (2026-12-10)

### 

- Extract Energy Meter value only if sensor was detected
  ([#179](https://github.com/kellerza/pysma/pull/179),
  [`10a84bf`](https://github.com/kellerza/pysma/commit/10a84bf6cd4e13eb6fc7d054ff95361c00518e1f))

- Fix: return the readable firmware version from device_info
  ([#174](https://github.com/kellerza/pysma/pull/174),
  [`0b50a09`](https://github.com/kellerza/pysma/commit/0b50a0995599e4e8ca24c52e581cff8f3f2f95fc))


## v1.1.10 (2026-10-20)

### 

- Bump aiohttp from 3.14.3 to 3.14.5 ([#180](https://github.com/kellerza/pysma/pull/180),
  [`8dd4d44`](https://github.com/kellerza/pysma/commit/8dd4d44f05ca097afa8c3e7c0f6436a761f2c1f4))

- Bump multidict from 6.7.1 to 6.9.1 ([#181](https://github.com/kellerza/pysma/pull/181),
  [`424ded7`](https://github.com/kellerza/pysma/commit/424ded75c50cc1ec08db9384284a1be8f021563f))

- Bump python-semantic-release/python-semantic-release
  ([#177](https://github.com/kellerza/pysma/pull/177),
  [`db38c47`](https://github.com/kellerza/pysma/commit/db38c47de4b6a639e8c9afdcf8b37c68ed8b8fab))


## v1.1.9 (2026-09-30)

### 

- Add SMAModbus.device_info() from the SMA profile type label
  ([`5530181`](https://github.com/kellerza/pysma/commit/55301819ba0ba86b5c8442696e937c60d2eff475))

- Reads Nameplate.Model/Vendor/SerNum/PkgRev from the SMA unit ID (default 3),
  ([`5530181`](https://github.com/kellerza/pysma/commit/55301819ba0ba86b5c8442696e937c60d2eff475))


## v1.1.8 (2026-09-08)

### 

- Generic sensors #170
  ([`5fbca10`](https://github.com/kellerza/pysma/commit/5fbca10e8de03b4b3632d9652752c1410641ab97))


## v1.1.7 (2026-09-08)

### 

- ([#171](https://github.com/kellerza/pysma/pull/171),
  [`9e3dbc5`](https://github.com/kellerza/pysma/commit/9e3dbc58e2e0ede8aef666c9dc4d7ed81572cab7))

- ([#166](https://github.com/kellerza/pysma/pull/166),
  [`7336b17`](https://github.com/kellerza/pysma/commit/7336b1748e15827afdf759168e1999379fc09b8d))

- --- ([#171](https://github.com/kellerza/pysma/pull/171),
  [`9e3dbc5`](https://github.com/kellerza/pysma/commit/9e3dbc58e2e0ede8aef666c9dc4d7ed81572cab7))

- --- ([#155](https://github.com/kellerza/pysma/pull/155),
  [`f019588`](https://github.com/kellerza/pysma/commit/f019588cc5096bd4185a14f032c472bfa6c0c288))

- --- ([#159](https://github.com/kellerza/pysma/pull/159),
  [`fcee0a7`](https://github.com/kellerza/pysma/commit/fcee0a737dd00527e6ed5d289213244570fb7679))

- --- ([#166](https://github.com/kellerza/pysma/pull/166),
  [`7336b17`](https://github.com/kellerza/pysma/commit/7336b1748e15827afdf759168e1999379fc09b8d))

- --- ([#168](https://github.com/kellerza/pysma/pull/168),
  [`4f58d12`](https://github.com/kellerza/pysma/commit/4f58d12e14d79e51d745002f5bbcaacca50834ed))

- Bump aiohttp from 3.13.3 to 3.14.3 ([#168](https://github.com/kellerza/pysma/pull/168),
  [`4f58d12`](https://github.com/kellerza/pysma/commit/4f58d12e14d79e51d745002f5bbcaacca50834ed))

- Bump idna from 3.11 to 3.15 ([#159](https://github.com/kellerza/pysma/pull/159),
  [`fcee0a7`](https://github.com/kellerza/pysma/commit/fcee0a737dd00527e6ed5d289213244570fb7679))

- Bump pygments from 2.19.2 to 2.20.0 ([#155](https://github.com/kellerza/pysma/pull/155),
  [`f019588`](https://github.com/kellerza/pysma/commit/f019588cc5096bd4185a14f032c472bfa6c0c288))

- Bump python-semantic-release/python-semantic-release
  ([#171](https://github.com/kellerza/pysma/pull/171),
  [`9e3dbc5`](https://github.com/kellerza/pysma/commit/9e3dbc58e2e0ede8aef666c9dc4d7ed81572cab7))

- Bump the actions-deps group across 1 directory with 2 updates
  ([#166](https://github.com/kellerza/pysma/pull/166),
  [`7336b17`](https://github.com/kellerza/pysma/commit/7336b1748e15827afdf759168e1999379fc09b8d))

- Bumps [aiohttp](https://github.com/aio-libs/aiohttp) from 3.13.3 to 3.14.3.
  ([#168](https://github.com/kellerza/pysma/pull/168),
  [`4f58d12`](https://github.com/kellerza/pysma/commit/4f58d12e14d79e51d745002f5bbcaacca50834ed))

- Bumps [idna](https://github.com/kjd/idna) from 3.11 to 3.15.
  ([#159](https://github.com/kellerza/pysma/pull/159),
  [`fcee0a7`](https://github.com/kellerza/pysma/commit/fcee0a737dd00527e6ed5d289213244570fb7679))

- Bumps [pygments](https://github.com/pygments/pygments) from 2.19.2 to 2.20.0.
  ([#155](https://github.com/kellerza/pysma/pull/155),
  [`f019588`](https://github.com/kellerza/pysma/commit/f019588cc5096bd4185a14f032c472bfa6c0c288))

- Bumps the actions-deps group with 1 update:
  [python-semantic-release/python-semantic-release](https://github.com/python-semantic-release/python-semantic-release).
  ([#171](https://github.com/kellerza/pysma/pull/171),
  [`9e3dbc5`](https://github.com/kellerza/pysma/commit/9e3dbc58e2e0ede8aef666c9dc4d7ed81572cab7))

- Bumps the actions-deps group with 2 updates in the / directory:
  [actions/setup-python](https://github.com/actions/setup-python) and
  [python-semantic-release/python-semantic-release](https://github.com/python-semantic-release/python-semantic-release).
  ([#166](https://github.com/kellerza/pysma/pull/166),
  [`7336b17`](https://github.com/kellerza/pysma/commit/7336b1748e15827afdf759168e1999379fc09b8d))

- Co-authored-by: copilot-swe-agent[bot] <198982749+Copilot@users.noreply.github.com>
  ([#169](https://github.com/kellerza/pysma/pull/169),
  [`4eb7a6e`](https://github.com/kellerza/pysma/commit/4eb7a6e465c22ea5a36e5cbd40796ecf816790c3))

- Expand WebConnect/Modbus ([#173](https://github.com/kellerza/pysma/pull/173),
  [`71214c9`](https://github.com/kellerza/pysma/commit/71214c910a80c06f2bd843ae362a97c9adb64797))

- Limit Codecov upload to main ([#169](https://github.com/kellerza/pysma/pull/169),
  [`4eb7a6e`](https://github.com/kellerza/pysma/commit/4eb7a6e465c22ea5a36e5cbd40796ecf816790c3))

- Signed-off-by: dependabot[bot] <support@github.com>
  ([#171](https://github.com/kellerza/pysma/pull/171),
  [`9e3dbc5`](https://github.com/kellerza/pysma/commit/9e3dbc58e2e0ede8aef666c9dc4d7ed81572cab7))

- Signed-off-by: dependabot[bot] <support@github.com>
  ([#155](https://github.com/kellerza/pysma/pull/155),
  [`f019588`](https://github.com/kellerza/pysma/commit/f019588cc5096bd4185a14f032c472bfa6c0c288))

- Signed-off-by: dependabot[bot] <support@github.com>
  ([#159](https://github.com/kellerza/pysma/pull/159),
  [`fcee0a7`](https://github.com/kellerza/pysma/commit/fcee0a737dd00527e6ed5d289213244570fb7679))

- Signed-off-by: dependabot[bot] <support@github.com>
  ([#166](https://github.com/kellerza/pysma/pull/166),
  [`7336b17`](https://github.com/kellerza/pysma/commit/7336b1748e15827afdf759168e1999379fc09b8d))

- Signed-off-by: dependabot[bot] <support@github.com>
  ([#168](https://github.com/kellerza/pysma/pull/168),
  [`4f58d12`](https://github.com/kellerza/pysma/commit/4f58d12e14d79e51d745002f5bbcaacca50834ed))

- Updates `python-semantic-release/python-semantic-release` from 10.5.3 to 10.6.1
  ([#166](https://github.com/kellerza/pysma/pull/166),
  [`7336b17`](https://github.com/kellerza/pysma/commit/7336b1748e15827afdf759168e1999379fc09b8d))


## v1.1.6 (2026-06-30)

### 

- _request_json retried only ServerDisconnectedError; asyncio.TimeoutError
  ([#164](https://github.com/kellerza/pysma/pull/164),
  [`be86cb3`](https://github.com/kellerza/pysma/commit/be86cb36f07ad53cad66e7ed6d8937c534556b6b))

- Co-authored-by: Claude Opus 4.8 <noreply@anthropic.com>
  ([#164](https://github.com/kellerza/pysma/pull/164),
  [`be86cb3`](https://github.com/kellerza/pysma/commit/be86cb36f07ad53cad66e7ed6d8937c534556b6b))

- Measured on a real inverter on a 64-86% packet-loss link, per-poll success
  ([#164](https://github.com/kellerza/pysma/pull/164),
  [`be86cb3`](https://github.com/kellerza/pysma/commit/be86cb36f07ad53cad66e7ed6d8937c534556b6b))

- Retry transient request failures with a short per-attempt timeout
  ([#164](https://github.com/kellerza/pysma/pull/164),
  [`be86cb3`](https://github.com/kellerza/pysma/commit/be86cb36f07ad53cad66e7ed6d8937c534556b6b))


## v1.1.5 (2026-06-30)

### 

- ([#162](https://github.com/kellerza/pysma/pull/162),
  [`b9ec903`](https://github.com/kellerza/pysma/commit/b9ec903d6a7a13a60848c8da099ca1eeaa31e074))

- --- ([#162](https://github.com/kellerza/pysma/pull/162),
  [`b9ec903`](https://github.com/kellerza/pysma/commit/b9ec903d6a7a13a60848c8da099ca1eeaa31e074))

- Bump the actions-deps group across 1 directory with 2 updates
  ([#162](https://github.com/kellerza/pysma/pull/162),
  [`b9ec903`](https://github.com/kellerza/pysma/commit/b9ec903d6a7a13a60848c8da099ca1eeaa31e074))

- Bumps the actions-deps group with 2 updates in the / directory:
  [actions/checkout](https://github.com/actions/checkout) and
  [codecov/codecov-action](https://github.com/codecov/codecov-action).
  ([#162](https://github.com/kellerza/pysma/pull/162),
  [`b9ec903`](https://github.com/kellerza/pysma/commit/b9ec903d6a7a13a60848c8da099ca1eeaa31e074))

- Signed-off-by: dependabot[bot] <support@github.com>
  ([#162](https://github.com/kellerza/pysma/pull/162),
  [`b9ec903`](https://github.com/kellerza/pysma/commit/b9ec903d6a7a13a60848c8da099ca1eeaa31e074))

- Updates `codecov/codecov-action` from 5 to 7 ([#162](https://github.com/kellerza/pysma/pull/162),
  [`b9ec903`](https://github.com/kellerza/pysma/commit/b9ec903d6a7a13a60848c8da099ca1eeaa31e074))


## v1.1.4 (2026-03-18)

### 

- Deps
  ([`63058ff`](https://github.com/kellerza/pysma/commit/63058ffe9c146051c803bbc78128d74ba0848adb))


## v1.1.3 (2026-02-22)

### 

- Dataclass & zuban type check
  ([`3e808b8`](https://github.com/kellerza/pysma/commit/3e808b883badb87f477089f1f20265fe835d86bc))


## v1.1.2 (2026-02-20)

### 

- --- ([#150](https://github.com/kellerza/pysma/pull/150),
  [`0d724d2`](https://github.com/kellerza/pysma/commit/0d724d2820985f81ff5d6a2f62c6f3c4641b83a8))

- Signed-off-by: dependabot[bot] <support@github.com>
  ([#150](https://github.com/kellerza/pysma/pull/150),
  [`0d724d2`](https://github.com/kellerza/pysma/commit/0d724d2820985f81ff5d6a2f62c6f3c4641b83a8))

- Update uv-build requirement in the dev-deps group
  ([#150](https://github.com/kellerza/pysma/pull/150),
  [`0d724d2`](https://github.com/kellerza/pysma/commit/0d724d2820985f81ff5d6a2f62c6f3c4641b83a8))

- Updates `uv-build` to 0.10.0 ([#150](https://github.com/kellerza/pysma/pull/150),
  [`0d724d2`](https://github.com/kellerza/pysma/commit/0d724d2820985f81ff5d6a2f62c6f3c4641b83a8))

- Updates the requirements on [uv-build](https://github.com/astral-sh/uv) to permit the latest
  version. ([#150](https://github.com/kellerza/pysma/pull/150),
  [`0d724d2`](https://github.com/kellerza/pysma/commit/0d724d2820985f81ff5d6a2f62c6f3c4641b83a8))


## v1.1.1 (2026-02-03)

### 

- ([#147](https://github.com/kellerza/pysma/pull/147),
  [`a760854`](https://github.com/kellerza/pysma/commit/a7608548d35e21cec9c18e956ba3a08cd008c0ed))

- ([#149](https://github.com/kellerza/pysma/pull/149),
  [`fab73ef`](https://github.com/kellerza/pysma/commit/fab73ef81a33fd5da897b8233a53d4b9e6cc8c23))

- --- ([#147](https://github.com/kellerza/pysma/pull/147),
  [`a760854`](https://github.com/kellerza/pysma/commit/a7608548d35e21cec9c18e956ba3a08cd008c0ed))

- --- ([#149](https://github.com/kellerza/pysma/pull/149),
  [`fab73ef`](https://github.com/kellerza/pysma/commit/fab73ef81a33fd5da897b8233a53d4b9e6cc8c23))

- Bump python-semantic-release/python-semantic-release
  ([#147](https://github.com/kellerza/pysma/pull/147),
  [`a760854`](https://github.com/kellerza/pysma/commit/a7608548d35e21cec9c18e956ba3a08cd008c0ed))

- Bump the dev-deps group across 1 directory with 3 updates
  ([#149](https://github.com/kellerza/pysma/pull/149),
  [`fab73ef`](https://github.com/kellerza/pysma/commit/fab73ef81a33fd5da897b8233a53d4b9e6cc8c23))

- Bumps the actions-deps group with 1 update:
  [python-semantic-release/python-semantic-release](https://github.com/python-semantic-release/python-semantic-release).
  ([#147](https://github.com/kellerza/pysma/pull/147),
  [`a760854`](https://github.com/kellerza/pysma/commit/a7608548d35e21cec9c18e956ba3a08cd008c0ed))

- Bumps the dev-deps group with 3 updates in the / directory:
  [jmespath](https://github.com/jmespath/jmespath.py), [mypy](https://github.com/python/mypy) and
  [pyproject-fmt](https://github.com/tox-dev/toml-fmt).
  ([#149](https://github.com/kellerza/pysma/pull/149),
  [`fab73ef`](https://github.com/kellerza/pysma/commit/fab73ef81a33fd5da897b8233a53d4b9e6cc8c23))

- Signed-off-by: dependabot[bot] <support@github.com>
  ([#147](https://github.com/kellerza/pysma/pull/147),
  [`a760854`](https://github.com/kellerza/pysma/commit/a7608548d35e21cec9c18e956ba3a08cd008c0ed))

- Signed-off-by: dependabot[bot] <support@github.com>
  ([#149](https://github.com/kellerza/pysma/pull/149),
  [`fab73ef`](https://github.com/kellerza/pysma/commit/fab73ef81a33fd5da897b8233a53d4b9e6cc8c23))

- Updates `mypy` from 1.19.0 to 1.19.1 ([#149](https://github.com/kellerza/pysma/pull/149),
  [`fab73ef`](https://github.com/kellerza/pysma/commit/fab73ef81a33fd5da897b8233a53d4b9e6cc8c23))

- Updates `pyproject-fmt` from 2.11.1 to 2.12.1 ([#149](https://github.com/kellerza/pysma/pull/149),
  [`fab73ef`](https://github.com/kellerza/pysma/commit/fab73ef81a33fd5da897b8233a53d4b9e6cc8c23))


## v1.1.0 (2026-01-06)

### 

- ([#142](https://github.com/kellerza/pysma/pull/142),
  [`8ee04ca`](https://github.com/kellerza/pysma/commit/8ee04cae9f0ebed56090d4c55c83f2d186bb2242))

- ([#137](https://github.com/kellerza/pysma/pull/137),
  [`fb2f882`](https://github.com/kellerza/pysma/commit/fb2f88264fb99d795494b0ce87b69ef6ea2bc7e4))

- --- ([#145](https://github.com/kellerza/pysma/pull/145),
  [`66c2941`](https://github.com/kellerza/pysma/commit/66c294147b2c0b3318e3041d98ad60dd24049643))

- --- ([#142](https://github.com/kellerza/pysma/pull/142),
  [`8ee04ca`](https://github.com/kellerza/pysma/commit/8ee04cae9f0ebed56090d4c55c83f2d186bb2242))

- --- ([#137](https://github.com/kellerza/pysma/pull/137),
  [`fb2f882`](https://github.com/kellerza/pysma/commit/fb2f88264fb99d795494b0ce87b69ef6ea2bc7e4))

- Bump aiohttp from 3.13.1 to 3.13.3 ([#145](https://github.com/kellerza/pysma/pull/145),
  [`66c2941`](https://github.com/kellerza/pysma/commit/66c294147b2c0b3318e3041d98ad60dd24049643))

- Bump the actions-deps group across 1 directory with 2 updates
  ([#137](https://github.com/kellerza/pysma/pull/137),
  [`fb2f882`](https://github.com/kellerza/pysma/commit/fb2f88264fb99d795494b0ce87b69ef6ea2bc7e4))

- Bump the dev-deps group with 3 updates ([#142](https://github.com/kellerza/pysma/pull/142),
  [`8ee04ca`](https://github.com/kellerza/pysma/commit/8ee04cae9f0ebed56090d4c55c83f2d186bb2242))

- Bumps the actions-deps group with 2 updates in the / directory:
  [actions/checkout](https://github.com/actions/checkout) and
  [python-semantic-release/python-semantic-release](https://github.com/python-semantic-release/python-semantic-release).
  ([#137](https://github.com/kellerza/pysma/pull/137),
  [`fb2f882`](https://github.com/kellerza/pysma/commit/fb2f88264fb99d795494b0ce87b69ef6ea2bc7e4))

- Bumps the dev-deps group with 3 updates: [mypy](https://github.com/python/mypy),
  [pyproject-fmt](https://github.com/tox-dev/toml-fmt) and
  [pytest](https://github.com/pytest-dev/pytest).
  ([#142](https://github.com/kellerza/pysma/pull/142),
  [`8ee04ca`](https://github.com/kellerza/pysma/commit/8ee04cae9f0ebed56090d4c55c83f2d186bb2242))

- Signed-off-by: dependabot[bot] <support@github.com>
  ([#145](https://github.com/kellerza/pysma/pull/145),
  [`66c2941`](https://github.com/kellerza/pysma/commit/66c294147b2c0b3318e3041d98ad60dd24049643))

- Signed-off-by: dependabot[bot] <support@github.com>
  ([#142](https://github.com/kellerza/pysma/pull/142),
  [`8ee04ca`](https://github.com/kellerza/pysma/commit/8ee04cae9f0ebed56090d4c55c83f2d186bb2242))

- Signed-off-by: dependabot[bot] <support@github.com>
  ([#137](https://github.com/kellerza/pysma/pull/137),
  [`fb2f882`](https://github.com/kellerza/pysma/commit/fb2f88264fb99d795494b0ce87b69ef6ea2bc7e4))

- Updates `pyproject-fmt` from 2.11.0 to 2.11.1 ([#142](https://github.com/kellerza/pysma/pull/142),
  [`8ee04ca`](https://github.com/kellerza/pysma/commit/8ee04cae9f0ebed56090d4c55c83f2d186bb2242))

- Updates `pytest` from 8.4.2 to 9.0.2 ([#142](https://github.com/kellerza/pysma/pull/142),
  [`8ee04ca`](https://github.com/kellerza/pysma/commit/8ee04cae9f0ebed56090d4c55c83f2d186bb2242))

- Updates `python-semantic-release/python-semantic-release` from 10.4.1 to 10.5.2
  ([#137](https://github.com/kellerza/pysma/pull/137),
  [`fb2f882`](https://github.com/kellerza/pysma/commit/fb2f88264fb99d795494b0ce87b69ef6ea2bc7e4))

- Use local language files ([#144](https://github.com/kellerza/pysma/pull/144),
  [`418c082`](https://github.com/kellerza/pysma/commit/418c082fe5b2101773aafc614a680704c399bd62))

### :rocket:

- :rocket: upgrade
  ([`a3361bf`](https://github.com/kellerza/pysma/commit/a3361bfe2e98663451a2d62a7bdaa474d8472c9f))


## v1.0.3 (2025-10-27)

### 

- Update project metadata ([#131](https://github.com/kellerza/pysma/pull/131),
  [`bb5edb0`](https://github.com/kellerza/pysma/commit/bb5edb0f0329804190152441dcc504ff9ce2de2d))


## v1.0.2 (2025-10-22)

### 

- Improve typing and return DeviceInfo
  ([`e21bb6c`](https://github.com/kellerza/pysma/commit/e21bb6ce0cb3ca18e1fa6d2abe38aacb5dfc87e1))

- More typing
  ([`6edae4e`](https://github.com/kellerza/pysma/commit/6edae4efd9f4f363cbb0aead5866a3dc2130c86e))


## v1.0.1 (2025-10-22)

### 

- Typing & exports
  ([`dbc63b8`](https://github.com/kellerza/pysma/commit/dbc63b8fd2e5843b6dcdee0f421d1aa88e311b43))


## v1.0.0 (2025-10-21)

- Initial Release
