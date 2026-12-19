# Vivo HR Live

A local Home Assistant heart rate sensor for the Garmin vívoactive 6 using standard Bluetooth LE Heart Rate notifications. Independent community project. Experimental, tested with simulated packets only. Not a medical device.

## Install with HACS

1. In HACS open the menu and choose Custom repositories.
2. Add https://github.com/samwaes/vivo-hr-live as an Integration.
3. Download Vivo HR Live and restart Home Assistant.
4. Disconnect other Bluetooth heart rate clients. Start Broadcast Heart Rate on the watch within range of a connectable Bluetooth adapter or an active ESPHome Bluetooth proxy with a free connection slot.
5. Wait 20 seconds. In Settings > Devices & services > Add integration, select Vivo HR Live and select your watch.

## Operation

The integration listens to service 180D and characteristic 2A37. It tracks one Bluetooth address. If that address changes, remove the entry and add it again. It retries when the device becomes available. The sensor goes unavailable after five seconds without data or when contact is reported lost.

The watch must be broadcasting. Garmin Connect sync alone is insufficient. Home Assistant Recorder can retain frequent measurements, increasing database size. Review retention and access to your health data. No cloud account is required.

To uninstall, remove the integration entry first, then remove the download in HACS and restart Home Assistant.

## 1.1.0 | Heart rate zones

Set maximum heart rate under Configure (default 179 bpm, not a recommendation). The sensor exposes max_hr, percent_max_hr, zone_starts_bpm, zone, zone_name, zone_color and above_max. Zone starts at 50, 60, 70, 80 and 90 percent are rounded to the nearest whole bpm, halves up. Below zone 1 the zone is 0. Above maximum the zone remains 5 with above_max set. This is a local calculation, not a Garmin profile sync.
