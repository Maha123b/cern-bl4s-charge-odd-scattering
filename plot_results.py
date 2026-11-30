import numpy as np
import matplotlib.pyplot as plt

# Load the output file you just generated
data = np.npz = np.load("test_output.npz")

theta = data["theta"]  # Scattering angles in radians
exited = data["exited"]  # Flag for whether particles made it through
E = data["E"]  # Beam energy in GeV
mat = data["pdg"]  # Particle type

# Convert angles from radians to milliradians (mrad) for easier reading
theta_mrad = theta * 1000

# Filter for particles that successfully exited the foil
exited_theta = theta_mrad[exited == 1]

print(f"Total particles simulated: {len(theta)}")
print(f"Particles reaching the detector: {len(exited_theta)}")

# Plotting the scattering angle distribution
plt.figure(figsize=(8, 5))
plt.hist(exited_theta, bins=100, range=(0, 50), color="purple", alpha=0.7, edgecolor="black")
plt.title(f"Particle Scattering Angles (E = {E} GeV)")
plt.xlabel("Scattering Angle $\theta$ (mrad)")
plt.ylabel("Counts")
plt.grid(True, linestyle="--", alpha=0.6)
plt.savefig("scattering_plot.png", dpi=300)
plt.show()