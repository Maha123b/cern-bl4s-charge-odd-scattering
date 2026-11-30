import numpy as np
import matplotlib.pyplot as plt

# Load both simulation outputs
pos_data = np.load("test_output.npz")
elec_data = np.load("test_output_electron.npz")

# Extract scattering angles (in radians) for particles that exited
theta_pos = pos_data["theta"][pos_data["exited"] == 1] * 1000  # in mrad
theta_elec = elec_data["theta"][elec_data["exited"] == 1] * 1000  # in mrad

# Create histograms for both
bins = np.linspace(0, 50, 50)
counts_elec, _ = np.histogram(theta_elec, bins=bins)
counts_pos, _ = np.histogram(theta_pos, bins=bins)

# Calculate bin centers
bin_centers = (bins[:-1] + bins[1:]) / 2

# Calculate asymmetry A = (N_elec - N_pos) / (N_elec + N_pos)
# (Note: Standard Geant4 EM physics might show near-zero asymmetry here, which matches your teammate's report!)
denominator = counts_elec + counts_pos
asymmetry = np.divide(counts_elec - counts_pos, denominator, out=np.zeros_like(denominator, dtype=float), where=denominator!=0)

# Plotting the results
plt.figure(figsize=(8, 5))
plt.plot(bin_centers, asymmetry * 100, marker='o', color='b', linestyle='-')
plt.title("Geant4 Simulated Asymmetry ($e^{-}$ vs $e^{+}$) at 1 GeV (W foil)")
plt.xlabel("Scattering Angle $\theta$ (mrad)")
plt.ylabel("Asymmetry A (%)")
plt.grid(True, linestyle="--", alpha=0.6)
plt.axhline(0, color='red', linestyle='--', alpha=0.5)
plt.savefig("simulation_asymmetry.png", dpi=300)
plt.show()