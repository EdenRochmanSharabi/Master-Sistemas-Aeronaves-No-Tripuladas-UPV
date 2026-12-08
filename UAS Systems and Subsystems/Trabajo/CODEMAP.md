# CODEMAP

## B1/
- `datos_B1.json`: every input of the B1 sizing (value, unit, source). Read by `calculos_B1.py`.
- `calculos_B1.py`: sizing script. Writes `latex/generado/valores_B1.tex` (LaTeX macros `\vName`) and `latex/generado/curva_potencia.csv`.
  - `Params`: named access to the JSON values.
  - `Atmosphere`: hot-day density and sound speed, EAS to TAS.
  - `Aerodynamics`: wing loading from stall, parabolic polar (Raymer CD0, Oswald), ground effect.
  - `Propellers`: actuator-disk efficiency and thrust, tip-Mach rpm limit.
  - `Mission`: phase powers and mission shaft energy (sizing and nominal).
  - `ElectricPlant`, `PistonPlant`: variable mass of each energy source.
  - `Sizer`: MTOW mass closure with the Pelican 2 empty fraction.
  - `BatteryDesign`: series/parallel, packs, modules, currents.
  - `Performance`: take-off roll, climb rates, motor torques.
  - `size_aircraft()`: builds all macros; `write_outputs()` writes the files.
- `test_calculos_B1.py`: checks mass closure, battery energy, Pelican 2 energy match, current/torque/tip limits.

## latex/
- `memoria.tex` (preamble, title), `B1.tex` (block B1), `referencias.tex`, `generado/` (script output, do not edit).
