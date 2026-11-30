import subprocess

# Define parameters to test
materials = ["Al", "Cu", "W"]
thicknesses = [0.03, 0.10]  # 3% and 10% of a radiation length
pdg_codes = [-11, 11]       # Positrons and electrons

for mat in materials:
    for thick in thicknesses:
        for pdg in pdg_codes:
            charge_name = "pos" if pdg == -11 else "elec"
            out_filename = f"data_{mat}_{int(thick*100)}pct_{charge_name}.npz"
            
            cmd = [
                "python3", "foil_scatter.py",
                mat, str(pdg), "1.0", str(thick),
                "10000", "42", out_filename, "opt4", "0"
            ]
            
            print(f"Running: {mat} | Thickness: {thick*100}% | PDG: {pdg}")
            subprocess.run(cmd)

print("All batch simulations completed successfully!")