// GDRA Rinchnach - Parametric 3D Skid CAD Model (SolidCraft TypeScript)
// Coordinate System (mm):
//   +X = Gas flow West -> East
//   +Y = South -> North (Train A = -1250, Train B = +1250)
//   +Z = Elevation above Top of Concrete Foundation (OKF = 0, Gas Centerline = +800)

for (const [name, expr] of [
  ["CL_Z", "800 mm"],
  ["SKID_L", "10000 mm"],
  ["SKID_W", "2400 mm"],
  ["SKID_H", "200 mm"],
  ["TRAIN_Y", "1250 mm"],
] as const) {
  parameters.add({ name, expression: expr });
}

const CL_Z = 800;
const SKID_H = 200;
const SKID_X0 = 800;
const TRAIN_Y = 1250;
const WW_VL_Y = 2120;
const WW_RL_Y = 1840;
const WW_VL_Z = 520;
const WW_RL_Z = 380;

const createdBodies = new Set<string>();
function addBox(body: string, corner: [number, number, number], size: [number, number, number], feat: string) {
  if (!createdBodies.has(body)) {
    solid.box({ corner, length: size[0], width: size[1], height: size[2], body_name: body, name: feat });
    createdBodies.add(body);
  } else {
    solid.box({ corner, length: size[0], width: size[1], height: size[2], operation: "join", targets: [body], touching: "one_body", name: feat });
  }
}

function addCyl(body: string, base: [number, number, number], axis: "X" | "Y" | "Z", d: number, h: number, feat: string) {
  if (Math.abs(h) < 0.1) return;
  let b: [number, number, number] = [base[0], base[1], base[2]];
  let hh = h;
  if (hh < 0) {
    if (axis === "X") b[0] += hh;
    if (axis === "Y") b[1] += hh;
    if (axis === "Z") b[2] += hh;
    hh = -hh;
  }
  if (!createdBodies.has(body)) {
    solid.cylinder({ base: b, axis, diameter: d, height: hh, body_name: body, name: feat });
    createdBodies.add(body);
  } else {
    solid.cylinder({ base: b, axis, diameter: d, height: hh, operation: "join", targets: [body], name: feat });
  }
}

function addCone(body: string, base: [number, number, number], axis: "X" | "Y" | "Z", d1: number, d2: number, h: number, feat: string) {
  if (!createdBodies.has(body)) {
    solid.cone({ base, axis, diameter: d1, top_diameter: d2, height: h, body_name: body, name: feat });
    createdBodies.add(body);
  } else {
    solid.cone({ base, axis, diameter: d1, top_diameter: d2, height: h, operation: "join", targets: [body], name: feat });
  }
}

function addSphere(body: string, center: [number, number, number], d: number, feat: string) {
  if (!createdBodies.has(body)) {
    solid.sphere({ center, diameter: d, body_name: body, name: feat });
    createdBodies.add(body);
  } else {
    solid.sphere({ center, diameter: d, operation: "join", targets: [body], name: feat });
  }
}

function addElbow(body: string, center: [number, number, number], d: number, feat: string) {
  // 1.06x diameter fitting sphere prevents B-rep tangent degeneracy at orthogonal pipe bends
  addSphere(body, center, d * 1.06, feat);
}

// 1. CONCRETE FOUNDATION (OKF = Z = 0, slab -400..0 + frost skirt -1200..-400)
addBox("Concrete_Foundation", [-1400, -2950, -400], [14400, 5900, 400], "Found_Slab");
addBox("Concrete_Foundation", [-1400, -2950, -1200], [14400, 300, 800], "Found_Skirt_S");
addBox("Concrete_Foundation", [-1400, 2650, -1200], [14400, 300, 800], "Found_Skirt_N");
addBox("Concrete_Foundation", [-1400, -2650, -1200], [300, 5300, 800], "Found_Skirt_W");
addBox("Concrete_Foundation", [12700, -2650, -1200], [300, 5300, 800], "Found_Skirt_E");
solid.cylinder({ base: [-1000, 0, -1400], axis: "Z", diameter: 340, height: 1450, operation: "cut", targets: ["Concrete_Foundation"], name: "Sleeve_TI01_V" });
solid.cylinder({ base: [-1450, 0, -1200], axis: "X", diameter: 340, height: 480, operation: "cut", targets: ["Concrete_Foundation"], name: "Sleeve_TI01_H" });
solid.cylinder({ base: [12600, 0, -1400], axis: "Z", diameter: 400, height: 1450, operation: "cut", targets: ["Concrete_Foundation"], name: "Sleeve_TI02_V" });
solid.cylinder({ base: [12570, 0, -1200], axis: "X", diameter: 400, height: 480, operation: "cut", targets: ["Concrete_Foundation"], name: "Sleeve_TI02_H" });

// 2. MODULAR SKID FRAMES A & B (HEB 200, each 10.0 x 2.4 m <= 2.55 m StVZO)
function buildSkidFrame(name: string, yMin: number, yMax: number, sideSign: number) {
  const w = yMax - yMin;
  const flgT = 15;
  const webT = 10;
  for (const [tag, y0] of [["Outer", yMin], ["Inner", yMax - 200]] as const) {
    addBox(name, [SKID_X0, y0, 0], [10000, 200, flgT], `${name}_${tag}_BotFlg`);
    addBox(name, [SKID_X0, y0, SKID_H - flgT], [10000, 200, flgT], `${name}_${tag}_TopFlg`);
    addBox(name, [SKID_X0, y0 + 95, flgT], [10000, webT, SKID_H - 2 * flgT], `${name}_${tag}_Web`);
  }
  const yc = sideSign * TRAIN_Y - 100;
  addBox(name, [SKID_X0 + 200, yc, 0], [9600, 200, flgT], `${name}_Mid_BotFlg`);
  addBox(name, [SKID_X0 + 200, yc, SKID_H - flgT], [9600, 200, flgT], `${name}_Mid_TopFlg`);
  addBox(name, [SKID_X0 + 200, yc + 95, flgT], [9600, webT, SKID_H - 2 * flgT], `${name}_Mid_Web`);

  const xBeams = [800, 1750, 2750, 4150, 5100, 6050, 7450, 8950, 10600];
  for (let i = 0; i < xBeams.length; i++) {
    const xb = xBeams[i];
    addBox(name, [xb, yMin + 200, 0], [200, w - 400, flgT], `${name}_X${i}_B`);
    addBox(name, [xb, yMin + 200, SKID_H - flgT], [200, w - 400, flgT], `${name}_X${i}_T`);
    addBox(name, [xb + 95, yMin + 200, flgT], [webT, w - 400, SKID_H - 2 * flgT], `${name}_X${i}_W`);
  }
  const yWalk0 = sideSign < 0 ? yMax - 750 : yMin + 200;
  addBox(name, [1500, yWalk0, 165], [8800, 550, 35], `${name}_WalkGrating`);

  const lugXs = [1500, 9900];
  const lugYs = [yMin + 90, yMax - 110];
  let idx = 0;
  for (const lx of lugXs) {
    for (const ly of lugYs) {
      idx++;
      addBox(name, [lx, ly, SKID_H], [180, 20, 150], `${name}_Lug${idx}`);
      solid.cylinder({ base: [lx + 90, ly - 5, SKID_H + 95], axis: "Y", diameter: 55, height: 30, operation: "cut", targets: [name], name: `${name}_LugHole${idx}` });
    }
  }
}

buildSkidFrame("Skid_Frame_A", -2450, -50, -1);
buildSkidFrame("Skid_Frame_B", 50, 2450, 1);

// 3. GAS INLET UNDERGROUND RISER, KKS IS-001, HV-001 & INLET HEADER
const OD200 = 219.1;
const FLG200_100 = 430;
const FLG200_40 = 375;
const OD250 = 273.0;
const FLG250_40 = 450;
const OD100 = 114.3;
const FLG100_100 = 265;

addCyl("Gas_Inlet_Riser_TI01", [-1500, 0, -1200], "X", OD200, 500, "TI01_Horiz");
addElbow("Gas_Inlet_Riser_TI01", [-1000, 0, -1200], OD200, "TI01_ElbowBot");
addCyl("Gas_Inlet_Riser_TI01", [-1000, 0, -1200], "Z", OD200, 2000, "TI01_Riser");
addElbow("Gas_Inlet_Riser_TI01", [-1000, 0, CL_Z], OD200, "TI01_ElbowTop");
addCyl("Gas_Inlet_Riser_TI01", [-1000, 0, CL_Z], "X", OD200, 450, "TI01_To_IS001");
addBox("Gas_Inlet_Riser_TI01", [-730, -90, 0], [160, 180, CL_Z - OD200 / 2 + 10], "Inlet_Ext_Supp");

addCyl("IS_001_KKS_Inlet", [-550, 0, CL_Z], "X", OD200, 600, "IS001_Body");
addCyl("IS_001_KKS_Inlet", [-360, 0, CL_Z], "X", OD200 + 95, 220, "IS001_DielectricHub");

addCyl("Gas_Inlet_Spool_KKS_HV", [50, 0, CL_Z], "X", OD200, 120.5, "IS001_To_HV001");

function buildBallValve(name: string, cx: number, cy: number, f2f: number, pipeOD: number, flgOD: number, wheelDirY: number) {
  const x0 = cx - f2f / 2;
  const x1 = cx + f2f / 2;
  const flgT = 42;
  addCyl(name, [x0, cy, CL_Z], "X", flgOD, flgT, `${name}_Flg1`);
  addCyl(name, [x1 - flgT, cy, CL_Z], "X", flgOD, flgT, `${name}_Flg2`);
  addCyl(name, [x0 + flgT, cy, CL_Z], "X", pipeOD, f2f - 2 * flgT, `${name}_Neck`);
  addSphere(name, [cx, cy, CL_Z], pipeOD * 1.48, `${name}_BallBody`);
  const stemTop = CL_Z + pipeOD * 0.74 + 130;
  addCyl(name, [cx, cy, CL_Z + pipeOD * 0.55], "Z", 75, 190, `${name}_Stem`);
  addBox(name, [cx - 85, cy - 85, stemTop - 55], [170, 170, 110], `${name}_Gearbox`);
  addCyl(name, [cx, cy + wheelDirY * 85, stemTop], "Y", 36, wheelDirY * 140, `${name}_WheelShaft`);
  addCyl(name, [cx, cy + wheelDirY * 225, stemTop], "Y", 340, wheelDirY * 28, `${name}_Handwheel`);
}

buildBallValve("HV_001_Main_Inlet", 450, 0, 559, OD200, FLG200_100, -1);

const B_IN = "Gas_Inlet_Header";
addCyl(B_IN, [729.5, 0, CL_Z], "X", OD200, 470.5, "HV001_To_Manifold");
addCyl(B_IN, [1200, -TRAIN_Y, CL_Z], "Y", OD200, 2 * TRAIN_Y, "Inlet_Manifold_Y");
addElbow(B_IN, [1200, 0, CL_Z], OD200, "Inlet_Tee_Center");
for (const [tag, sy] of [["A", -1], ["B", 1]] as const) {
  const y = sy * TRAIN_Y;
  addElbow(B_IN, [1200, y, CL_Z], OD200, `Inlet_Elbow_${tag}`);
  addCyl(B_IN, [1200, y, CL_Z], "X", OD200, 320.5, `Inlet_Stub_${tag}`);
  addBox(B_IN, [1145, y - 65, SKID_H], [110, 130, CL_Z - OD200 / 2 - SKID_H + 10], `Inlet_Supp_${tag}`);
}
addCyl(B_IN, [1200, -170, CL_Z], "Y", FLG200_100, 40, "Inlet_SplitFlg_A");
addCyl(B_IN, [1200, 130, CL_Z], "Y", FLG200_100, 40, "Inlet_SplitFlg_B");

// 4. REDUNDANT GAS TRAINS A & B
const gasYellowPipes: string[] = ["Gas_Inlet_Riser_TI01", "Gas_Inlet_Spool_KKS_HV", "Gas_Inlet_Header"];
const gasInsulPipes: string[] = [];

function buildGasTrain(t: "A" | "B", sy: number) {
  const y = sy * TRAIN_Y;
  const idx = t === "A" ? "1" : "2";
  const wheelDir = -sy;

  buildBallValve(`HV_${idx}01_Train_Inlet`, 1800, y, 559, OD200, FLG200_100, wheelDir);

  // Separate connected HP spools (no disjoint joins!)
  const sp1 = `Gas_HP_${t}_S1`;
  addCyl(sp1, [2079.5, y, CL_Z], "X", OD200, 220.5, `${sp1}_Pipe`);
  const sp2 = `Gas_HP_${t}_S2`;
  addCyl(sp2, [3200, y, CL_Z], "X", OD200, 300, `${sp2}_Pipe`);
  const sp3 = `Gas_HP_${t}_S3_Red`;
  addCyl(sp3, [6700, y, CL_Z], "X", OD200, 224, `${sp3}_Pipe200`);
  addCone(sp3, [6924, y, CL_Z], "X", OD200, OD100, 152, `${sp3}_Red200_100`);
  addCyl(sp3, [7076, y, CL_Z], "X", OD100, 98, `${sp3}_Pipe100`);
  addBox(sp3, [6800, y - 75, SKID_H], [110, 150, CL_Z - OD200 / 2 - SKID_H + 10], `${sp3}_Supp`);
  const sp4 = `Gas_HP_${t}_S4`;
  addCyl(sp4, [7526, y, CL_Z], "X", OD100, 148, `${sp4}_Pipe`);
  const sp5 = `Gas_HP_${t}_S5`;
  addCyl(sp5, [8026, y, CL_Z], "X", OD100, 199, `${sp5}_Pipe`);
  gasYellowPipes.push(sp1, sp2, sp3, sp4, sp5);

  // Filter F-101 / F-201
  const flt = `F_${idx}01_Filter`;
  addCyl(flt, [2750, y, 420], "Z", 406.4, 1180, `${flt}_Shell`);
  addSphere(flt, [2750, y, 420], 414, `${flt}_BotHead`);
  addCyl(flt, [2750, y, 1600], "Z", 470, 90, `${flt}_QuickClosure`);
  addCyl(flt, [2750, y, 1690], "Z", 360, 60, `${flt}_ClosureCap`);
  addCyl(flt, [2750, y + sy * 235, 1300], "Z", 48, 560, `${flt}_DavitPost`);
  addCyl(flt, [2750, y + sy * 235, 1840], "Y", 48, -sy * 235, `${flt}_DavitArm`);
  addCyl(flt, [2300, y, CL_Z], "X", OD200, 900, `${flt}_Nozzles`);
  addCyl(flt, [2300, y, CL_Z], "X", FLG200_100, 42, `${flt}_FlgIn`);
  addCyl(flt, [3200 - 42, y, CL_Z], "X", FLG200_100, 42, `${flt}_FlgOut`);
  addCyl(flt, [2750, y, SKID_H], "Z", 340, 230, `${flt}_Skirt`);
  addCyl(flt, [2750, y, SKID_H], "Z", 440, 25, `${flt}_BaseRing`);

  // Preheater W-101 / W-201
  const hx = `W_${idx}01_Preheater`;
  addCyl(hx, [3820, y, CL_Z], "X", 577, 2560, `${hx}_InsulatedShell`);
  addCyl(hx, [3750, y, CL_Z], "X", 615, 70, `${hx}_TubesheetIn`);
  addCyl(hx, [6380, y, CL_Z], "X", 615, 70, `${hx}_TubesheetOut`);
  addCone(hx, [3542, y, CL_Z], "X", OD200, 457, 208, `${hx}_BonnetIn`);
  addCyl(hx, [3500, y, CL_Z], "X", FLG200_100, 42, `${hx}_GasFlgIn`);
  addCone(hx, [6450, y, CL_Z], "X", 457, OD200, 208, `${hx}_BonnetOut`);
  addCyl(hx, [6700 - 42, y, CL_Z], "X", FLG200_100, 42, `${hx}_GasFlgOut`);
  for (const [si, sx] of [["1", 4250], ["2", 5950]] as const) {
    addBox(hx, [sx - 120, y - 240, SKID_H], [240, 480, 25], `${hx}_SadBase${si}`);
    addBox(hx, [sx - 75, y - 210, SKID_H + 25], [150, 420, CL_Z - 260 - (SKID_H + 25)], `${hx}_SadWeb${si}`);
  }
  const yNozEnd = sy * 1650;
  const nozLen = Math.abs(yNozEnd - y);
  addCyl(hx, [3950, y, CL_Z], "Y", 88.9, sy * nozLen, `${hx}_WW_RL_Noz`);
  addCyl(hx, [3950, yNozEnd - sy * 28, CL_Z], "Y", 230, sy * 28, `${hx}_WW_RL_Flg`);
  addCyl(hx, [6250, y, CL_Z], "Y", 88.9, sy * nozLen, `${hx}_WW_VL_Noz`);
  addCyl(hx, [6250, yNozEnd - sy * 28, CL_Z], "Y", 230, sy * 28, `${hx}_WW_VL_Flg`);
  addCyl(hx, [5100, y, CL_Z + 280], "Z", 114.3, 120, `${hx}_DegasserNeck`);
  addCyl(hx, [5100, y, CL_Z + 400], "Z", 219.1, 320, `${hx}_DegasserPot`);
  addCyl(hx, [5100, y, CL_Z + 720], "Z", 60.3, 180, `${hx}_WW_PSV`);

  // SAV SDV-101/201
  const sav = `SDV_${idx}01_SAV`;
  addCyl(sav, [7174, y, CL_Z], "X", FLG100_100, 36, `${sav}_Flg1`);
  addCyl(sav, [7526 - 36, y, CL_Z], "X", FLG100_100, 36, `${sav}_Flg2`);
  addCyl(sav, [7210, y, CL_Z], "X", 210, 280, `${sav}_Body`);
  addCyl(sav, [7350, y, CL_Z + 100], "Z", 70, 140, `${sav}_Stem`);
  addCyl(sav, [7350, y, CL_Z + 240], "Z", 260, 110, `${sav}_K10aHead`);

  // Monitor PCV-101M/201M
  const mon = `PCV_${idx}01M_Monitor`;
  addCyl(mon, [7674, y, CL_Z], "X", FLG100_100, 36, `${mon}_Flg1`);
  addCyl(mon, [8026 - 36, y, CL_Z], "X", FLG100_100, 36, `${mon}_Flg2`);
  addCyl(mon, [7710, y, CL_Z], "X", 220, 280, `${mon}_Body`);
  addCyl(mon, [7850, y, CL_Z + 105], "Z", 90, 120, `${mon}_PilotNeck`);
  addBox(mon, [7770, y - 75, CL_Z + 225], [160, 150, 130], `${mon}_HON650Pilot`);

  // Working Regulator PCV-101/201
  const reg = `PCV_${idx}01_Regulator`;
  addCyl(reg, [8225, y, CL_Z], "X", FLG100_100, 36, `${reg}_FlgIn`);
  addCone(reg, [8261, y, CL_Z], "X", 210, 310, 372, `${reg}_LowNoiseBody`);
  addCyl(reg, [8675 - 42, y, CL_Z], "X", FLG200_100, 42, `${reg}_FlgOut`);
  addCyl(reg, [8420, y, CL_Z + 120], "Z", 95, 130, `${reg}_PilotNeck`);
  addBox(reg, [8330, y - 80, CL_Z + 250], [180, 160, 145], `${reg}_HON650Pilot`);

  // Inline Silencer S-101/201
  const sil = `S_${idx}01_Silencer`;
  addCyl(sil, [8675, y, CL_Z], "X", FLG200_100, 42, `${sil}_FlgPN100`);
  addCyl(sil, [8717, y, CL_Z], "X", 324, 345, `${sil}_Body`);
  addCyl(sil, [9100 - 38, y, CL_Z], "X", FLG200_40, 38, `${sil}_FlgPN40`);

  buildBallValve(`HV_${idx}02_Train_Outlet`, 9750, y, 457, OD200, FLG200_40, wheelDir);

  // LP insulated spools (separate continuous pieces)
  const OD200_INS = 319.1;
  const lp1 = `Gas_LP_${t}_S1`;
  addCyl(lp1, [9100, y, CL_Z], "X", OD200_INS, 421.5, `${lp1}_Pipe`);
  addBox(lp1, [9240, y - 80, SKID_H], [120, 160, CL_Z - OD200_INS / 2 - SKID_H + 10], `${lp1}_Supp`);
  const lp2 = `Gas_LP_${t}_S2`;
  addCyl(lp2, [9978.5, y, CL_Z], "X", OD200_INS, 261.5, `${lp2}_Pipe`);
  gasInsulPipes.push(lp1, lp2);

  // SBV & Vent Stack
  const sbv = `PSV_${idx}01_SBV_Vent`;
  addCyl(sbv, [9300, y, CL_Z + OD200_INS / 2], "Z", 76, 160, `${sbv}_RiserStub`);
  addCyl(sbv, [9300, y, CL_Z + OD200_INS / 2 + 160], "Z", 185, 32, `${sbv}_SBVFlg`);
  addBox(sbv, [9235, y - 65, CL_Z + OD200_INS / 2 + 192], [130, 130, 180], `${sbv}_Leser441`);
  const zSbvTop = CL_Z + OD200_INS / 2 + 372;
  addCyl(sbv, [9300, y, zSbvTop], "Z", 88.9, 2000 - zSbvTop, `${sbv}_LowerStack`);
  addCyl(sbv, [9300, y, 1980], "Z", 200, 40, `${sbv}_TransportSplitFlg`);
  addCyl(sbv, [9300, y, 2020], "Z", 88.9, 1780, `${sbv}_UpperStack`);
  addCone(sbv, [9300, y, 3830], "Z", 220, 10, 90, `${sbv}_RainCap`);
  addCyl(sbv, [9265, y, 3780], "Z", 12, 60, `${sbv}_CapStrut1`);
  addCyl(sbv, [9335, y, 3780], "Z", 12, 60, `${sbv}_CapStrut2`);
}

buildGasTrain("A", -1);
buildGasTrain("B", 1);

// 5. GAS OUTLET HEADER, HV-002, KKS IS-002 & UNDERGROUND DROP TI-02
const B_OUT = "Gas_Outlet_Header";
addCyl(B_OUT, [10400, -TRAIN_Y, CL_Z], "Y", OD250, 2 * TRAIN_Y, "Outlet_Manifold_Y");
addElbow(B_OUT, [10400, -TRAIN_Y, CL_Z], OD250, "Outlet_Elbow_A");
addCyl(B_OUT, [10240, -TRAIN_Y, CL_Z], "X", OD200, 160, "Outlet_Stub_A");
addElbow(B_OUT, [10400, TRAIN_Y, CL_Z], OD250, "Outlet_Elbow_B");
addCyl(B_OUT, [10240, TRAIN_Y, CL_Z], "X", OD200, 160, "Outlet_Stub_B");
addElbow(B_OUT, [10400, 0, CL_Z], OD250, "Outlet_Tee_Center");
addCyl(B_OUT, [10400, -170, CL_Z], "Y", FLG250_40, 38, "Outlet_SplitFlg_A");
addCyl(B_OUT, [10400, 132, CL_Z], "Y", FLG250_40, 38, "Outlet_SplitFlg_B");
addBox(B_OUT, [10320, -TRAIN_Y - 85, SKID_H], [160, 170, CL_Z - OD250 / 2 - SKID_H + 10], "Outlet_Supp_A");
addBox(B_OUT, [10320, TRAIN_Y - 85, SKID_H], [160, 170, CL_Z - OD250 / 2 - SKID_H + 10], "Outlet_Supp_B");
addCyl(B_OUT, [10400, 0, CL_Z], "X", OD250, 466, "Outlet_To_HV002");
gasYellowPipes.push(B_OUT);

buildBallValve("HV_002_Main_Outlet", 11150, 0, 568, OD250, FLG250_40, -1);

addCyl("Gas_Outlet_Spool_HV_KKS", [11434, 0, CL_Z], "X", OD250, 116, "HV002_To_IS002");
gasYellowPipes.push("Gas_Outlet_Spool_HV_KKS");

addCyl("IS_002_KKS_Outlet", [11550, 0, CL_Z], "X", OD250, 600, "IS002_Body");
addCyl("IS_002_KKS_Outlet", [11740, 0, CL_Z], "X", OD250 + 95, 220, "IS002_DielectricHub");

const B_DROP = "Gas_Outlet_Drop_TI02";
addCyl(B_DROP, [12150, 0, CL_Z], "X", OD250, 450, "IS002_To_Drop");
addElbow(B_DROP, [12600, 0, CL_Z], OD250, "TI02_ElbowTop");
addCyl(B_DROP, [12600, 0, -1200], "Z", OD250, 2000, "TI02_DropPipe");
addElbow(B_DROP, [12600, 0, -1200], OD250, "TI02_ElbowBot");
addCyl(B_DROP, [12600, 0, -1200], "X", OD250, 500, "TI02_HorizOut");
addBox(B_DROP, [12220, -90, 0], [160, 180, CL_Z - OD250 / 2 + 10], "Outlet_Ext_Supp");
gasYellowPipes.push(B_DROP);

// 6. WARM WATER SUPPLY 90 C & RETURN 70 C WITH W-SAV, TCV & BATTERY LIMIT
const WW_OD100 = 154;
const WW_OD80 = 128;
const WW_FLG100 = 220;
const WW_FLG80_100 = 230;
const WW_FLG80_16 = 200;

const wwSupplyBodies: string[] = ["WW_Supply_LP_90C"];
const wwReturnBodies: string[] = ["WW_Return_LP_70C"];

const B_WW_VL = "WW_Supply_LP_90C";
addCyl(B_WW_VL, [950, -2510, WW_VL_Z], "Y", WW_OD100, 2510 + WW_VL_Y, "WW_VL_CrossHdr");
addCyl(B_WW_VL, [950, -170, WW_VL_Z], "Y", WW_FLG100, 32, "WW_VL_SplitFlgA");
addCyl(B_WW_VL, [950, 138, WW_VL_Z], "Y", WW_FLG100, 32, "WW_VL_SplitFlgB");

for (const [t, sy, sdvIdx] of [["A", -1, "301A"], ["B", 1, "401A"]] as const) {
  const yv = sy * WW_VL_Y;
  addElbow(B_WW_VL, [950, yv, WW_VL_Z], WW_OD100, `WW_VL_Tee_${t}`);
  addCyl(B_WW_VL, [950, yv, WW_VL_Z], "X", WW_OD80, 5670 - 950, `WW_VL_Run1_${t}`);
  addBox(B_WW_VL, [2600, yv - 45, SKID_H], [90, 90, WW_VL_Z - WW_OD80 / 2 - SKID_H + 5], `WW_VL_Sup1_${t}`);
  addBox(B_WW_VL, [4800, yv - 45, SKID_H], [90, 90, WW_VL_Z - WW_OD80 / 2 - SKID_H + 5], `WW_VL_Sup2_${t}`);

  const wsav = `SDV_${sdvIdx}_WSAV_VL`;
  addCyl(wsav, [5670, yv, WW_VL_Z], "X", WW_FLG80_100, 28, `${wsav}_F1`);
  addCyl(wsav, [5698, yv, WW_VL_Z], "X", 175, 104, `${wsav}_Wafer`);
  addCyl(wsav, [5802, yv, WW_VL_Z], "X", WW_FLG80_100, 28, `${wsav}_F2`);
  addCyl(wsav, [5750, yv, WW_VL_Z + 80], "Z", 60, 150, `${wsav}_ActStem`);
  addCyl(wsav, [5750, yv, WW_VL_Z + 230], "Z", 180, 95, `${wsav}_CtrlHead`);

  // Separate PN 100 HP water spool between W-SAV and Preheater VL nozzle!
  const hpW = `WW_Supply_HP_${t}`;
  addCyl(hpW, [5830, yv, WW_VL_Z], "X", 88.9, 6250 - 5830, `${hpW}_RunX`);
  addElbow(hpW, [6250, yv, WW_VL_Z], 88.9, `${hpW}_ElbBot`);
  addCyl(hpW, [6250, yv, WW_VL_Z], "Z", 88.9, CL_Z - WW_VL_Z, `${hpW}_Riser`);
  addElbow(hpW, [6250, yv, CL_Z], 88.9, `${hpW}_ElbTop`);
  addCyl(hpW, [6250, yv, CL_Z], "Y", 88.9, -sy * (WW_VL_Y - 1650), `${hpW}_ToHX`);
  wwSupplyBodies.push(hpW);
}

const B_WW_RL = "WW_Return_LP_70C";
addCyl(B_WW_RL, [1350, -2510, WW_RL_Z], "Y", WW_OD100, 2510 + WW_RL_Y, "WW_RL_CrossHdr");
addCyl(B_WW_RL, [1350, -170, WW_RL_Z], "Y", WW_FLG100, 32, "WW_RL_SplitFlgA");
addCyl(B_WW_RL, [1350, 138, WW_RL_Z], "Y", WW_FLG100, 32, "WW_RL_SplitFlgB");

for (const [t, sy, sdvIdx, tcvIdx] of [["A", -1, "301B", "301"], ["B", 1, "401B", "401"]] as const) {
  const yr = sy * WW_RL_Y;
  // Separate PN 100 HP water spool from Preheater RL nozzle to W-SAV RL
  const hpR = `WW_Return_HP_${t}`;
  addCyl(hpR, [3950, sy * 1650, CL_Z], "Y", 88.9, sy * (WW_RL_Y - 1650), `${hpR}_FromHX`);
  addElbow(hpR, [3950, yr, CL_Z], 88.9, `${hpR}_ElbTop`);
  addCyl(hpR, [3950, yr, WW_RL_Z], "Z", 88.9, CL_Z - WW_RL_Z, `${hpR}_Drop`);
  addElbow(hpR, [3950, yr, WW_RL_Z], 88.9, `${hpR}_ElbBot`);
  addCyl(hpR, [3530, yr, WW_RL_Z], "X", 88.9, 3950 - 3530, `${hpR}_ToWSAV`);
  wwReturnBodies.push(hpR);

  const wsav = `SDV_${sdvIdx}_WSAV_RL`;
  addCyl(wsav, [3370, yr, WW_RL_Z], "X", WW_FLG80_100, 28, `${wsav}_F1`);
  addCyl(wsav, [3398, yr, WW_RL_Z], "X", 175, 104, `${wsav}_Wafer`);
  addCyl(wsav, [3502, yr, WW_RL_Z], "X", WW_FLG80_100, 28, `${wsav}_F2`);
  addCyl(wsav, [3450, yr, WW_RL_Z + 80], "Z", 60, 150, `${wsav}_ActStem`);
  addCyl(wsav, [3450, yr, WW_RL_Z + 230], "Z", 180, 95, `${wsav}_CtrlHead`);

  const midR = `WW_Return_Mid_${t}`;
  addCyl(midR, [2895, yr, WW_RL_Z], "X", WW_OD80, 3370 - 2895, `${midR}_Spool`);
  wwReturnBodies.push(midR);

  const tcv = `TCV_${tcvIdx}_WW_Ctrl`;
  addCyl(tcv, [2605, yr, WW_RL_Z], "X", WW_FLG80_16, 26, `${tcv}_F1`);
  addCyl(tcv, [2895 - 26, yr, WW_RL_Z], "X", WW_FLG80_16, 26, `${tcv}_F2`);
  addCyl(tcv, [2631, yr, WW_RL_Z], "X", 140, 238, `${tcv}_Body`);
  addCyl(tcv, [2750, yr, WW_RL_Z + 70], "Z", 55, 220, `${tcv}_Bonnet`);
  addCyl(tcv, [2750, yr, WW_RL_Z + 290], "Z", 270, 110, `${tcv}_DiaphragmAct`);

  addCyl(B_WW_RL, [1350, yr, WW_RL_Z], "X", WW_OD80, 2605 - 1350, `WW_RL_ToHdr_${t}`);
  addElbow(B_WW_RL, [1350, yr, WW_RL_Z], WW_OD100, `WW_RL_Tee_${t}`);
  addBox(B_WW_RL, [1950, yr - 45, SKID_H], [90, 90, WW_RL_Z - WW_OD80 / 2 - SKID_H + 5], `WW_RL_Sup_${t}`);
}

// 7. BATTERY LIMIT COUNTER-FLANGES (TI-03 & TI-04) & EMSR JUNCTION BOXES
addCyl("TI_03_Battery_Limit_VL", [950, -2550, WW_VL_Z], "Y", WW_FLG100, 40, "TI03_VL_Gegenflansch");
addCyl("TI_04_Battery_Limit_RL", [1350, -2550, WW_RL_Z], "Y", WW_FLG100, 40, "TI04_RL_Gegenflansch");

for (const [jb, sy] of [["JB_01_EMSR", -1], ["JB_02_EMSR", 1]] as const) {
  const yj = sy * 2360;
  addBox(jb, [1870, yj - 30, SKID_H], [60, 60, 880], `${jb}_Post`);
  addBox(jb, [1700, yj - 90, 1080], [400, 180, 500], `${jb}_Enclosure`);
}

// 8. INDUSTRIAL PBR APPEARANCES
const paint = (bodies: string[], color: string, metallic = 0.25, roughness = 0.45) => {
  appearance.assign({ bodies, color, opacity: 1, pbr: { metallic, roughness, dielectric_ior: 1.5 } });
};

paint(["Concrete_Foundation"], "#c8cac6", 0.0, 0.85);
paint(["Skid_Frame_A", "Skid_Frame_B"], "#8894a0", 0.75, 0.40);
paint(gasYellowPipes, "#e8b923", 0.20, 0.35);
paint(gasInsulPipes, "#c9d1d9", 0.65, 0.35);
paint(["IS_001_KKS_Inlet", "IS_002_KKS_Outlet"], "#1b4f72", 0.25, 0.40);
paint(["HV_001_Main_Inlet", "HV_101_Train_Inlet", "HV_201_Train_Inlet", "HV_102_Train_Outlet", "HV_202_Train_Outlet", "HV_002_Main_Outlet"], "#2471a3", 0.35, 0.35);
paint(["F_101_Filter", "F_201_Filter"], "#34495e", 0.45, 0.40);
paint(["W_101_Preheater", "W_201_Preheater"], "#d5dbe0", 0.80, 0.30);
paint(["SDV_101_SAV", "SDV_201_SAV", "SDV_301A_WSAV_VL", "SDV_301B_WSAV_RL", "SDV_401A_WSAV_VL", "SDV_401B_WSAV_RL"], "#c0392b", 0.30, 0.35);
paint(["PCV_101M_Monitor", "PCV_201M_Monitor"], "#d35400", 0.30, 0.35);
paint(["PCV_101_Regulator", "PCV_201_Regulator"], "#16a085", 0.35, 0.35);
paint(["S_101_Silencer", "S_201_Silencer"], "#a6b1b8", 0.80, 0.30);
paint(["PSV_101_SBV_Vent", "PSV_201_SBV_Vent"], "#e67e22", 0.40, 0.40);
paint(wwSupplyBodies, "#d9483b", 0.20, 0.40);
paint(wwReturnBodies, "#2e86c1", 0.20, 0.40);
paint(["TCV_301_WW_Ctrl", "TCV_401_WW_Ctrl"], "#229954", 0.35, 0.35);
paint(["TI_03_Battery_Limit_VL", "TI_04_Battery_Limit_RL"], "#f1c40f", 0.85, 0.25);
paint(["JB_01_EMSR", "JB_02_EMSR"], "#e5e8ec", 0.15, 0.45);

const meas = inspect.measure({});
const interf = inspect.interference({});
({
  bodies: meas.total.bodies,
  bbox: meas.total.bbox,
  interference_count: interf.count,
  unchecked_count: interf.unchecked.length,
  interferences: interf.interferences.map((h: any) => ({ a: h.a, b: h.b, vol_mm3: Math.round(h.volume_mm3), center: h.center })),
});
