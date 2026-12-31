"""Single source for the controller: every part, its JLCPCB number and its nets.

make_schematic.py and make_board.py both read this file, so the schematic and
the board cannot drift apart.
"""
G = "GND"
FP = dict(
    R="Resistor_SMD:R_0603_1608Metric", C="Capacitor_SMD:C_0603_1608Metric",
    C08="Capacitor_SMD:C_0805_2012Metric", C12="Capacitor_SMD:C_1206_3216Metric",
    LED="LED_SMD:LED_0603_1608Metric", SMA="Diode_SMD:D_SMA", SMB="Diode_SMD:D_SMB",
    SOT23="Package_TO_SOT_SMD:SOT-23", SO8="Package_SO:SOIC-8_3.9x4.9mm_P1.27mm",
    PTC18="Fuse:Fuse_1812_4532Metric", F12="Fuse:Fuse_1206_3216Metric",
    IND="sff:IND_7.3x6.6", BUZ="sff:BUZZER_9.6x9.6", TBM="sff:KF128-7.5-2P", E3="sff:KF2EDGR-3.5-3P", E4="sff:KF2EDGR-3.5-4P",
    RLY="sff:G5NB-1A-E", HLK="sff:HLK-20M12", FH="sff:BLX-A", MOV="sff:MOV_10D561K", NTC="sff:NTC_10D-9", IRR="sff:IRM-H638T",
    SKT="Connector_PinSocket_2.54mm:PinSocket_1x22_P2.54mm_Vertical", SOD="Diode_SMD:D_SOD-123",
)
# value -> JLCPCB part number (basic library parts wherever one exists)
RES = {"100": "C22775", "120": "C22787", "1k": "C21190", "4.7k": "C23162", "5.1k": "C23186",
       "10k": "C25804", "15k": "C22809", "27k": "C22967", "30k": "C22984", "100k": "C25803"}
CAP = {"47pF": "C1671", "3.3nF": "C1613", "10nF": "C57112", "100nF": "C14663", "1uF": "C15849"}

parts = []          # dicts: ref, sym, value, fp, lcsc, nets {pin: net or None}, block, mpn
_n = {}


def ref(prefix):
    _n[prefix] = _n.get(prefix, 0) + 1
    return f"{prefix}{_n[prefix]}"


def add(block, prefix, sym, value, fp, lcsc, nets, mpn="", tag="", dnp=False):
    p = dict(block=block, ref=ref(prefix), sym=sym, value=value, fp=FP.get(fp, fp), lcsc=lcsc,
             nets={str(k): v for k, v in nets.items()}, mpn=mpn, tag=tag, dnp=dnp)
    parts.append(p)
    return p


def R(b, v, a, c, tag=""): return add(b, "R", "R", v, "R", RES[v], {1: a, 2: c}, tag=tag)
def C(b, v, a, c=G, tag=""): return add(b, "C", "C", v, "C", CAP[v], {1: a, 2: c}, tag=tag)
def C10(b, a, tag=""): return add(b, "C", "C", "10uF 25V", "C08", "C15850", {1: a, 2: G}, "CL21A106KAYNNNE", tag)
def C22(b, a, tag=""): return add(b, "C", "C", "22uF 25V", "C12", "C12891", {1: a, 2: G}, "CL31A226KAHNNNE", tag)
def SS34(b, k, a, tag=""): return add(b, "D", "D_Schottky", "SS34", "SMA", "C8678", {1: k, 2: a}, "SS34", tag)
def FET(b, g, d, tag=""): return add(b, "Q", "NMOS", "AO3400A", "SOT23", "C20917", {1: g, 2: G, 3: d}, "AO3400A", tag)
def plug(b, name, *nets, tag=""):
    n = len(nets); code = {3: "C441172", 4: "C441173"}[n]
    return add(b, "J", f"Conn_{n}P", name, f"E{n}", code, dict(enumerate(nets, 1)), f"KF2EDGR-3.5-{n}P", tag)
def mains(b, name, p1, p2, tag=""): return add(b, "J", "Conn_2P", name, "TBM", "C474954", {1: p1, 2: p2}, "KF128-7.5-2P", tag)


# Every net that is connected to the mains starts with M_. The board rules keep 8 mm between those and all others.
# ---------------------------------------------------------------- mains side
# The blocks face the top edge, so pin 1 is the right-hand screw.
b = "1  MAINS: inlet, fuses, surge protection, 12 V supply"
mains(b, "MAINS IN  L N", "M_N", "M_L", "J_IN")
add(b, "F", "Fuse", "T4A 250V, 5x20", "FH", "C41371862", {1: "M_LF", 2: "M_L"}, "BLX-A-B", "F_MAIN")
add(b, "F", "Fuse", "T2A 250V, 5x20", "FH", "C41371862", {1: "M_LF", 2: "M_LPS"}, "BLX-A-B", "F_PSU")
add(b, "RV", "Varistor", "10D561K", "MOV", "C113236", {1: "M_LF", 2: "M_N"}, "10D561K", "MOV")
add(b, "U", "HLK20M12", "HLK-20M12", "HLK", "C465408", {1: "M_N", 2: "M_LPS", 3: G, 4: "+12V"}, "HLK-20M12", "U_PSU")
add(b, "C", "C_Polarized", "470uF 25V", "Capacitor_SMD:CP_Elec_10x10.5", "C970707", {1: "+12V", 2: G}, "RVT1E471M1010", "C_BULK")
add(b, "H", "PE", "0V to earth, M3", "MountingHole:MountingHole_3.2mm_M3_Pad_Via", "", {1: G}, tag="H_PE")

b = "2  MAINS: seven relays, coils on the 12 V side"
RELAY = [("LAMP1", "12V_LAMP", "G_LAMP1"), ("LAMP2", "12V_LAMP", "G_LAMP2"), ("LAMP3", "12V_LAMP", "G_LAMP3"), ("LAMP4", "12V_LAMP", "G_LAMP4"),
         ("PUMP", "+12V", "PUMP_ON"), ("HUMID", "+12V", "G_HUM"), ("SPARE", "+12V", "G_SPARE")]
for i, (name, rail, gate) in enumerate(RELAY, 1):
    lamp = name.startswith("LAMP")
    add(b, "K", "RelayNO", f"{name}  G5NB-1A-E 12V", "RLY", "C225714",
        {1: rail, 4: f"COIL{i}", 2: "M_LF", 3: f"M_R{i}" if lamp else f"M_{name}"}, "G5NB-1A-E DC12", f"K{i}")
    if lamp: add(b, "RT", "NTC", "10D-9", "NTC", "C2839611", {1: f"M_{name}", 2: f"M_R{i}"}, "10D-9", f"RT{i}")
    add(b, "D", "D_Schottky", "1N4148W", "SOD", "C81598", {1: rail, 2: f"COIL{i}"}, "1N4148W", f"D_K{i}")
    FET(b, gate, f"COIL{i}", f"Q_K{i}")
    # The pump gate is pulled up: roots keep getting water if the controller is missing, blank or resetting.
    R(b, "10k", gate, "+3V3" if name == "PUMP" else G, f"RG_K{i}")
    R(b, "4.7k", rail, f"KLED{i}", f"RL_K{i}")
    add(b, "D", "LED", "red", "LED", "C2286", {1: f"COIL{i}", 2: f"KLED{i}"}, "KT-0603R", f"LD_K{i}")
mains(b, "LAMP1 LAMP2", "M_LAMP2", "M_LAMP1", "J_L12"); mains(b, "LAMP3 LAMP4", "M_LAMP4", "M_LAMP3", "J_L34")
mains(b, "LAMPS  N N", "M_N", "M_N", "J_LN")
mains(b, "PUMP  L N", "M_N", "M_PUMP", "J_PU"); mains(b, "HUMID  L N", "M_N", "M_HUMID", "J_HU"); mains(b, "SPARE  L N", "M_N", "M_SPARE", "J_SP")

# ---------------------------------------------------------------- low voltage
b = "3  5 V buck and 3.3 V regulator"
C10(b, "+12V", "C_IN1"); C10(b, "+12V", "C_IN2"); C(b, "100nF", "+12V", G, "C_IN3")
add(b, "U", "TPS54331", "TPS54331DR", "SO8", "C9865",
    {1: "BOOT", 2: "+12V", 3: None, 4: "SS", 5: "FB", 6: "COMP", 7: G, 8: "SW"}, "TPS54331DR", "U_BUCK")
C(b, "100nF", "BOOT", "SW", "C_BOOT"); C(b, "10nF", "SS", G, "C_SS")
SS34(b, "SW", G, "D_SW")
add(b, "L", "L", "10uH 4A", "IND", "C207842", {1: "SW", 2: "BUCK_OUT"}, "SLO0630H100MTT", "L_BUCK")
C22(b, "BUCK_OUT", "C_O1"); C22(b, "BUCK_OUT", "C_O2")
R(b, "27k", "BUCK_OUT", "FB", "R_FB1"); R(b, "4.7k", "FB", G, "R_FB2")
R(b, "30k", "COMP", "COMP_Z", "R_Z"); C(b, "3.3nF", "COMP_Z", G, "C_Z"); C(b, "47pF", "COMP", G, "C_P")
SS34(b, "+5V", "BUCK_OUT", "D_OR1")          # stops USB power on the module from feeding back
C22(b, "+5V", "C_5V")
add(b, "U", "AMS1117", "AMS1117-3.3", "Package_TO_SOT_SMD:SOT-223-3_TabPin2", "C6186",
    {1: G, 2: "+3V3", 3: "+5V"}, "AMS1117-3.3", "U_LDO")
C22(b, "+3V3", "C_3V3"); C(b, "100nF", "+3V3", G, "C_3V3b")
R(b, "1k", "+3V3", "PWR_LED", "R_PWR")
add(b, "D", "LED", "red", "LED", "C2286", {1: G, 2: "PWR_LED"}, "KT-0603R", "D_PWR")
for tag, a, c in (("F_FAN", "+12V", "12V_FAN"), ("F_AUX", "+12V", "12V_AUX")):
    add(b, "F", "Polyfuse", "2A 16V", "PTC18", "C883156", {1: a, 2: c}, "BSMD1812-200-16V", tag)
for tag, a, c in (("F_5VS", "+5V", "5V_S"), ("F_3VS", "+3V3", "3V3_S")):
    add(b, "F", "Polyfuse", "500mA 16V", "F12", "C883124", {1: a, 2: c}, "BSMD1206-050-16V", tag)

b = "4  Sockets for an ESP32-S3-DevKitC-1 module"
# J3 of the module (left end: GND) and J1 (left end: 3V3). The module has its own 3.3 V, which stays separate.
MJ3 = [G, None, None, "AI1_IO", "AI2_IO", "FANM_PWM", "FANA_PWM", "FANL_PWM", "PUMP_ON", None, None, None, None, None, None, None, "BUZ", "RS_DE", None, None, G, G]
MJ1 = [None, None, "EN", "SDA", "SCL", "OW_IO", "IR_PWM", "IR_RX", "RS_RO", "RS_DI", "T_IRQ", "T_CS", None, None, "TFT_DC", "TFT_CS",
       "TFT_MOSI", "TFT_SCK", "TFT_MISO", "TFT_BL", "+5V", G]
for tag, name, m in (("J_M3", "ESP32-S3 J3 row", MJ3), ("J_M1", "ESP32-S3 J1 row", MJ1), ("J_M1W", "J1 row, wide modules", MJ1)):
    add(b, "J", "Module_" + tag[2:4], name, "SKT", "C41376161", dict(enumerate(m, 1)), "HC-PM254-8.5H-1x22PZ", tag)
C22(b, "+5V", "C_MOD")
R(b, "10k", "+3V3", "TFT_CS", "R_CS"); R(b, "10k", "+3V3", "T_CS", "R_TCS")
R(b, "4.7k", "+3V3", "SDA", "R_SDA"); R(b, "4.7k", "+3V3", "SCL", "R_SCL")


def esd(b, a, c, v, tag):
    add(b, "U", "USBLC6", "USBLC6-2SC6", "Package_TO_SOT_SMD:SOT-23-6", "C2827654",
        {1: a, 6: a, 3: c, 4: c, 2: G, 5: v}, "USBLC6-2SC6", tag)


b = "5  I/O expander for the slow signals"
XP = {1: None, 2: G, 3: G, 21: G, 12: G, 24: "+3V3", 22: "SCL", 23: "SDA",
      4: "G_LAMP1", 5: "G_LAMP2", 6: "G_LAMP3", 7: "G_LAMP4", 8: "G_HUM", 9: "G_SPARE", 10: "G_AUX1", 11: "G_AUX2",
      13: "LEVEL_IO", 14: "LEAK_IO", 15: "CUT_IO", 16: None, 17: None, 18: None, 19: None, 20: None}
add(b, "U", "XL9555", "XL9555", "Package_SO:TSSOP-24_4.4x7.8mm_P0.65mm", "C609791", XP, "XL9555", "U_EXP")
C(b, "100nF", "+3V3", G, "C_EXP")

b = "6  12 V outputs: three fans, two spares for dosing pumps"
for i, (name, rail, gate) in enumerate([("FANL", "12V_FAN", "FANL_PWM"), ("FANA", "12V_FAN", "FANA_PWM"), ("FANM", "12V_FAN", "FANM_PWM"),
                                        ("AUX1", "12V_AUX", "G_AUX1"), ("AUX2", "12V_AUX", "G_AUX2")], 1):
    FET(b, gate, f"{name}_N", f"Q_O{i}"); SS34(b, rail, f"{name}_N", f"D_O{i}"); R(b, "10k", gate, G, f"RG_O{i}")
plug(b, "FANS", "12V_FAN", "FANL_N", "FANA_N", "FANM_N", tag="J_FAN")
plug(b, "DOSING", "12V_AUX", "AUX1_N", "AUX2_N", tag="J_AUX")
plug(b, "LAMP CUTOUT", "+12V", "CUT_RET", G, tag="J_CUT")
add(b, "F", "Polyfuse", "500mA 16V", "F12", "C883124", {1: "CUT_RET", 2: "12V_LAMP"}, "BSMD1206-050-16V", "F_CUT")
R(b, "27k", "12V_LAMP", "CUT_IO", "R_CUT1"); R(b, "10k", "CUT_IO", G, "R_CUT2")

b = "7  Sensor sockets"
plug(b, "LEVEL + LEAK", "LEVEL", G, "LEAK", G, tag="J_LVL")
for n, v in (("LEVEL", "4.7k"), ("LEAK", "100k")):
    R(b, v, "+3V3", n, f"RU_{n}"); R(b, "10k", n, f"{n}_IO", f"RS_{n}"); C(b, "10nF", f"{n}_IO", G, f"C_{n}")
for i, n in ((1, "PH"), (2, "EC")):
    add(b, "J", "Conn_3P", f"{n} (Gravity)", "Connector_JST:JST_PH_S3B-PH-K_1x03_P2.00mm_Horizontal", "C160236", {1: G, 2: "5V_S", 3: f"AI{i}"}, "S3B-PH-KL(LF)(SN)", f"J_{n}")
    R(b, "10k", f"AI{i}", f"AI{i}_IO", f"RS_AI{i}"); R(b, "15k", f"AI{i}_IO", G, f"RD_AI{i}"); C(b, "100nF", f"AI{i}_IO", G, f"C_AI{i}")
plug(b, "1-WIRE DS18B20", "3V3_S", "OW", G, tag="J_OW")
R(b, "4.7k", "+3V3", "OW", "RU_OW"); R(b, "100", "OW", "OW_IO", "RS_OW")
esd(b, "OW", "OW", "+3V3", "U_ESD1")
plug(b, "I2C", "3V3_S", G, "SDA", "SCL", tag="J_I2C")
add(b, "J", "Qwiic", "I2C (Qwiic)", "Connector_JST:JST_SH_SM04B-SRSS-TB_1x04-1MP_P1.00mm_Horizontal", "C160404",
    {1: G, 2: "3V3_S", 3: "SDA", 4: "SCL", "MP": G}, "SM04B-SRSS-TB(LF)(SN)", "J_Q")
esd(b, "SDA", "SCL", "+3V3", "U_ESD2")
for i in (1, 2): plug(b, f"RS485 port {i}", "12V_AUX", G, "RS_A", "RS_B", tag=f"J_RS{i}")
add(b, "U", "SP3485", "SP3485EN", "SO8", "C8963",
    {1: "RS_RO", 2: "RS_DE", 3: "RS_DE", 4: "RS_DI", 5: G, 6: "RS_A", 7: "RS_B", 8: "+3V3"}, "SP3485EN-L/TR", "U_485")
C(b, "100nF", "+3V3", G, "C_485"); R(b, "10k", "+3V3", "RS_RO", "R_RO"); R(b, "10k", "RS_DE", G, "R_DE")
R(b, "4.7k", "+3V3", "RS_A", "R_BA"); R(b, "4.7k", "RS_B", G, "R_BB")

b = "8  Infrared, touch screen, buzzer"
add(b, "J", "Jack35", "IR emitter, 3.5 mm", "Connector_Audio:Jack_3.5mm_PJ320D_Horizontal", "C431535", {"T": "5V_S", "R1": "IR_K", "R2": "IR_K", "S": "IR_K"}, "PJ-320D", "J_IR")
R(b, "100", "IR_K", "IR_D", "R_IR1"); R(b, "100", "IR_K", "IR_D", "R_IR2")
FET(b, "IR_PWM", "IR_D", "Q_IR"); R(b, "10k", "IR_PWM", G, "RG_IR")
add(b, "U", "IRRX", "IRM-H638T", "IRR", "C91447", {1: G, 2: G, 3: "IR_RX", 4: "IR_VCC"}, "IRM-H638T/TR2", "U_IRR")
R(b, "100", "+3V3", "IR_VCC", "R_IRV"); C10(b, "IR_VCC", "C_IRV")
add(b, "J", "TFT", "2.8in ILI9341 touch (MSP2807)", "Connector_PinHeader_2.54mm:PinHeader_1x14_P2.54mm_Vertical", "C22465874",
    {1: "+5V", 2: G, 3: "TFT_CS", 4: "EN", 5: "TFT_DC", 6: "TFT_MOSI", 7: "TFT_SCK", 8: "TFT_BL",
     9: "TFT_MISO", 10: "TFT_SCK", 11: "T_CS", 12: "TFT_MOSI", 13: "TFT_MISO", 14: "T_IRQ"}, "PZ254V-11-14P", "J_TFT")
C10(b, "+5V", "C_TFT")
add(b, "BZ", "Buzzer", "5V active", "BUZ", "C96127", {1: "+5V", 2: "BUZ_K"}, "MLT-9650", "BZ1")
FET(b, "BUZ", "BUZ_K", "Q_BZ"); R(b, "10k", "BUZ", G, "RG_BZ"); SS34(b, "+5V", "BUZ_K", "D_BZ")

BY = {p["tag"]: p for p in parts if p["tag"]}
assert len(BY) == sum(bool(p["tag"]) for p in parts), "duplicate tag"

if __name__ == "__main__":
    from collections import Counter
    nets = Counter(n for p in parts for n in p["nets"].values() if n)
    print(len(parts), "parts", len(nets), "nets", len({p["lcsc"] for p in parts if p["lcsc"]}), "order lines")
    print("single-pin nets:", [n for n, c in nets.items() if c < 2])
