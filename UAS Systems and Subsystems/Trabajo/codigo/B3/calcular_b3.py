"""Balance y presupuestos B3 con métodos del Tema 4. Solo biblioteca estándar."""

import csv
import json
import math
from pathlib import Path


ROOT = Path(__file__).resolve().parent
DATA = json.loads((ROOT / "datos.json").read_text(encoding="utf-8"))
C = DATA["constantes"]["c_m_s"]
DB_POWER = 10
DB_FIELD = 20
ISOTROPIC_FACTOR = 4
DOUBLE_DISTANCE_POWER_RATIO = 4
M_PER_KM = 1000
FRESNEL_SAMPLES = 1000
W_PER_MW = 0.001
BITS_PER_BYTE = 8
US_PER_S = 1e6
BIT_PER_KBIT = 1000
PERCENT = 100
MIN_PER_H = 60
SELECTED_MOUND_M = 1
EXERCISE_RANGE_KM = 7.04
EXERCISE_ALT_RANGE_KM = 2.91
EXERCISE_RANGE_TOL_KM = 0.02
EXERCISE_DOUBLE_DB = 6.02
EXERCISE_DOUBLE_TOL_DB = 0.01


def db(power_ratio):
    return DB_POWER * math.log10(power_ratio)


def loss_free_space(distance_m, frequency_hz):
    return DB_FIELD * math.log10(ISOTROPIC_FACTOR * math.pi * distance_m * frequency_hz / C)


def exercise():
    original = DATA["ejercicio"]
    budget = original["pire_dBm"] + original["ganancia_rx_dBi"] - original["sensibilidad_dBm"]
    factor = DB_POWER ** (budget / DB_FIELD) * C / (ISOTROPIC_FACTOR * math.pi)
    return {
        "alcance_km": factor / original["f_Hz"] / M_PER_KM,
        "alcance_alternativo_km": factor / original["f_alternativa_Hz"] / M_PER_KM,
        "incremento_doble_distancia_dB": db(DOUBLE_DISTANCE_POWER_RATIO),
        "ganancia_doble_distancia_dBi": original["ganancia_rx_dBi"] + db(DOUBLE_DISTANCE_POWER_RATIO),
    }


def geometry():
    mission = DATA["mision"]
    result = {}
    for name, (sx, sy) in mission["estaciones_xy_m"].items():
        corners = [(x, y) for west, east, south, north in mission["envolventes_m"]
                   for x in (west, east) for y in (south, north)]
        horizontal = max(math.hypot(x - sx, y - sy) for x, y in corners)
        result[name] = {"horizontal_m": horizontal,
                        "oblicua_cota_m": math.hypot(horizontal, mission["cota_diferencia_alturas_m"])}
    return result


def clearance(distance, ground_height, mound_height, wavelength):
    profile = DATA["perfil"]
    aircraft_height = profile["cultivo_m"] + DATA["mision"]["altura_sobre_cultivo_m"]
    minimum = float("inf")
    samples = []
    for i in range(FRESNEL_SAMPLES + 1):
        x = i / FRESNEL_SAMPLES
        mound = mound_height * max(0, 1 - abs(x - profile["lomo_centro_fraccion"])
                                    / profile["lomo_semiancho_fraccion"])
        line = ground_height + x * (aircraft_height - ground_height)
        radius = math.sqrt(wavelength * distance * x * (1 - x))
        obstacle = profile["cultivo_m"] + mound
        clearance_above = line - obstacle - profile["fraccion_fresnel"] * radius
        minimum = min(minimum, clearance_above)
        samples.append((distance * x, obstacle, line, line - profile["fraccion_fresnel"] * radius))
    return minimum, samples


def reflection(distance, ground_height, aircraft_height, wavelength, coefficient):
    direct = math.hypot(distance, ground_height - aircraft_height)
    reflected = math.hypot(distance, ground_height + aircraft_height)
    amplitude = coefficient * direct / reflected
    phase = 2 * math.pi * (reflected - direct) / wavelength
    coherent = db(1 + amplitude**2 - 2 * amplitude * math.cos(phase))
    lower = db((1 - amplitude)**2)
    return coherent, lower


def radio_analysis(central_horizontal):
    radio, profile, mission = DATA["radio"], DATA["perfil"], DATA["mision"]
    wavelength = C / radio["f_Hz"]
    feed = radio["perdida_RF_adoptada_por_extremo_dB"]
    power = radio["potencia_conducida_objetivo_dBm"]
    thermal = db(DATA["constantes"]["k_J_K"] * radio["T_ruido_K"] * radio["B_Hz"] / W_PER_MW)
    link_rows, clearance_rows, reflection_rows, orientation_rows = [], [], [], []
    selected_profile = []
    for case, distance in (("Lateral central", central_horizontal), ("Envolvente", mission["alcance_m"])):
        free = loss_free_space(distance, radio["f_Hz"])
        budget = {}
        for direction, tx, rx in (("Subida", "tierra", "avion"), ("Bajada", "avion", "tierra")):
            tx_gain, rx_gain = radio[f"ganancia_max_{tx}_dBi"], radio[f"ganancia_max_{rx}_dBi"]
            pire = power + tx_gain - feed
            received = pire + rx_gain - feed - free
            margin = received - radio["sensibilidad_dBm"]
            budget[direction] = margin
            link_rows.append((case, direction, distance, power, pire, rx_gain, free, received, margin, received - thermal))
        for height in profile["antena_tierra_m"]:
            for mound in profile["lomo_alturas_m"]:
                minimum, samples = clearance(distance, height, mound, wavelength)
                clearance_rows.append((case, distance, height, mound, minimum))
                if case == "Envolvente" and height == profile["seleccion_tierra_m"] and mound == SELECTED_MOUND_M:
                    selected_profile = samples
        air_height = profile["cultivo_m"] + mission["altura_sobre_cultivo_m"]
        for beta in profile["coeficientes_reflexion_amplitud"]:
            coherent, lower = reflection(distance, profile["seleccion_tierra_m"], air_height, wavelength, beta)
            reflection_rows.append((case, distance, beta, coherent, lower))
            for roll in radio["alabeo_deg"]:
                pol = db(math.cos(math.radians(roll)) ** 2)
                for deficit in radio["deficit_instalacion_dB"]:
                    orientation_rows.append((case, beta, roll, deficit, pol, lower,
                                             budget["Subida"] + pol + lower - deficit,
                                             budget["Bajada"] + pol + lower - deficit))
    return {
        "lambda_m": wavelength, "ruido_termico_dBm": thermal,
        "balances": link_rows, "fresnel": clearance_rows, "reflexion": reflection_rows,
        "orientacion": orientation_rows, "perfil_elegido": selected_profile,
    }


def traffic():
    config = DATA["trafico"]
    app_overhead = config["mavlink2_firmado_B"] + config["IP_udp_B"]
    rate = DATA["radio"]["tasa_fisica_bit_s"]
    result = {}
    for scenario in ("nominal", "estres"):
        by_direction = {}
        for direction in ("subida", "bajada"):
            useful, ip, radio, frames = 0, 0, 0, 0
            for message in config["payloads"]:
                if message["sentido"] != direction:
                    continue
                count = message[f"{scenario}_s"]
                if message["flujo"].startswith("E07"):
                    count = config[f"tramas_rtcm_{scenario}_s"]
                    useful += config[f"rtcm_{scenario}_B_s"]
                else:
                    useful += message["util_F2_B"] * count
                wire_frames = count * message.get("tramas_por_envio", 1)
                extent = message["payload_max_B"] * count + app_overhead * wire_frames
                ip += extent
                radio += extent + config["mac_cifrado_estimado_B"] * wire_frames
                frames += wire_frames
            airtime = BITS_PER_BYTE * radio / rate + frames * config["reserva_servicio_por_trama_us"] / US_PER_S
            by_direction[direction] = {"util_kbit_s": BITS_PER_BYTE * useful / BIT_PER_KBIT,
                                       "IP_kbit_s": BITS_PER_BYTE * ip / BIT_PER_KBIT,
                                       "radio_kbit_s": BITS_PER_BYTE * radio / BIT_PER_KBIT, "tramas_s": frames,
                                       "ocupacion_pct": PERCENT * airtime}
        combined = sum(item["ocupacion_pct"] for item in by_direction.values())
        result[scenario] = {**by_direction, "ocupacion_conjunta_pct": combined,
                            "ocupacion_una_repeticion_pct": 2 * combined}
    result["carga_previa_util_kbit_s"] = (BITS_PER_BYTE * config["archivo_previo_B"]
                                          / config["tiempo_carga_s"] / BIT_PER_KBIT)
    return result


def hardware():
    inputs = DATA["hardware"]
    mission = DATA["mision"]
    main = inputs["radio_W_max"] / inputs["convertidor_eta_tipica_ensayo"]
    ground = inputs["radio_W_max"] + inputs["base_V"] * inputs["base_A_aprox"]
    duration_h = (mission["operacion_min"] + mission["reserva_min"]) / MIN_PER_H
    partial_mass = inputs["radio_g_distribuidor"] + inputs["convertidor_g_ficha"] + inputs["baliza_g_ficha"]
    return {
        "masa_aerea_parcial_g": partial_mass,
        "masa_aerea_presupuestada_g": partial_mass + inputs["accesorios_aeronave_g_provision"],
        "masa_tierra_parcial_g": inputs["radio_g_distribuidor"] + inputs["base_g_ficha"],
        "bus_avion_W_estimado": main, "bus_avion_W_eta_80": inputs["radio_W_max"] / inputs["convertidor_sensibilidad_eta"],
        "bus_avion_energia_Wh": main * duration_h,
        "bus_avion_reserva_Wh": main * mission["reserva_min"] / MIN_PER_H,
        "baliza_W_medio_bateria": inputs["baliza_V_bateria"] * inputs["baliza_A_medio"],
        "tierra_W_parcial": ground, "tierra_Wh_parcial": ground * duration_h,
        "USD_avion_parcial": inputs["radio_USD_oficial"] + inputs["baliza_USD_tienda"],
        "USD_tierra_parcial": inputs["radio_USD_oficial"] + inputs["base_USD_oficial"],
    }


def write_rows(path, headings, rows):
    with path.open("w", encoding="utf-8", newline="") as handle:
        csv.writer(handle).writerows([headings, *rows])


def main():
    # Primero se reproduce el problema del profesor, antes de calcular el avión.
    checked = exercise()
    assert abs(checked["alcance_km"] - EXERCISE_RANGE_KM) < EXERCISE_RANGE_TOL_KM
    assert abs(checked["alcance_alternativo_km"] - EXERCISE_ALT_RANGE_KM) < EXERCISE_RANGE_TOL_KM
    assert abs(checked["incremento_doble_distancia_dB"] - EXERCISE_DOUBLE_DB) < EXERCISE_DOUBLE_TOL_DB
    locations = geometry()
    result = radio_analysis(locations["Lateral central"]["horizontal_m"])
    results = {"ejercicio": checked, "geometria": locations, "radio": result,
               "trafico": traffic(), "hardware": hardware()}
    out = ROOT / "resultados"
    out.mkdir(exist_ok=True)
    profile = results["radio"].pop("perfil_elegido")
    write_rows(out / "perfil_fresnel.csv", ("x_m", "obstaculo_m", "rayo_m", "borde_60_m"), profile)
    write_rows(out / "balance.csv", ("caso", "sentido", "d_m", "Pt_dBm", "PIRE_dBm", "Gr_dBi",
                                      "FSPL_dB", "Pr_dBm", "margen_dB", "SNR_termica_dB"), result["balances"])
    write_rows(out / "fresnel.csv", ("caso", "d_m", "antena_tierra_m", "lomo_m", "holgura_min_m"), result["fresnel"])
    write_rows(out / "orientacion.csv", ("caso", "modulo_reflexion", "angulo_deg", "deficit_dB", "pol_dB",
                                           "reflexion_peor_fase_dB", "margen_subida_dB", "margen_bajada_dB"),
               result["orientacion"])
    (out / "resumen.json").write_text(json.dumps(results, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    for key in ("ejercicio", "geometria", "trafico", "hardware"):
        print(f"{key}: {results[key]}")
    print(f"Resultados escritos en {out.name}/")


if __name__ == "__main__":
    main()
