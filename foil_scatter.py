# Proposal 1 GEANT4
# author: dsdudhia
# command: python3 foil_scatter.py MATERIAL PDG ENERGY_GEV THICK_X0 NEVENTS SEED OUT.npz [PHYSLIST] [MOTT 0/1]

import sys, time
import numpy as np
from geant4_pybind import *

mat_name, pdg, E_gev, thick_x0, nev, seed, out = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6]), sys.argv[7]
physlist = sys.argv[8] if len(sys.argv) > 8 else "opt4"
mott = int(sys.argv[9]) if len(sys.argv) > 9 else -1

NIST = {"Al": "G4_Al", "Cu": "G4_Cu", "W": "G4_W", "Pb": "G4_Pb", "C": "G4_C"}

results = []  # (theta_rad, ekin_MeV, exited_flag)


class Detector(G4VUserDetectorConstruction):
    def Construct(self):
        nist = G4NistManager.Instance()
        vac = nist.FindOrBuildMaterial("G4_Galactic")
        m = nist.FindOrBuildMaterial(NIST[mat_name])
        self.X0 = m.GetRadlen()
        self.thick = thick_x0 * self.X0
        world_s = G4Box("W", 5 * cm, 5 * cm, 50 * cm)
        self.wlv = G4LogicalVolume(world_s, vac, "W")
        wpv = G4PVPlacement(None, G4ThreeVector(), self.wlv, "W", None, False, 0)
        foil_s = G4Box("F", 4 * cm, 4 * cm, self.thick / 2)
        self.flv = G4LogicalVolume(foil_s, m, "F")
        G4PVPlacement(None, G4ThreeVector(), self.flv, "F", self.wlv, False, 0)
        return wpv


class Gun(G4VUserPrimaryGeneratorAction):
    def __init__(self, thick):
        super().__init__()
        self.g = G4ParticleGun(1)
        self.thick = thick

    def GeneratePrimaries(self, ev):
        if not hasattr(self, "init"):
            pd = G4ParticleTable.GetParticleTable().FindParticle(pdg)
            self.g.SetParticleDefinition(pd)
            self.g.SetParticleEnergy(E_gev * GeV)
            self.g.SetParticleMomentumDirection(G4ThreeVector(0, 0, 1))
            self.init = True
        self.g.SetParticlePosition(G4ThreeVector(0, 0, -self.thick / 2 - 0.1 * mm))
        self.g.GeneratePrimaryVertex(ev)


class Tracking(G4UserTrackingAction):
    def PostUserTrackingAction(self, track):
        if track.GetTrackID() != 1:
            return
        p = track.GetMomentumDirection()
        pos = track.GetPosition()
        exited = pos.z > 49 * cm
        results.append((np.arccos(min(1.0, max(-1.0, p.z))), track.GetKineticEnergy(), exited))


class Actions(G4VUserActionInitialization):
    def __init__(self, thick):
        super().__init__()
        self.thick = thick

    def Build(self):
        self.SetUserAction(Gun(self.thick))
        self.SetUserAction(Tracking())

    def BuildForMaster(self):
        pass


_m = G4NistManager.Instance().FindOrBuildMaterial(NIST[mat_name])
X0_PRE = _m.GetRadlen()
THICK_PRE = thick_x0 * X0_PRE
rm = G4RunManagerFactory.CreateRunManager(G4RunManagerType.SerialOnly)
rm.SetVerboseLevel(0)
det = Detector()
rm.SetUserInitialization(det)
pl = G4VModularPhysicsList()
em = {"opt4": G4EmStandardPhysics_option4, "opt3": G4EmStandardPhysics_option3, "opt0": G4EmStandardPhysics}[physlist]
pl.RegisterPhysics(em())
pl.RegisterPhysics(G4DecayPhysics())
pl.SetVerboseLevel(0)
rm.SetUserInitialization(pl)
rm.SetUserInitialization(Actions(THICK_PRE))
if mott >= 0:
    G4EmParameters.Instance().SetUseMottCorrection(bool(mott))
G4Random.setTheSeed(seed)
rm.Initialize()
G4UImanager.GetUIpointer().ApplyCommand("/run/printProgress 0")
t0 = time.time()
rm.BeamOn(nev)
dt = time.time() - t0
arr = np.array(results, dtype=float)
np.savez(out, theta=arr[:, 0], ekin=arr[:, 1], exited=arr[:, 2], thick_cm=det.thick / cm, x0_cm=det.X0 / cm, E=E_gev, pdg=pdg, nev=nev)
print(f"{mat_name} pdg={pdg} E={E_gev} GeV thick={det.thick/um:.0f} um nev={nev} time={dt:.1f}s ({1e3*dt/nev:.3f} ms/ev) MottCorr={G4EmParameters.Instance().UseMottCorrection()}")
