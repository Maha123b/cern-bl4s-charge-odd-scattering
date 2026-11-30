import numpy as np

# Load simulation data (e.g., positron run)
data = np.load("test_output.npz")
theta = data["theta"] * 1000  # convert to mrad
ekin = data["ekin"]            # Kinetic energy in MeV
E_beam = data["E"] * 1000      # Beam energy in MeV (1 GeV = 1000 MeV)
exited = data["exited"]

# Filter for particles that exited
valid = (exited == 1)

# Apply energy cut: E_out > 0.95 * E_beam
energy_cut = ekin > (0.95 * E_beam)

# Combine filters
clean_particles = valid & energy_cut

print(f"Total simulated: {len(theta)}")
print(f"Exited successfully: {np.sum(valid)}")
print(f"Passed energy cut (>95% initial energy): {np.sum(clean_particles)}")