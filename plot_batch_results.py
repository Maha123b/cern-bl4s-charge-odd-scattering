import numpy as np
import matplotlib.pyplot as plt

materials = ["Al", "Cu", "W"]
plt.figure(figsize=(9, 6))

for mat in materials:
    # Load electron and positron batch outputs for 3% thickness
    try:
        elec_data = np.load(f"data_{mat}_3pct_elec.npz")
        pos_data = np.load(f"data_{mat}_3pct_pos.npz")
        
        theta_elec = elec_data["theta"][elec_data["exited"] == 1] * 1000
        theta_pos = pos_data["theta"][pos_data["exited"] == 1] * 1000
        
        bins = np.linspace(0, 50, 40)
        c_elec, _ = np.histogram(theta_elec, bins=bins)
        c_pos, _ = np.histogram(theta_pos, bins=bins)
        bin_centers = (bins[:-1] + bins[1:]) / 2
        
        # Calculate asymmetry percentage
        denom = c_elec + c_pos
        asymmetry = np.divide(c_elec - c_pos, denom, out=np.zeros_like(denom, dtype=float), where=denom!=0)
        
        plt.plot(bin_centers, asymmetry * 100, marker='o', label=f"Material: {mat}")
    except FileNotFoundError:
        print(f"Files for {mat} not found yet. Skipping.")

plt.title("Simulated Asymmetry Comparison Across Target Materials (1 GeV)")
plt.xlabel("Scattering Angle $\theta$ (mrad)")
plt.ylabel("Asymmetry ($e^-$ vs $e^+$) %")
plt.axhline(0, color='gray', linestyle='--')
plt.legend()
plt.grid(True, linestyle="--", alpha=0.6)
plt.savefig("material_comparison_asymmetry.png", dpi=300)
plt.show()