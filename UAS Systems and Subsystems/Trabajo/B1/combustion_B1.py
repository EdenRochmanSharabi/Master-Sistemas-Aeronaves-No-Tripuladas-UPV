"""Gasoline piston alternative of the B1 sizing, with one engine or two."""
import sys
import time

J_PER_KWH = 3.6e6
W_PER_KW = 1000.0


class PistonPlant:
    """Piston engines replace the electric motors and inverters; each engine can climb alone."""

    def __init__(self, p, electric_fixed_mass, engines=1):
        self.name = f"piston_x{engines}"
        self.engines = engines
        self.bsfc = p["piston_bsfc"]
        self.specific_power = p["piston_specific_power"]
        self.fuel_system = p["fuel_system_mass"]
        self.installation = p["twin_installation_mass"]
        self.added_mass = engines * p["variable_pitch_hub_mass"]
        self.electric_fixed_mass = electric_fixed_mass
        self.fuel_mass = 0.0
        self.engine_mass = 0.0

    def variable_mass(self, shaft_energy, avionics_energy, climb_power):
        self.fuel_mass = self.bsfc * (shaft_energy + avionics_energy) / J_PER_KWH
        self.engine_mass = climb_power / W_PER_KW / self.specific_power
        extra = (self.engines - 1) * (self.engine_mass + self.installation)
        print(f"{time.strftime('%H:%M:%S')} [devlog] combustion_B1.PistonPlant.variable_mass "
              f"engines={self.engines} extra_kg={extra:.1f}", file=sys.stderr)
        return (self.fuel_mass + self.engine_mass + extra + self.fuel_system
                - self.electric_fixed_mass)
