"""V292 deterministic procedural race weather for the validated 18-GP calendar."""
from __future__ import annotations
import hashlib, random
from typing import Any
from V114.f1_new_game_setup_v114 import OFFICIAL_GPS

VERSION = "V292"
# air centre C, seasonal spread C, humidity %, rain-session chance %, wind km/h, solar track uplift C
# German rain priors calibrated in V352 from monthly/seasonal wet-day climatology:
# Hockenheim July 32% (WeatherSpark); Nürburgring autumn 27% (WeatherSpark).
# These are climatological proxies for a race session, not historical race observations.
CLIMATE_PROFILES = {
"Abu Dhabi":(27,5,48,3,14,17),"Mexico":(21,5,48,18,10,13),"Canada":(19,7,58,24,13,12),
"Brazil":(25,5,72,35,11,11),"Australia":(23,6,55,20,16,15),"Silverstone":(17,6,72,38,18,9),
"Monza":(23,6,58,18,10,15),"Imola":(22,6,62,22,9,14),"Espagne":(25,6,52,12,10,18),
"Autriche":(19,6,68,30,12,11),"Hockenheim":(21,7,66,32,12,12),"Nürburgring":(16,7,74,27,15,8),
"Zandvoort":(18,5,76,32,22,9),"Japon":(22,7,68,30,14,12),"Belgique":(16,7,78,40,17,8),
"Bahreïn":(28,6,42,2,16,19),"États-Unis":(24,7,55,20,13,15),"Chine":(20,6,66,24,14,11),
}
class ProceduralWeatherError(ValueError):
    """Invalid circuit, seed, lap count, or scenario override."""

def climate_profile_v292(gp: str) -> dict[str, float]:
    if gp not in OFFICIAL_GPS:
        raise ProceduralWeatherError(f"Unknown official Grand Prix: {gp!r}")
    air, spread, humidity, rain, wind, solar = CLIMATE_PROFILES[gp]
    return {"air_temp_c_centre":air,"seasonal_spread_c":spread,"humidity_pct":humidity,
            "rain_session_chance_pct":rain,"wind_kph_centre":wind,"solar_track_uplift_c":solar,
            "data_origin":"generated_game_climate_profile"}

def _stable_seed(gp: str, seed: int | str) -> int:
    payload=f"{VERSION}|{gp}|{type(seed).__name__}|{seed}".encode("utf-8")
    return int.from_bytes(hashlib.sha256(payload).digest()[:8],"big")

def generate_race_weather_v292(gp: str, race_laps: int, seed: int | str,
                               *, rain_override: bool | None=None) -> dict[str, Any]:
    """Generate a reproducible lap-by-lap weather timeline."""
    profile=climate_profile_v292(gp)
    if type(race_laps) is not int or not 1<=race_laps<=200:
        raise ProceduralWeatherError("race_laps must be an integer from 1 to 200")
    if isinstance(seed,bool) or not isinstance(seed,(int,str)) or (isinstance(seed,str) and not seed):
        raise ProceduralWeatherError("seed must be a non-empty string or integer")
    if rain_override is not None and type(rain_override) is not bool:
        raise ProceduralWeatherError("rain_override must be true, false, or None")
    rng=random.Random(_stable_seed(gp,seed))
    rains=rng.random()*100<profile["rain_session_chance_pct"] if rain_override is None else rain_override
    start=rng.randint(max(1,int(race_laps*.15)),max(1,int(race_laps*.72))) if rains else None
    duration=rng.randint(max(1,race_laps//12),max(1,race_laps//4)) if rains else 0
    peak=rng.uniform(48,96) if rains else 0.0
    air_base=profile["air_temp_c_centre"]+rng.uniform(-profile["seasonal_spread_c"]/2,profile["seasonal_spread_c"]/2)
    wind=max(0.0,profile["wind_kph_centre"]+rng.uniform(-4,4))
    humidity_base=profile["humidity_pct"]+rng.uniform(-8,8)
    wetness=0.0
    timeline=[]
    for lap in range(1,race_laps+1):
        in_window=bool(rains and start<=lap<start+duration)
        if in_window:
            progress=min(1.0,(lap-start+1)/max(1.0,duration/2))
            wetness=min(100.0,wetness+peak/max(1,duration)*2)
            wetness=min(wetness,peak*progress if progress<1 else peak)
        else:
            wetness=max(0.0,wetness-rng.uniform(1.5,4.5))
        cloud=.35 if in_window else (.12 if wetness>10 else 0.0)
        air=air_base+.7*(lap/race_laps-.5)-cloud*2
        track=air+profile["solar_track_uplift_c"]*(1-wetness/125)-cloud*5
        humidity=min(100.0,max(15.0,humidity_base+wetness*.18+(5 if in_window else 0)))
        condition="WET" if wetness>=70 else "INTERMEDIATE" if wetness>=30 else "TRANSITION" if wetness>20 else "DRY"
        timeline.append({"lap":lap,"condition":condition,"air_temp_c":round(air,1),
          "track_temp_c":round(track,1),"humidity_pct":round(humidity,1),"wind_kph":round(wind,1),
          "track_wetness":round(wetness,1),"rainfall":"RAIN" if in_window else "NONE"})
    return {"version":VERSION,"gp":gp,"seed":seed,"race_laps":race_laps,
      "data_origin":"procedurally_generated_game_weather","historical_observation":False,
      "climate_profile":profile,"rain_scenario":"RAIN" if rains else "DRY",
      "rain_window":{"start_lap":start,"end_lap":min(race_laps,start+duration-1)} if rains else None,
      "timeline":timeline,"deterministic":True}

__all__=["VERSION","CLIMATE_PROFILES","ProceduralWeatherError","climate_profile_v292","generate_race_weather_v292"]
