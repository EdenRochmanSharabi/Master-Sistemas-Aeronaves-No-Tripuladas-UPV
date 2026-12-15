"""LaTeX macros of block B3 from B3/resultados/resumen.json, plus the avionics power check.

Run after B3/calcular_b3.py: .venv/bin/python B3/macros_B3.py
Writes latex/generado/valores_B3.tex.
"""
import json
import math
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "B1"))
sys.path.insert(0, str(ROOT / "B2"))
from calculos_B1 import Params, fmt  # noqa: E402
from calculos_B2 import load_json, sensor_totals  # noqa: E402
from calcular_b3 import BIT_PER_KBIT, BITS_PER_BYTE, loss_free_space  # noqa: E402

W_PER_KW = 1000.0
HZ_PER_MHZ = 1e6
PLOT_ENVELOPE = 0
M_PER_KM = 1000.0
PERCENT = 100.0
CENTRAL, ENVELOPE, UPLINK = "Lateral central", "Envolvente", "Subida"
SELECTED_MAST_M, SELECTED_MOUND_M, NO_MOUND_M = 15, 1, 0
SELECTED_REFLECTION, SELECTED_ROLL_DEG = 0.5, 45
NO_DEFICIT_DB, TEST_DEFICIT_DB = 0, 3
# Column order of the row lists written by calcular_b3.py (its CSV headings)
BALANCE = {"case": 0, "direction": 1, "d_m": 2, "pire": 4, "fspl": 6, "pr": 7, "margin": 8, "snr": 9}
FRESNEL = {"case": 0, "mast": 2, "mound": 3, "clearance": 4}
REFLECTION = {"case": 0, "beta": 2, "lower": 4}
ORIENTATION = {"case": 0, "beta": 1, "roll": 2, "deficit": 3, "pol": 4, "uplink": 6}


def row(rows, layout, **keys):
    """The single row whose named columns equal the given values."""
    found = [r for r in rows if all(r[layout[k]] == v for k, v in keys.items())]
    print(f"{time.strftime('%H:%M:%S')} [devlog] macros_B3.row keys={sorted(keys)} matches={len(found)}",
          file=sys.stderr)
    assert len(found) == 1, f"expected one row for {keys}, got {len(found)}"
    return found[0]


def radio_macros(radio, geometry):
    env = row(radio["balances"], BALANCE, case=ENVELOPE, direction=UPLINK)
    cen = row(radio["balances"], BALANCE, case=CENTRAL, direction=UPLINK)
    fres = radio["fresnel"]

    def clearance(case, mound):
        return row(fres, FRESNEL, case=case, mast=SELECTED_MAST_M, mound=mound)[FRESNEL["clearance"]]

    def margin(case, deficit):
        return row(radio["orientacion"], ORIENTATION, case=case, beta=SELECTED_REFLECTION,
                   roll=SELECTED_ROLL_DEG, deficit=deficit)

    adverse = margin(ENVELOPE, NO_DEFICIT_DB)
    return {
        "EnvKm": (env[BALANCE["d_m"]] / M_PER_KM, 2), "CentralKm": (cen[BALANCE["d_m"]] / M_PER_KM, 2),
        "CentralSlantKm": (geometry[CENTRAL]["oblicua_cota_m"] / M_PER_KM, 3),
        "Pire": (env[BALANCE["pire"]], 0),
        "EnvFspl": (env[BALANCE["fspl"]], 2), "EnvPr": (env[BALANCE["pr"]], 2),
        "EnvMargin": (env[BALANCE["margin"]], 2), "EnvSnr": (env[BALANCE["snr"]], 2),
        "CenFspl": (cen[BALANCE["fspl"]], 2), "CenPr": (cen[BALANCE["pr"]], 2),
        "CenMargin": (cen[BALANCE["margin"]], 2),
        "Lambda": (radio["lambda_m"], 3), "Noise": (radio["ruido_termico_dBm"], 2),
        "ClearFlat": (clearance(ENVELOPE, NO_MOUND_M), 2), "ClearMound": (clearance(ENVELOPE, SELECTED_MOUND_M), 2),
        "ClearCentral": (clearance(CENTRAL, SELECTED_MOUND_M), 2),
        "ReflLoss": (-row(radio["reflexion"], REFLECTION, case=ENVELOPE, beta=SELECTED_REFLECTION)[REFLECTION["lower"]], 2),
        "PolLoss": (-adverse[ORIENTATION["pol"]], 2), "AdverseMargin": (adverse[ORIENTATION["uplink"]], 2),
        "TestMargin": (margin(ENVELOPE, TEST_DEFICIT_DB)[ORIENTATION["uplink"]], 2),
        "TestMarginCentral": (margin(CENTRAL, TEST_DEFICIT_DB)[ORIENTATION["uplink"]], 2),
    }


def summary_macros(res):
    ex, traffic, hw = res["ejercicio"], res["trafico"], res["hardware"]
    nom, stress = traffic["nominal"], traffic["estres"]
    return {
        "ExRange": (ex["alcance_km"], 2), "ExRangeAlt": (ex["alcance_alternativo_km"], 2),
        "ExDouble": (ex["incremento_doble_distancia_dB"], 2),
        "UpNom": (nom["subida"]["util_kbit_s"], 2), "DownNom": (nom["bajada"]["util_kbit_s"], 2),
        "UpStress": (stress["subida"]["util_kbit_s"], 2), "DownStress": (stress["bajada"]["util_kbit_s"], 2),
        "OccNom": (nom["ocupacion_conjunta_pct"], 2), "OccStress": (stress["ocupacion_conjunta_pct"], 2),
        "OccRepeat": (stress["ocupacion_una_repeticion_pct"], 2),
        "AirMass": (hw["masa_aerea_parcial_g"], 0), "AirMassBudget": (hw["masa_aerea_presupuestada_g"], 0),
        "GroundMass": (hw["masa_tierra_parcial_g"], 0),
        "BusW": (hw["bus_avion_W_estimado"], 2), "BusWLow": (hw["bus_avion_W_eta_80"], 2),
        "BusWh": (hw["bus_avion_energia_Wh"], 2), "ReserveWh": (hw["bus_avion_reserva_Wh"], 2),
        "GroundW": (hw["tierra_W_parcial"], 2),
        "UsdAir": (hw["USD_avion_parcial"], 0), "UsdGround": (hw["USD_tierra_parcial"], 0),
    }


def avionics_macros(bus_w, p, sensors):
    budget_w = p["avionics_power"] * W_PER_KW
    known = sensor_totals(sensors)["power_w"] + bus_w
    print(f"{time.strftime('%H:%M:%S')} [devlog] macros_B3.avionics budget_w={budget_w:.0f} "
          f"known_w={known:.2f}", file=sys.stderr)
    return {"CommsSensorsW": (known, 1), "CommsSensorsShare": (PERCENT * known / budget_w, 0)}


def backup_macros(data, hw, envelope_m):
    """868 MHz backup link: budget at the envelope range, duty cycle and the on-board totals."""
    b, req, fx, inputs = data["respaldo_868"], data["requisitos"], data["cambio_moneda"], data["hardware"]
    eirp = b["potencia_conducida_dBm"] + b["ganancia_dipolo_dBi"]
    received = eirp + b["ganancia_dipolo_dBi"] - loss_free_space(envelope_m, b["f_Hz"])
    frame = b["mavlink_cabecera_B"] + b["mavlink_firma_B"]

    def duty(messages):
        return sum((m["carga_B"] + frame) * m["por_s"] for m in messages) * BITS_PER_BYTE / b["tasa_aire_bit_s"]

    mass = hw["masa_aerea_presupuestada_g"] + b["masa_radio_g"] + b["antena_cables_g_provision"]
    backup_w = b["alimentacion_V"] * b["corriente_pico_A"] / inputs["convertidor_eta_tipica_ensayo"]
    power = hw["bus_avion_W_estimado"] + backup_w
    usd_backup = b["precio_GBP_sin_IVA"] / fx["GBP_por_EUR"] * fx["USD_por_EUR"]
    usd_air = hw["USD_avion_parcial"] + inputs["convertidor_EUR_con_IVA"] * fx["USD_por_EUR"] + usd_backup
    print(f"{time.strftime('%H:%M:%S')} [devlog] macros_B3.backup_macros pr={received:.1f} "
          f"mass={mass:.1f} power={power:.2f} usd_air={usd_air:.0f}", file=sys.stderr)
    assert mass <= req["masa_a_bordo_max_g"] and power <= req["consumo_a_bordo_max_W"]
    assert usd_air <= req["coste_a_bordo_max_USD"] and duty(b["mensajes_bajada"]) <= b["ciclo_trabajo_max"]
    return {
        "BkFreq": (b["f_Hz"] / HZ_PER_MHZ, 3), "BkPra": (b["potencia_conducida_dBm"], 0),
        "BkPraLimit": (b["pra_limite_dBm"], 0), "BkDutyMax": (PERCENT * b["ciclo_trabajo_max"], 0),
        "BkFspl": (loss_free_space(envelope_m, b["f_Hz"]), 1), "BkPr": (received, 1),
        "BkMargin": (received - b["sensibilidad_dBm"], 1), "BkSens": (b["sensibilidad_dBm"], 0),
        "BkRate": (b["tasa_aire_bit_s"] / BIT_PER_KBIT, 0),
        "BkDutyDown": (PERCENT * duty(b["mensajes_bajada"]), 1),
        "BkDutyUp": (PERCENT * duty(b["mensajes_subida"]), 1),
        "BkMass": (b["masa_radio_g"], 1), "BkW": (backup_w, 2), "BkGbp": (b["precio_GBP_sin_IVA"], 2),
        "BkUsd": (usd_backup, 0), "AirMassTotal": (mass, 0), "AirPowerTotal": (power, 2),
        "UsdAirTotal": (usd_air, 0), "UsdPerEur": (fx["USD_por_EUR"], 4), "GbpPerEur": (fx["GBP_por_EUR"], 5),
        "ReqLatencyMs": (req["latencia_mando_manual_max_ms"], 0), "ReqAckS": (req["confirmacion_orden_max_s"], 0),
        "ReqRtkS": (req["edad_rtk_max_s"], 0), "ReqHoldS": (req["perdida_enlace_espera_s"], 0),
        "ReqReturnS": (req["perdida_enlace_retorno_s"], 0), "ReqDelivery": (req["entregas_en_plazo_min_pct"], 1),
        "ReqMassG": (req["masa_a_bordo_max_g"], 0), "ReqPowerW": (req["consumo_a_bordo_max_W"], 0),
        "ReqUsd": (req["coste_a_bordo_max_USD"], 0),
    }


def plot_distance_macros(mission):
    """Farthest corner of the plot itself from the lateral central station."""
    sx, sy = mission["estaciones_xy_m"][CENTRAL]
    west, east, south, north = mission["envolventes_m"][PLOT_ENVELOPE]
    far = max(math.hypot(x - sx, y - sy) for x in (west, east) for y in (south, north))
    return {"PlotFarKm": (far / M_PER_KM, 2)}


def main():
    res = load_json(ROOT / "B3" / "resultados" / "resumen.json")
    data = load_json(ROOT / "B3" / "datos.json")
    p = Params(ROOT / "B1" / "datos_B1.json")
    sensors = load_json(ROOT / "B2" / "datos_B2.json")["sensors"]
    macros = {**radio_macros(res["radio"], res["geometria"]), **summary_macros(res),
              **avionics_macros(res["hardware"]["bus_avion_W_estimado"], p, sensors),
              **backup_macros(data, res["hardware"], data["mision"]["alcance_m"]),
              **plot_distance_macros(data["mision"])}
    lines = [f"\\newcommand{{\\vBtres{k}}}{{{fmt(v, d)}}}" for k, (v, d) in macros.items()]
    out = ROOT / "latex" / "generado" / "valores_B3.tex"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"{time.strftime('%H:%M:%S')} [devlog] macros_B3.main file={out.name} n={len(lines)}", file=sys.stderr)
    for k, (v, d) in macros.items():
        print(f"Btres{k:20s} {fmt(v, d)}")


if __name__ == "__main__":
    main()
