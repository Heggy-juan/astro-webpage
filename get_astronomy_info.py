import numpy as np
import json
from skyfield.api import load, wgs84, utc
from skyfield.almanac import find_discrete, risings_and_settings, meridian_transits
from datetime import datetime, timedelta
import pytz

def get_astronomy_info(lat=40.39, lon=117.57, alt=890):
    ts = load.timescale()
    now_utc = datetime.now(utc)
    t = ts.utc(now_utc)

    eph = load('WebPage/data/de421.bsp')
    earth = eph['earth']
    sun = eph['sun']
    moon = eph['moon']
    topos = wgs84.latlon(lat, lon, elevation_m=alt)
    observer = earth + topos

    # 方位与高度
    astrometric_sun = observer.at(t).observe(sun).apparent()
    astrometric_moon = observer.at(t).observe(moon).apparent()
    alt_sun, az_sun, _ = astrometric_sun.altaz()
    alt_moon, az_moon, _ = astrometric_moon.altaz()

    # 月相
    phase_angle = astrometric_moon.separation_from(astrometric_sun)
    moon_phase = (1 + np.cos(phase_angle.radians)) / 2 * 100

    # 时间范围
    t0 = ts.utc((now_utc - timedelta(days=1)).replace(hour=12))
    t1 = ts.utc((now_utc + timedelta(days=1)).replace(hour=12))

    # 升落事件
    f_sun = risings_and_settings(eph, sun, topos)
    t_sun, y_sun = find_discrete(t0, t1, f_sun)
    f_moon = risings_and_settings(eph, moon, topos)
    t_moon, y_moon = find_discrete(t0, t1, f_moon)

    # 中天事件
    f_transit_sun = meridian_transits(eph, sun, topos)
    t_transit_sun, _ = find_discrete(t0, t1, f_transit_sun)
    f_transit_moon = meridian_transits(eph, moon, topos)
    t_transit_moon, _ = find_discrete(t0, t1, f_transit_moon)

    # 时间格式转换
    local_tz = pytz.timezone('Asia/Shanghai')
    def fmt(ti):
        return ti.utc_datetime().astimezone(local_tz).strftime("%H:%M:%S") if ti is not None else "--"

    def get_event_time(t_array, y_array, ev):
        for t_, y_ in zip(t_array, y_array):
            if y_ == ev:
                return t_
        return None

    sun_rise = get_event_time(t_sun, y_sun, 1)
    sun_set = get_event_time(t_sun, y_sun, 0)
    moon_rise = get_event_time(t_moon, y_moon, 1)
    moon_set = get_event_time(t_moon, y_moon, 0)
    sun_transit = t_transit_sun[0] if len(t_transit_sun) > 0 else None
    moon_transit = t_transit_moon[0] if len(t_transit_moon) > 0 else None

    beijing_time = now_utc.astimezone(local_tz).strftime("%Y-%m-%d %H:%M:%S")
    julian_date = f"{t.tt:.2f}"

    return {
        'beijing_time': beijing_time,
        'utc_time': now_utc.strftime('%Y-%m-%d %H:%M:%S'),
        'julian_date': julian_date,
        'moon_phase': f"{moon_phase:.4f}%",
        'moon_altitude': alt_moon.dstr(),
        'moon_azimuth': az_moon.dstr(),
        'moon_rise': fmt(moon_rise),
        'moon_set': fmt(moon_set),
        'moon_transit': fmt(moon_transit),
        'sun_altitude': alt_sun.dstr(),
        'sun_azimuth': az_sun.dstr(),
        'sunrise': fmt(sun_rise),
        'sunset': fmt(sun_set),
        'sun_transit': fmt(sun_transit)
    }

if __name__ == "__main__":
    result = get_astronomy_info()
    print(json.dumps(result, indent=2, ensure_ascii=False))
