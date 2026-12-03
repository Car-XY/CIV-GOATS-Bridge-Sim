import numpy as np
np.seterr(divide="ignore")  # FOS is infinite where the moment is zero (at the supports)
from algorithm import (x, L, P, train_loads, envelopes, bridge_parameters, sectional_properties, applied_stress, capacities, factors_of_safety, E_MAT, NU_MAT, failure_envelopes, output_plots)

#################### V1S parameters (replaces Design 0's bridge_parameters) ####################
def bridge_parameters(x):
    #                = xc,   bft, tft,  bfb,tfb,  hw,      tw,   bg,tg,   sw,    a
    param = np.array([[0,    104, 1.27, 64, 1.27, 97.46,   1.27, 8, 1.27, 62.73, 100],
                      [79,   104, 1.27, 64, 1.27, 97.46,   1.27, 8, 1.27, 62.73, 100],
                      [80,   104, 2.54, 64, 1.27, 96.19,   1.27, 8, 1.27, 62.73, 100],
                      [250,  104, 2.54, 64, 1.27, 96.19,   1.27, 8, 1.27, 62.73, 100],
                      [299,  104, 2.54, 64, 1.27, 105.216, 1.27, 8, 1.27, 62.73, 100],
                      [300,  104, 2.54, 64, 1.27, 105.401, 1.27, 8, 1.27, 62.73, 150],
                      [440,  104, 2.54, 64, 1.27, 131.19,  1.27, 8, 1.27, 62.73, 150],
                      [760,  104, 2.54, 64, 1.27, 131.19,  1.27, 8, 1.27, 62.73, 150],
                      [900,  104, 2.54, 64, 1.27, 105.401, 1.27, 8, 1.27, 62.73, 150],
                      [901,  104, 2.54, 64, 1.27, 105.216, 1.27, 8, 1.27, 62.73, 100],
                      [950,  104, 2.54, 64, 1.27, 96.19,   1.27, 8, 1.27, 62.73, 100],
                      [1120, 104, 2.54, 64, 1.27, 96.19,   1.27, 8, 1.27, 62.73, 100],
                      [1121, 104, 1.27, 64, 1.27, 97.46,   1.27, 8, 1.27, 62.73, 100],
                      [1200, 104, 1.27, 64, 1.27, 97.46,   1.27, 8, 1.27, 62.73, 100]])
    return tuple(np.interp(x, param[:, 0], param[:, i]) for i in range(1, 11))

#################### worst train positions (load case 2, both directions) ####################
offsets, loads = train_loads("LC2_base", loco_leading=True)
SFD1, BMD1, SFDi1, BMDi1 = envelopes(x, offsets, loads, L)
offsets, loads = train_loads("LC2_base", loco_leading=False)
SFD2, BMD2, SFDi2, BMDi2 = envelopes(x, offsets, loads, L)
SFD, BMD = np.maximum(SFD1, SFD2), np.maximum(BMD1, BMD2)
SFDi, BMDi = np.vstack([SFDi1, SFDi2]), np.vstack([BMDi1, BMDi2])
P = loads.sum()  # LC2 base train = 452 N
n_lead = len(SFDi1)

lead_V = np.abs(SFDi).max(axis=1).argmax()
i_V = np.abs(SFDi[lead_V]).argmax()
V = abs(SFDi[lead_V][i_V])

lead_M = BMDi.max(axis=1).argmax()
i_M = BMDi[lead_M].argmax()
M = BMDi[lead_M][i_M]

direction = lambda lead: "locomotive leading" if lead < n_lead else "locomotive trailing"
print(f"Vmax = {V:.3f} N (at x = {x[i_V]} mm, front wheel at {lead_V % n_lead} mm, {direction(lead_V)})")
print(f"Mmax = {M:.3f} N*mm (at x = {x[i_M]} mm, front wheel at {lead_M % n_lead} mm, {direction(lead_M)})")
print()

#################### cross-section (V1S changes along x, so this is the one at Mmax) ####################
bft, tft, bfb, tfb, hw, tw, bg, tg, sw, a = (v[i_M] for v in bridge_parameters(x))
ybar, ybot, ytop, I, Qcent, Qglue = sectional_properties(bft, tft, bfb, tfb, hw, tw, bg, tg)
print(f"ybar = {ybar:.3f} mm (from bottom),  ybot = {ybot:.3f} mm,  ytop = {ytop:.3f} mm")
print(f"I = {I:.3f} mm^4,  Qcent = {Qcent:.3f} mm^3,  Qglue = {Qglue:.3f} mm^3")
print()

#################### applied stresses and capacities (every x, then each mode at its worst x) ####################
bft, tft, bfb, tfb, hw, tw, bg, tg, sw, a = bridge_parameters(x)
ybar, ybot, ytop, I, Qcent, Qglue = sectional_properties(bft, tft, bfb, tfb, hw, tw, bg, tg)
S_top, S_bot, T_cent, T_glue, S_web = applied_stress(SFD, BMD, ybot, ytop, I, Qcent, Qglue, tw, bg, tft)
S_tens, S_comp, T_max, T_gmax, S_buck1, S_buck2, S_buck3, T_buck = capacities(bft, tft, tw, hw, sw, a, ytop)
S_tens, S_comp, T_max, T_gmax = (np.full_like(x, v, dtype=float) for v in (S_tens, S_comp, T_max, T_gmax))
K = np.pi ** 2 * E_MAT / (12 * (1 - NU_MAT ** 2))

FOS = factors_of_safety(S_top, S_bot, T_cent, T_glue, S_web, S_tens, S_comp, T_max, T_gmax, S_buck1, S_buck2, S_buck3, T_buck)
w = [np.nanargmin(np.where(np.isfinite(f), f, np.inf)) for f in FOS]  # worst x index of each mode

print(f"1) sigma_bot = {S_bot[w[0]]:.3f} MPa (tension, at x = {x[w[0]]} mm)")
print(f"2) sigma_top = {S_top[w[1]]:.3f} MPa (compression, at x = {x[w[1]]} mm)")
print(f"3) tau_max = {T_cent[w[2]]:.3f} MPa (at x = {x[w[2]]} mm)")
print(f"4) tau_glue = {T_glue[w[3]]:.3f} MPa (at x = {x[w[3]]} mm)")
print(f"   K = {K:.3f} MPa")
print(f"5) sigma_crit = {S_buck1[w[4]]:.3f} MPa (at x = {x[w[4]]} mm)")
print(f"6) sigma_crit = {S_buck2[w[5]]:.3f} MPa (at x = {x[w[5]]} mm)")
print(f"7) sigma_crit = {S_buck3[w[6]]:.3f} MPa (at x = {x[w[6]]} mm)")
print(f"   sigma_web = {S_web[w[6]]:.3f} MPa")
print(f"8) tau_crit = {T_buck[w[7]]:.3f} MPa (at x = {x[w[7]]} mm)")
print()

#################### summary table ####################
# i am 100% aware there is a better way to go about this, don't worry :)
names = ["Tension", "Compression", "Wall shear", "Glue shear", "Flange buckling", "Flange tip buckling", "Web flexural buckling", "Web shear buckling"]
applied = [S_bot, S_top, T_cent, T_glue, S_top, S_top, S_web, T_cent]
crit = [S_tens, S_comp, T_max, T_gmax, S_buck1, S_buck2, S_buck3, T_buck]

table = []
for case in range(8):
    table.append([case + 1, names[case], applied[case][w[case]], crit[case][w[case]], FOS[case][w[case]]])

header = ["Case", "Failure", "Applied (MPa)", "Crit (MPa)", "FOS"]
line = ""
for word in header:
    word = str(word)
    while len(word) < 24:
        word += " "
    line += word
print(line)

for row in table:
    line = ""
    for value in row:
        if type(value) == str or type(value) == int:
            value = str(value)
        else:
            value = f"{value:.3f}"
        while len(value) < 24:
            value += " "
        line += value
    print(line)

worst = table[0]
for row in table:
    if row[4] < worst[4]:
        worst = row

print()
print(f"Minimum FOS = {worst[4]:.3f} ({worst[1].lower()}), so the failure load is {worst[4] * P:.3f} N")

#################### SFE and BME plots ####################
Mf_tens, Mf_comp, Vf_shear, Vf_glue, Mf_buck1, Mf_buck2, Mf_buck3, Vf_buckV = failure_envelopes(S_tens, S_comp, T_max, T_gmax, S_buck1, S_buck2, S_buck3, T_buck, I, ybot, ytop, Qcent, Qglue, tw, bg, tft)

# plot the envelopes (SFE and BME) instead of one diagram per train position:
# every=1 so both envelope rows get drawn, and +/- SFD so the shear envelope shows on both sides
import algorithm
_shear, _moment = algorithm.shear_subplot, algorithm.moment_subplot
algorithm.shear_subplot = lambda *args, **kwargs: _shear(*args, every=1, **kwargs)
algorithm.moment_subplot = lambda *args, **kwargs: _moment(*args, every=1, **kwargs)
output_plots(x, np.vstack([SFD, -SFD]), BMD[np.newaxis, :], Mf_tens, Mf_comp, Vf_shear, Vf_glue, Mf_buck1, Mf_buck2, Mf_buck3, Vf_buckV, filename="v1s_LC2.png")
