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
    TB="sff:KF350-3.5-2P", ESP="sff:ESP32-C6-WROOM-1", IND="sff:IND_7.3x6.6", BUZ="sff:BUZZER_9.6x9.6",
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
def TB(b, name, p1, p2, tag=""): return add(b, "J", "Conn_2P", name, "TB", "C474892", {1: p1, 2: p2}, "KF350-3.5-2P", tag)


# ---------------------------------------------------------------- power
b = "1  12 V input, reverse-polarity and surge protection"
TB(b, "12V IN", "VIN_RAW", G, "J_PWR")
add(b, "F", "Fuse", "5A", "F12", "C57525", {1: "VIN_RAW", 2: "VIN_F"}, "0466005.NRHF", "F_IN")
add(b, "Q", "AO4407A", "AO4407A", "SO8", "C16072",
    {1: "+12V", 2: "+12V", 3: "+12V", 4: "RPP_G", 5: "VIN_F", 6: "VIN_F", 7: "VIN_F", 8: "VIN_F"}, "AO4407A", "Q_RPP")
R(b, "100k", "RPP_G", G, "R_RPP")
add(b, "D", "D_TVS_Uni", "SMBJ15A", "SMB", "C113988", {1: "+12V", 2: G}, "SMBJ15A", "D_TVS")
add(b, "C", "C_Polarized", "470uF 25V", "Capacitor_SMD:CP_Elec_10x10.5", "C970707", {1: "+12V", 2: G}, "RVT1E471M1010", "C_BULK")

b = "2  5 V buck, 3.3 V regulator, USB power"
C10(b, "+12V", "C_IN1"); C10(b, "+12V", "C_IN2"); C(b, "100nF", "+12V", G, "C_IN3")
add(b, "U", "TPS54331", "TPS54331DR", "SO8", "C9865",
    {1: "BOOT", 2: "+12V", 3: None, 4: "SS", 5: "FB", 6: "COMP", 7: G, 8: "SW"}, "TPS54331DR", "U_BUCK")
C(b, "100nF", "BOOT", "SW", "C_BOOT"); C(b, "10nF", "SS", G, "C_SS")
SS34(b, "SW", G, "D_SW")
add(b, "L", "L", "10uH 4A", "IND", "C207842", {1: "SW", 2: "BUCK_OUT"}, "SLO0630H100MTT", "L_BUCK")
C22(b, "BUCK_OUT", "C_O1"); C22(b, "BUCK_OUT", "C_O2")
R(b, "27k", "BUCK_OUT", "FB", "R_FB1"); R(b, "4.7k", "FB", G, "R_FB2")
R(b, "30k", "COMP", "COMP_Z", "R_Z"); C(b, "3.3nF", "COMP_Z", G, "C_Z"); C(b, "47pF", "COMP", G, "C_P")
SS34(b, "+5V", "BUCK_OUT", "D_OR1"); SS34(b, "+5V", "VBUS", "D_OR2")
C22(b, "+5V", "C_5V")
add(b, "U", "AMS1117", "AMS1117-3.3", "Package_TO_SOT_SMD:SOT-223-3_TabPin2", "C6186",
    {1: G, 2: "+3V3", 3: "+5V"}, "AMS1117-3.3", "U_LDO")
C22(b, "+3V3", "C_3V3"); C(b, "100nF", "+3V3", G, "C_3V3b")
R(b, "1k", "+3V3", "PWR_LED", "R_PWR")
add(b, "D", "LED", "red", "LED", "C2286", {1: G, 2: "PWR_LED"}, "KT-0603R", "D_PWR")

b = "3  Resettable fuses, one per group of loads"
for tag, a, c in (("F_PUMP", "+12V", "12V_PUMP"), ("F_LAMP", "+12V", "12V_LAMP_F"),
                  ("F_FAN", "+12V", "12V_FAN"), ("F_AUX", "+12V", "12V_AUX")):
    add(b, "F", "Polyfuse", "2A 16V", "PTC18", "C883156", {1: a, 2: c}, "BSMD1812-200-16V", tag)
for tag, a, c in (("F_5VS", "+5V", "5V_S"), ("F_3VS", "+3V3", "3V3_S")):
    add(b, "F", "Polyfuse", "500mA 6V", "F12", "C69688", {1: a, 2: c}, "nSMD050", tag)
TB(b, "LAMP CUTOUT", "12V_LAMP_F", "12V_LAMP", "J_CUT")

# ---------------------------------------------------------------- controller
b = "4  ESP32-C6 controller"
ESP = {1: G, 2: "+3V3", 3: "EN", 4: "TFT_DC", 5: "TFT_BL", 6: "TFT_SCK", 7: "TFT_MOSI", 8: "DI1_IO", 9: "OW_IO",
       10: "SDA", 11: "SCL", 12: "RS_DE", 13: "USB_DN", 14: "USB_DP", 15: "BTN_LIGHT", 16: "ENC_A", 17: "ENC_B",
       18: "IR_PWM", 19: "PUMP_PWM", 20: "FANL_PWM", 21: "FANF_PWM", 22: None, 23: "TFT_CS", 24: "RS_RO", 25: "RS_DI",
       26: "AI2_IO", 27: "AI1_IO", 28: G, 29: G}
add(b, "U", "ESP32C6", "ESP32-C6-WROOM-1-N8", "ESP", "C5366877", ESP, "ESP32-C6-WROOM-1-N8", "U_MCU")
C22(b, "+3V3", "C_MCU1"); C(b, "100nF", "+3V3", G, "C_MCU2")
R(b, "10k", "+3V3", "EN", "R_EN"); C(b, "1uF", "EN", G, "C_EN")
R(b, "10k", "+3V3", "TFT_CS", "R_CS")
R(b, "4.7k", "+3V3", "SDA", "R_SDA"); R(b, "4.7k", "+3V3", "SCL", "R_SCL")

b = "5  USB-C, for programming and bench power"
add(b, "J", "USB_C", "USB-C", "Connector_USB:USB_C_Receptacle_HRO_TYPE-C-31-M-12", "C165948",
    {"A1": G, "A12": G, "B1": G, "B12": G, "A4": "VBUS", "A9": "VBUS", "B4": "VBUS", "B9": "VBUS", "A5": "CC1", "B5": "CC2",
     "A6": "USB_DP", "B6": "USB_DP", "A7": "USB_DN", "B7": "USB_DN", "A8": None, "B8": None, "S1": G}, "TYPE-C-31-M-12", "J_USB")
R(b, "5.1k", "CC1", G, "R_CC1"); R(b, "5.1k", "CC2", G, "R_CC2")


def esd(b, a, c, v, tag):
    add(b, "U", "USBLC6", "USBLC6-2SC6", "Package_TO_SOT_SMD:SOT-23-6", "C2827654",
        {1: a, 6: a, 3: c, 4: c, 2: G, 5: v}, "USBLC6-2SC6", tag)


esd(b, "USB_DN", "USB_DP", "VBUS", "U_ESD1")

b = "6  I/O expander: slow outputs, buttons and switches"
XP = {1: None, 2: G, 3: G, 21: G, 12: G, 24: "+3V3", 22: "SCL", 23: "SDA",
      4: "G_LAMP1", 5: "G_LAMP2", 6: "G_LAMP3", 7: "G_LAMP4", 8: "G_FANM", 9: "G_HUM", 10: "G_AUX1", 11: "G_AUX2",
      13: "G_AUX3", 14: "BUZ", 15: "ENC_SW", 16: "BTN_BACK", 17: "DI2_IO", 18: "DI3_IO", 19: "DI4_IO", 20: "X0"}
add(b, "U", "XL9555", "XL9555", "Package_SO:TSSOP-24_4.4x7.8mm_P0.65mm", "C609791", XP, "XL9555", "U_EXP")
C(b, "100nF", "+3V3", G, "C_EXP")

# ---------------------------------------------------------------- 12 outputs
b = "7  Twelve 12 V outputs (low side, 2 A each, 5 A total)"
OUT = [("PUMP", "12V_PUMP", "PUMP_PWM"), ("LAMP 1", "12V_LAMP", "G_LAMP1"), ("LAMP 2", "12V_LAMP", "G_LAMP2"),
       ("LAMP 3", "12V_LAMP", "G_LAMP3"), ("LAMP 4", "12V_LAMP", "G_LAMP4"), ("FAN LAMP", "12V_FAN", "FANL_PWM"),
       ("FAN AIR", "12V_FAN", "FANF_PWM"), ("FAN MIX", "12V_FAN", "G_FANM"), ("HUMID", "12V_AUX", "G_HUM"),
       ("AUX 1", "12V_AUX", "G_AUX1"), ("AUX 2", "12V_AUX", "G_AUX2"), ("AUX 3", "12V_AUX", "G_AUX3")]
for i, (name, rail, gate) in enumerate(OUT, 1):
    TB(b, name, rail, f"OUT{i}", f"J_O{i}")
    FET(b, gate, f"OUT{i}", f"Q_O{i}")
    SS34(b, rail, f"OUT{i}", f"D_O{i}")
    # Pump gate is pulled up: roots keep getting water if the controller is blank or resetting.
    R(b, "10k", gate, "+3V3" if name == "PUMP" else G, f"RG_O{i}")
    R(b, "4.7k", rail, f"LED{i}", f"RL_O{i}")
    add(b, "D", "LED", "red", "LED", "C2286", {1: f"OUT{i}", 2: f"LED{i}"}, "KT-0603R", f"LD_O{i}")

# ---------------------------------------------------------------- field inputs
b = "8  Switch inputs (4), analogue inputs (2), 1-Wire, infrared"
for i in range(1, 5):
    TB(b, f"DI{i}" if i != 4 else "DI4 LEAK", f"DI{i}", G, f"J_DI{i}")
    R(b, "100k" if i == 4 else "4.7k", "+3V3", f"DI{i}", f"RU_DI{i}")
    R(b, "10k", f"DI{i}", f"DI{i}_IO", f"RS_DI{i}")
    C(b, "10nF", f"DI{i}_IO", G, f"C_DI{i}")
for i in (1, 2):
    TB(b, f"AI{i} 0-5V", f"AI{i}", G, f"J_AI{i}")
    R(b, "10k", f"AI{i}", f"AI{i}_IO", f"RS_AI{i}")
    R(b, "15k", f"AI{i}_IO", G, f"RD_AI{i}")
    C(b, "100nF", f"AI{i}_IO", G, f"C_AI{i}")
TB(b, "1-WIRE", "OW", G, "J_OW")
TB(b, "5V SENSORS", "5V_S", G, "J_5V")
R(b, "4.7k", "+3V3", "OW", "RU_OW"); R(b, "100", "OW", "OW_IO", "RS_OW")
esd(b, "OW", "OW", "+3V3", "U_ESD3")
TB(b, "IR LED", "5V_S", "IR_K", "J_IR")
R(b, "100", "IR_K", "IR_D", "R_IR1"); R(b, "100", "IR_K", "IR_D", "R_IR2")
FET(b, "IR_PWM", "IR_D", "Q_IR"); R(b, "10k", "IR_PWM", G, "RG_IR")

b = "9  RS-485 bus, I2C ports, expansion header"
add(b, "U", "SP3485", "SP3485EN", "SO8", "C8963",
    {1: "RS_RO", 2: "RS_DE", 3: "RS_DE", 4: "RS_DI", 5: G, 6: "RS_A", 7: "RS_B", 8: "+3V3"}, "SP3485EN-L/TR", "U_485")
C(b, "100nF", "+3V3", G, "C_485"); R(b, "10k", "+3V3", "RS_RO", "R_RO"); R(b, "10k", "RS_DE", G, "R_DE")
R(b, "4.7k", "+3V3", "RS_A", "R_BA"); R(b, "4.7k", "RS_B", G, "R_BB")
R(b, "120", "RS_A", "RS_T", "R_TERM")
add(b, "JP", "SolderJumper", "TERMINATE", "Jumper:SolderJumper-2_P1.3mm_Open_RoundedPad1.0x1.5mm", "", {1: "RS_T", 2: "RS_B"}, tag="JP_T")
TB(b, "RS485 12V", "12V_AUX", G, "J_485P"); TB(b, "RS485 A B", "RS_A", "RS_B", "J_485")
for i in (1, 2):
    add(b, "J", "Qwiic", "I2C (Qwiic)", "Connector_JST:JST_SH_SM04B-SRSS-TB_1x04-1MP_P1.00mm_Horizontal", "C160404",
        {1: G, 2: "3V3_S", 3: "SDA", 4: "SCL", "MP": G}, "SM04B-SRSS-TB(LF)(SN)", f"J_Q{i}")
esd(b, "SDA", "SCL", "+3V3", "U_ESD2")
add(b, "J", "Conn_2x4", "EXPANSION", "Connector_PinHeader_2.54mm:PinHeader_2x04_P2.54mm_Vertical", "",
    {1: "12V_AUX", 2: "5V_S", 3: "3V3_S", 4: G, 5: "SDA", 6: "SCL", 7: "X0", 8: G}, tag="J_X", dnp=True)

# ---------------------------------------------------------------- front panel
b = "10  Front panel: colour display, knob, two buttons, buzzer"
add(b, "J", "TFT", "2.8in ILI9341 (MSP2806/2807)", "Connector_PinSocket_2.54mm:PinSocket_1x14_P2.54mm_Vertical", "C2905420",
    {1: "+5V", 2: G, 3: "TFT_CS", 4: "EN", 5: "TFT_DC", 6: "TFT_MOSI", 7: "TFT_SCK", 8: "TFT_BL",
     9: None, 10: None, 11: None, 12: None, 13: None, 14: None}, "KH-2.54FH-1X14P-H8.5", "J_TFT")
C10(b, "+5V", "C_TFT")
add(b, "SW", "Encoder", "EC11 with push", "Rotary_Encoder:RotaryEncoder_Alps_EC11E-Switch_Vertical_H20mm", "C255515",
    {"A": "ENC_A", "B": "ENC_B", "C": G, "S1": "ENC_SW", "S2": G, "MP": G}, "EC11E18244A5", "SW_ENC")
for n in ("ENC_A", "ENC_B", "ENC_SW"):
    R(b, "10k", "+3V3", n, "R_" + n); C(b, "10nF", n, G, "C_" + n)
for n in ("BTN_LIGHT", "BTN_BACK"):
    add(b, "SW", "Button", "LIGHTS" if n == "BTN_LIGHT" else "BACK", "Button_Switch_THT:SW_PUSH_6mm_H13mm", "C2837527",
        {1: n, 2: G}, "KH-6X6X17H-TJ", "SW_" + n)
    R(b, "10k", "+3V3", n, "R_" + n); C(b, "10nF", n, G, "C_" + n)
add(b, "BZ", "Buzzer", "5V active", "BUZ", "C96127", {1: "+5V", 2: "BUZ_K"}, "MLT-9650", "BZ1")
FET(b, "BUZ", "BUZ_K", "Q_BZ"); R(b, "10k", "BUZ", G, "RG_BZ"); SS34(b, "+5V", "BUZ_K", "D_BZ")

BY = {p["tag"]: p for p in parts if p["tag"]}
assert len(BY) == sum(bool(p["tag"]) for p in parts), "duplicate tag"

if __name__ == "__main__":
    from collections import Counter
    nets = Counter(n for p in parts for n in p["nets"].values() if n)
    print(len(parts), "parts", len(nets), "nets", len({p["lcsc"] for p in parts if p["lcsc"]}), "order lines")
    print("single-pin nets:", [n for n, c in nets.items() if c < 2])
