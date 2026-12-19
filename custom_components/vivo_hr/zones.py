DEFAULT_MAX = 179
STARTS = (50, 60, 70, 80, 90)
NAMES = ("Below Z1", "Warm Up", "Easy", "Aerobic", "Threshold", "Maximum")
COLORS = ("#FFFFFF", "#B6BEC9", "#49A6FF", "#42D676", "#FF982E", "#FF5058")


def zone_attributes(hr, maximum):
    starts = [(maximum * pct + 50) // 100 for pct in STARTS]
    zone = sum(hr >= start for start in starts) if hr else None
    return {
        "vivo_hr_source": "ble_gatt",
        "max_hr": maximum,
        "zone_starts_bpm": starts,
        "zone": zone,
        "zone_name": NAMES[zone] if hr else None,
        "zone_color": COLORS[zone] if hr else None,
        "percent_max_hr": round(100 * hr / maximum, 1) if hr else None,
        "above_max": hr > maximum if hr else None,
    }
