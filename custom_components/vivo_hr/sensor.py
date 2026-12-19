import asyncio
from .zones import DEFAULT_MAX, zone_attributes
import logging
from contextlib import suppress
from bleak import BleakClient
from homeassistant.components import bluetooth
from homeassistant.components.sensor import SensorEntity, SensorStateClass
from homeassistant.core import callback

LOG = logging.getLogger(__name__)
CHAR = "00002a37-0000-1000-8000-00805f9b34fb"

def decode(data):
    if len(data) < 2 or data[0] & 6 == 4:
        return None
    size = 2 if data[0] & 1 else 1
    if len(data) <= size:
        return None
    return int.from_bytes(data[1:1+size], "little") or None

async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([LivePulse(entry)])

class LivePulse(SensorEntity):
    _attr_name = "Vivo HR Live"
    _attr_should_poll = False
    _attr_force_update = True
    _attr_available = False
    _attr_icon = "mdi:heart-pulse"
    _attr_native_unit_of_measurement = "bpm"
    _attr_state_class = SensorStateClass.MEASUREMENT


    def __init__(self, entry):
        self.entry = entry
        self.maximum = entry.options.get("max_hr", DEFAULT_MAX)
        self._attr_extra_state_attributes = zone_attributes(None, self.maximum)
        self.address = entry.data["address"]
        self._attr_unique_id = entry.entry_id

    async def async_added_to_hass(self):
        self.task = self.entry.async_create_background_task(
            self.hass, self.listen(), "Vivo HR notifications"
        )

    async def async_will_remove_from_hass(self):
        self.task.cancel()
        with suppress(asyncio.CancelledError):
            await self.task

    @callback
    def publish(self, value):
        if value is None and not self._attr_available:
            return
        self._attr_available = value is not None
        self._attr_native_value = value
        self._attr_extra_state_attributes = zone_attributes(value, self.maximum)
        self.async_write_ha_state()

    async def listen(self):
        while True:
            try:
                device = bluetooth.async_ble_device_from_address(
                    self.hass, self.address, connectable=True
                )
                if device:
                    await self.session(device)
            except Exception as err:
                LOG.debug("Retrying HR connection: %s", err)
            finally:
                self.publish(None)
            await asyncio.sleep(8)

    async def session(self, device):
        queue = asyncio.Queue()
        client = BleakClient(device, disconnected_callback=lambda _: queue.put_nowait(False), timeout=12)
        try:
            async with asyncio.timeout(25):
                await client.connect()
                await client.start_notify(CHAR, lambda _, data: queue.put_nowait(decode(data)))
            while True:
                value = await asyncio.wait_for(queue.get(), 5)
                if value is False:
                    return
                self.publish(value)
        finally:
            self.publish(None)
            with suppress(Exception):
                async with asyncio.timeout(6):
                    await client.disconnect()
