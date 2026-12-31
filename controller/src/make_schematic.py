"""Draw controller.kicad_sch (twelve pages side by side on one sheet) and the sff symbol library.

Parts, values and nets come from parts.py. This file only says where things go on the page; sheet.finish() stops the
build if a wire joins the wrong pins, a part is missing, or something is drawn on top of something else.
usage: python make_schematic.py <kicad symbols dir> <output dir>
"""
import re, sys, os
from sheet import *

SYMS, OUT = sys.argv[1], sys.argv[2]
for n, lib, src in (("R", "Device", "R"), ("C", "Device", "C"), ("C_Polarized", "Device", "C_Polarized"), ("L", "Device", "L"), ("D_Schottky", "Device", "D_Schottky"),
                    ("D", "Device", "D"), ("LED", "Device", "LED"), ("Polyfuse", "Device", "Polyfuse"), ("Fuse", "Device", "Fuse"), ("NMOS", "Transistor_FET", "Q_NMOS_GSD"),
                    ("Varistor", "Device", "Varistor"), ("NTC", "Device", "Thermistor_NTC"), ("GND", "power", "GND"), ("PWR_FLAG", "power", "PWR_FLAG")):
    std(SYMS, n, lib, src)

# ---------------------------------------------------------------- symbols: supply on top, ground below, inputs left, outputs right
custom("RelayNO", (-6, -4, 6, 4), [("1", "COIL", P, -4, -6, "t"), ("4", "COIL", P, -4, 6, "b"), ("2", "COM", P, 4, -6, "t"), ("3", "NO", P, 4, 6, "b")], names=False, art=[
    f"(rectangle (start {mm(-6)} {mm(1.6)}) (end {mm(-2)} {mm(-1.6)}) (stroke (width 0.254) (type default)) (fill (type background)))",
    line_art((-5, 1.6), (-3, -1.6)), line_art((-4, -4), (-4, -1.6)), line_art((-4, 4), (-4, 1.6)),
    line_art((4, -4), (4, -2.4)), line_art((4, 4), (4, 2)), line_art((4, 2), (1.6, -2)), line_art((-2, 0), (2.8, 0), w=.15, dash=True)])
custom("HLK20M12", (-9, -4, 9, 10), [("2", "L", P, -11, 0, "l"), ("1", "N", P, -11, 6, "l"), ("4", "+12V", WO, 11, 0, "r"), ("3", "0V", WO, 11, 6, "r")])
custom("PE", (-2, 0, 2, 3), [("1", "PE", P, 0, -2, "t")], names=False, numbers=False,
       art=[line_art((-2, 0), (2, 0)), line_art((-1.3, 1), (1.3, 1)), line_art((-.6, 2), (.6, 2))])
custom("TPS54331", (-10, -10, 10, 8), [("2", "VIN", W, -12, -6, "l"), ("3", "EN", I, -12, -2, "l"), ("4", "SS", P, -12, 2, "l"), ("6", "COMP", P, -12, 6, "l"),
       ("1", "BOOT", P, 12, -6, "r"), ("8", "PH", O, 12, 0, "r"), ("5", "VSENSE", I, 12, 6, "r"), ("7", "GND", W, 0, 10, "b")])
custom("AMS1117", (-7, -3, 7, 4), [("3", "VI", W, -9, 0, "l"), ("2", "VO", WO, 9, 0, "r"), ("1", "GND", W, 0, 6, "b")])
custom("HC595", (-9, -16, 9, 14), [("13", "~{OE}", I, -11, -10, "l"), ("14", "SER", I, -11, -6, "l"), ("11", "SRCLK", I, -11, -2, "l"), ("12", "RCLK", I, -11, 2, "l"), ("10", "~{SRCLR}", I, -11, 8, "l"),
       ("16", "VCC", W, 0, -18, "t"), ("8", "GND", W, 0, 16, "b")]
       + [(n, "Q" + q, O, 11, -12 + 3 * i, "r") for i, (n, q) in enumerate(zip("15 1 2 3 4 5 6 7".split(), "ABCDEFGH"))] + [("9", "QH'", O, 11, 12, "r")])
custom("SP3485", (-9, -8, 9, 8), [("6", "A", B, -11, -3, "l"), ("7", "B", B, -11, 3, "l"), ("1", "RO", O, 11, -5, "r"), ("4", "DI", I, 11, -1, "r"), ("2", "~{RE}", I, 11, 3, "r"), ("3", "DE", I, 11, 6, "r"),
       ("8", "VCC", W, 0, -10, "t"), ("5", "GND", W, 0, 10, "b")])
custom("SRV05", (-7, -4, 7, 4), [("1", "IO1", P, -3, -6, "t"), ("6", "IO4", P, 3, -6, "t"), ("3", "IO2", P, -3, 6, "b"), ("4", "IO3", P, 3, 6, "b"), ("5", "VP", P, -9, 0, "l"), ("2", "GND", P, 9, 0, "r")], names=False)
custom("SRV05_one", (-8, -3, 8, 3), [("1", "IO1", P, -6, -5, "t"), ("3", "IO2", P, -2, -5, "t"), ("4", "IO3", P, 2, -5, "t"), ("6", "IO4", P, 6, -5, "t"), ("5", "VP", P, -10, 0, "l"), ("2", "GND", P, 0, 5, "b")], names=False)
custom("IRRX", (-7, -5, 7, 5), [("3", "VS", W, 0, -7, "t"), ("2", "GND", W, 0, 7, "b"), ("1", "OUT", O, 9, 0, "r")])
custom("Buzzer", (-3, -3, 3, 3), [("1", "+", P, 0, -5, "t"), ("2", "-", P, 0, 5, "b")], names=False,
       art=[f"(circle (center 0 0) (radius {mm(3)}) (stroke (width 0.254) (type default)) (fill (type background)))", line_art((-.8, -1.2), (.8, -1.2)), line_art((0, -2), (0, -.4)), line_art((-.8, 1.4), (.8, 1.4))])


# ================================================================ 1  overview
start(1, "How it fits together", "Start here. Every box is one page. Arrows show the way power or signals go.")
def block(x, y, w, h, n, title, lines, hot=False):
    shape(x, y, x + w, y + h, RED if hot else INK, .3, False, (255, 60, 40, .07) if hot else (120, 160, 200, .10))
    note(x + 2, y + 3, title, 1.7, True, RED if hot else INK); note(x + w - 2 - width(f"page {n}", 1.3), y + h - 2, f"page {n}", 1.3, False, GREY)
    note(x + 2, y + (5.3 if "\n" in lines else 7), lines, 1.3, False, INK)
block(6, 20, 40, 17, 2, "Mains and 12 V", "Plug, fuses, surge\nprotection, 12 V supply", True)
block(6, 48, 40, 17, 5, "5 V and 3.3 V", "Made from 12 V,\nplus fused branches")
block(76, 48, 44, 32, 6, "ESP32-S3 module", "The computer. Plugs in,\nruns the firmware,\nhas the Wi-Fi")
block(150, 20, 44, 13, 3, "Lamps 1 to 4", "Four relays", True)
block(150, 36, 44, 13, 4, "Pump, humidifier, spare", "Three relays", True)
block(76, 20, 44, 17, 7, "Slow outputs", "One chip switches the relays.\nLamp cutout loop")
block(150, 52, 44, 13, 8, "Fans and dosing pumps", "Five 12 V outputs")
block(150, 68, 44, 13, 11, "Infrared and buzzer", "Air conditioner remote")
block(150, 84, 44, 13, 12, "Touch screen", "2.8 inch, plugs in")
block(6, 78, 40, 17, 9, "Level, leak, pH, EC", "Switches and\nanalogue probes")
block(6, 100, 40, 17, 10, "1-Wire, I2C, RS485", "Digital sensors\non a cable")
R_ = (190, 110, 0); S_ = (0, 90, 170)
arrow((26, 37), (26, 48), color=R_); note(27.5, 42.5, "12 V", 1.3, True, R_)
arrow((46, 57), (76, 57), color=R_); note(51, 55.4, "5 V, 3.3 V", 1.3, True, R_)
arrow((46, 25), (76, 25), color=R_); note(51, 23.4, "12 V", 1.3, True, R_)
arrow((98, 48), (98, 37), color=S_)
arrow((120, 26), (150, 26), color=S_); graphic((135, 26), (135, 40), color=S_, w=.35); arrow((135, 40), (150, 40), color=S_)
graphic((120, 58), (128, 58), (128, 44), color=S_, w=.35); arrow((128, 44), (150, 44), color=S_); note(129.5, 46, "pump", 1.3, False, S_)
arrow((128, 58), (150, 58), color=S_); graphic((120, 74), (150, 74), color=S_, w=.35); arrow((150, 74), (120, 74), color=S_); arrow((120, 74), (150, 74), color=S_)
graphic((135, 74), (135, 90), color=S_, w=.35); arrow((135, 90), (150, 90), color=S_)
arrow((46, 86), (62, 86), (62, 74), (76, 74), color=S_); graphic((46, 108), (62, 108), (62, 86), color=S_, w=.35)
note(76, 101, "How to read the pages", 1.7, True, INK)
note(76, 104, """Signals run from left to right. Supplies are at the top, ground (0 V) is the small triangle at the bottom.
Red wires and red areas are at 230 V. Everything else is 12 V or less.
A dot marks wires that are joined. An X marks a pin that is not used.
A bar with a name on top, such as +3V3, is a supply. All bars with the same name are connected.
A name on a wire continues at the same name elsewhere. Grey text says what it does and on which page it continues.
Green text explains why something is there. Names inside a plug are the ones printed on the board, where G is 0 V.
The small diamond on pages 5 and 11 is not a part. It only tells the checking software that a supply is live.""", 1.3, False, INK)

# ================================================================ 2  mains
start(2, "Mains inlet and 12 V supply", "")
mains_zone(6, 18, 116, 88)
connector("J_IN", "r", [("2", "L"), None, None, None, ("1", "N")], 10)
part("J_IN", 16, 48, sym="J_IN")
part("F_MAIN", 36, 48, 270); wire("J_IN.2", "F_MAIN.2"); label("M_L", (25, 48))
part("F_PSU", 76, 48, 90); wire("F_MAIN.1", "F_PSU.1")
part("MOV", 54, 54); wire((54, 48), "MOV.1"); wire("MOV.2", (54, 60)); wire("J_IN.1", (84, 60), (84, 54), (92, 54))
part("U_PSU", 103, 48)
wire("F_PSU.2", "U_PSU.2"); label("M_LPS", (84, 48))
wire((62, 48), (62, 32), (66, 32)); label("M_LF", (66, 32), "r", "live for all relays,")
wire((66, 60), (66, 76), (70, 76)); label("M_N", (70, 76), "r", "neutral for all outputs,")
part("C_BULK", 134, 51); wire("U_PSU.4", (134, 48), "C_BULK.1"); rail((126, 48), "+12V", 3)
wire("U_PSU.3", (120, 54), (120, 57)); gnd((120, 57)); gnd("C_BULK.2")
part("H_PE", 160, 58, fld=(4, 0, "left")); wire("H_PE.1", (160, 50), (152, 50), (152, 53)); gnd((152, 53))
note(27, 37, "Fuse for the whole unit"); note(70, 39, "Fuse for the supply")
note(56, 57.2, "Absorbs surges")
note(124, 30, "20 W supply module.\nIt isolates everything\nto its right from 230 V.")
note(144, 68, "The M3 screw next to this pad connects 0 V\nto protective earth. If 230 V ever reached\nthe low voltage side, the earth leakage\nswitch in the house would trip.")
note(6, 94, "Every net that starts with M_ is at mains voltage. The board keeps at least 8 mm between those and everything else.")


# ================================================================ 3, 4  relays
def relay(k, x, y, rail_, net, why=""):
    part(f"RL_K{k}", x + 26, y + 9); part(f"LD_K{k}", x + 26, y + 21, 90); wire(f"LD_K{k}.2", f"RL_K{k}.2")
    part(f"D_K{k}", x + 37, y + 18, 270, sym="D")
    part(f"K{k}", x + 54, y + 18, fld=(6.8, -1.4, "left"))
    part(f"Q_K{k}", x + 24, y + 36); part(f"RG_K{k}", x + 18, y + (33 if net == "PUMP" else 39), 180 if net == "PUMP" else 0, fld=(-1.9, -.9 + (1.2 if net != "PUMP" else -1.6), "right"))
    wire(f"RL_K{k}.1", (x + 26, y + 6), (x + 50, y + 6), f"K{k}.1"); wire((x + 37, y + 6), f"D_K{k}.1"); rail((x + 31, y + 6), rail_, 2)
    wire(f"LD_K{k}.1", f"Q_K{k}.3"); wire(f"K{k}.4", (x + 50, y + 28), (x + 26, y + 28)); wire(f"D_K{k}.2", (x + 37, y + 28)); label(f"COIL{k}", (x + 28, y + 28))
    label(f"KLED{k}", (x + 26, y + 15))
    gate = BY[f"Q_K{k}"]["nets"]["1"]
    wire((x + 2, y + 36), f"Q_K{k}.1"); label(gate, (x + 2, y + 36), "r")
    if net == "PUMP": rail(f"RG_K{k}.2", "+3V3", 1)
    else: gnd(f"RG_K{k}.2")
    gnd(f"Q_K{k}.2")
    wire(f"K{k}.2", (x + 58, y + 6), (x + 61, y + 6)); label("M_LF", (x + 61, y + 6), "r")

start(3, "Lamp relays 1 to 4", "All four lamp relays get their coil supply through the lamp cutout loop on page 7.")
for c, (k1, k2, j) in enumerate(((1, 2, "J_L12"), (3, 4, "J_L34"))):
    x = 2 + c * 98
    mains_zone(x + 55, 15, x + 96, 112)
    connector(j, "l", [("2", f"LAMP{k1}"), ("1", f"LAMP{k2}")], 10)
    for k, y in ((k1, 18), (k2, 64)):
        relay(k, x, y, "12V_LAMP", "LAMP")
        part(f"RT{k}", x + 68, y + 28, 270); wire(f"K{k}.3", (x + 58, y + 28), f"RT{k}.2"); label(f"M_R{k}", (x + 59, y + 28), "r")
    part(j, x + 89, 68, sym=j, fld=(-5, -5.4, "left"))
    wire(f"RT{k1}.1", (x + 80, 46), (x + 80, 68), f"{j}.2"); wire(f"RT{k2}.1", (x + 80, 92), (x + 80, 71), f"{j}.1")
    label(f"M_LAMP{k1}", (x + 72, 46), "r"); label(f"M_LAMP{k2}", (x + 72, 92), "r")
connector("J_LN", "l", [("2", "N"), ("1", "N")], 10)
mains_zone(130, 115, 170, 133, "")
part("J_LN", 160, 125, sym="J_LN", fld=(-5, -5.4, "left")); wire("J_LN.2", (150, 125), (150, 128), "J_LN.1"); wire((150, 125), (142, 125)); label("M_N", (142, 125), "l")
note(6, 117, "How one channel works: a high level from the shift register turns the transistor on. It pulls the relay coil to 0 V,\nthe relay closes and the red LED lights. The diode absorbs the voltage kick of the coil when it turns off.\nThe 10k resistor keeps the lamp off while nothing drives the transistor.\nThe thermistor (10D-9) limits the inrush of the LED bulbs, so the relay contacts do not weld.", 1.4)

start(4, "Pump, humidifier and spare relays", "")
def outlet(k, x, y, net, tag, name):
    mains_zone(x + 55, y - 3, x + 95, y + 38)
    relay(k, x, y, "+12V", net)
    connector(tag, "l", [("2", "L"), ("1", "N")], 8)
    part(tag, x + 87, y + 28, sym=tag, fld=(-4, -5.4, "left"))
    wire(f"K{k}.3", (x + 58, y + 28), f"{tag}.2"); label("M_" + net, (x + 63, y + 28))
    wire(f"{tag}.1", (x + 78, y + 31), (x + 78, y + 34), (x + 72, y + 34)); label("M_N", (x + 72, y + 34), "l")
outlet(5, 4, 20, "PUMP", "J_PU", ""); outlet(6, 102, 20, "HUMID", "J_HU", ""); outlet(7, 4, 76, "SPARE", "J_SP", "")
note(108, 84, """These work like the lamp channels on page 3, with one difference.

The pump transistor is pulled UP to 3.3 V, so the pump runs
whenever the unit has power, unless the firmware turns it off.
If the ESP32 is missing, blank or restarting, the roots still
get water.

These outputs have no thermistor and share the main fuse.""", 1.5)

# ================================================================ 5  low voltage
start(5, "5 V and 3.3 V supplies", "")
note(6, 17, "12 V to 5 V, switching converter", 2, True, INK)
part("U_BUCK", 62, 46, fld=(-10, -13.6, "left"))
for i, t in enumerate(("C_IN1", "C_IN2", "C_IN3")):
    part(t, 14 + 11 * i, 43); gnd(t + ".2")
wire((8, 40), "U_BUCK.2"); rail((8, 40), "+12V", 3)
part("C_SS", 40, 53, fld=(-1.9, -.9, "right")); wire("U_BUCK.4", "h", "C_SS.1"); gnd("C_SS.2"); label("SS", (44, 48))
wire("U_BUCK.6", (47, 52), (47, 64)); part("R_Z", 47, 67); part("C_Z", 47, 77); wire("R_Z.2", "C_Z.1"); part("C_P", 58, 67); wire((47, 62), (58, 62), "C_P.1"); gnd("C_Z.2"); gnd("C_P.2")
label("COMP", (49, 62)); label("COMP_Z", (47, 72))
gnd("U_BUCK.7")
part("C_BOOT", 82, 43); wire("U_BUCK.1", "C_BOOT.1"); label("BOOT", (75, 40)); wire("U_BUCK.8", (96, 46)); label("SW", (76, 46))
part("D_SW", 90, 49, 270); gnd("D_SW.2"); part("L_BUCK", 99, 46, 90)
wire("L_BUCK.2", (140, 46)); label("BUCK_OUT", (108, 46))
part("R_FB1", 107, 49); part("R_FB2", 107, 63); wire("R_FB1.2", "R_FB2.1"); gnd("R_FB2.2")
wire("U_BUCK.5", (78, 52), (78, 57), (107, 57)); label("FB", (80, 57))
part("C_O1", 119, 49); part("C_O2", 131, 49); gnd("C_O1.2"); gnd("C_O2.2")
part("D_OR1", 143, 46, 180); part("C_5V", 152, 49); gnd("C_5V.2"); wire("D_OR1.1", (164, 46)); rail((159, 46), "+5V", 3); flag((164, 46), "+5V")
note(114, 62, "5.4 V set by these two resistors:\n0.8 V x (1 + 27k / 4.7k)"); note(137, 34, "Stops USB power on the ESP32\nmodule from feeding back.\nIt drops 0.4 V, so 5 V is left.")
note(4, 63, "Soft start and\nloop stability parts,\nvalues follow the\ndata sheet. EN is left\nopen, so it is always on.")
note(6, 90, "5 V to 3.3 V, linear regulator", 2, True, INK)
part("U_LDO", 30, 106); wire((12, 106), "U_LDO.3"); rail((12, 106), "+5V", 3); gnd("U_LDO.1")
part("C_3V3", 46, 109); part("C_3V3b", 58, 109); part("R_PWR", 72, 109); part("D_PWR", 72, 118, 90); wire("R_PWR.2", "D_PWR.2")
wire("U_LDO.2", (72, 106)); rail((52, 106), "+3V3", 3); gnd("C_3V3.2"); gnd("C_3V3b.2"); gnd("D_PWR.1"); label("PWR_LED", (72, 114))
note(79, 118, "Lit when 3.3 V is present")
note(6, 126, "The ESP32 module makes its own 3.3 V. This one feeds the other chips and the sensors.")
note(118, 78, "Fused branches", 2, True, INK)
for i, (t, a, c, why) in enumerate((("F_FAN", "+12V", "12V_FAN", "fans, page 8|"), ("F_AUX", "+12V", "12V_AUX", "dosing pumps and RS485, pages 8 and 10|"), ("F_5VS", "+5V", "5V_S", "pH, EC and IR plugs, pages 9 and 11|"), ("F_3VS", "+3V3", "3V3_S", "1-Wire and I2C plugs, page 10|"))):
    y = 90 + 11 * i; part(t, 130, y, 90); wire((122, y), t + ".1"); rail((122, y), a, 2); wire(t + ".2", (137, y)); label(c, (137, y), "r", why)
note(118, 130, "Self-resetting fuses: a short in one cable leaves the rest running.")

# ================================================================ 6  module
start(6, "ESP32-S3 module", "The names on the module symbol are the ones printed on an ESP32-S3-DevKitC-1.")
N3 = "GND TX RX IO1 IO2 IO42 IO41 IO40 IO39 IO38 IO37 IO36 IO35 IO0 IO45 IO48 IO47 IO21 IO20 IO19 GND GND".split()
N1 = "3V3 3V3 RST IO4 IO5 IO6 IO7 IO15 IO16 IO17 IO18 IO8 IO3 IO46 IO9 IO10 IO11 IO12 IO13 IO14 5V GND".split()
connector("J_M1W", "r", [(i, n) for i, n in enumerate(N1, 1)], 10); connector("J_M1", "l", [(i, n) for i, n in enumerate(N1, 1)], 12); connector("J_M3", "r", [(i, n) for i, n in enumerate(N3, 1)], 12)
Y6 = 26
part("J_M1W", 11, Y6, sym="J_M1W"); part("J_M1", 90, Y6, sym="J_M1"); part("J_M3", 124, Y6, sym="J_M3")
WHY = dict(EN="reset, also resets the screen", SDA="I2C data", SCL="I2C clock", OW_IO="1-Wire temperature", IR_PWM="infrared out", IR_RX="infrared in", RS_RO="RS485 receive", RS_DI="RS485 send", LEVEL_IO="tank level switch",
           T_CS="touch select", LEAK_IO="leak sensor", SR_LATCH="slow outputs: update", TFT_DC="screen: data or command", TFT_CS="screen select", TFT_MOSI="screen data, slow outputs", TFT_SCK="screen clock, slow outputs",
           TFT_MISO="data from screen and touch", TFT_BL="screen backlight", AI1_IO="pH probe", AI2_IO="EC probe", FANM_PWM="mixing fan speed", FANA_PWM="air fan speed", FANL_PWM="lamp fan speed (spare)", PUMP_ON="water pump relay",
           CUT_IO="lamp cutout closed?", SR_OE="slow outputs: enable", BUZ="buzzer", RS_DE="RS485 direction")
for i in range(3, 21):
    net = BY["J_M1"]["nets"][str(i)]; wire(f"J_M1W.{i}", f"J_M1.{i}"); label(net, (22, Y6 + 3 * (i - 1)), "r", WHY[net])
yv = Y6 + 60
wire("J_M1W.21", "J_M1.21"); wire("J_M1W.22", (20, yv + 3), (20, yv + 6)); gnd((20, yv + 6)); wire("J_M1.22", (78, yv + 3), (78, yv + 6)); gnd((78, yv + 6))
part("C_MOD", 40, yv + 13); wire((40, yv), "C_MOD.1"); gnd("C_MOD.2"); wire((40, yv + 9), (52, yv + 9)); rail((52, yv + 9), "+5V", 3)
for i in list(range(4, 11)) + [16, 17, 18]:
    net = BY["J_M3"]["nets"][str(i)]; out_pin(f"J_M3.{i}", net, 5, WHY[net])
wire("J_M3.1", (139, Y6)); gnd((139, Y6))
wire("J_M3.21", (138, yv), (138, yv + 3)); wire("J_M3.22", (138, yv + 3), (138, yv + 6)); gnd((138, yv + 6))
shape(79.5, 19, 134.5, 93, (0, 90, 170), .3, True); note(107, 96, "outline of the module", 1.3, False, (0, 90, 170), center=True); note(107, 90.6, "USB plugs at this end", 1.3, False, (0, 90, 170), center=True)
note(6, 108, "Two rows on the left:\nmodules come in two widths.\nJ_WIDE is only for the wide one.".replace("J_WIDE", BY["J_M1W"]["ref"]))
for i, (t, net) in enumerate((("R_CS", "TFT_CS"), ("R_TCS", "T_CS"), ("R_SDA", "SDA"), ("R_SCL", "SCL"))):
    x = 100 + 18 * i; part(t, x, 113); wire(t + ".2", (x, 118), (x + 2, 118)); label(net, (x + 2, 118)); wire((x, 107), t + ".1")
wire((100, 107), (154, 107)); wire((100, 107), (100, 110)); rail((108, 107), "+3V3", 2)
note(100, 124, "Pull-up resistors: the screen and touch chips stay unselected during start-up,\nand the I2C bus needs its two lines held high when idle.")
note(144, 57, "Pins marked X are left free: some modules use them\nfor their memory, USB or start-up mode.")

# ================================================================ 7  slow outputs, cutout
start(7, "Slow outputs and lamp cutout", "")
note(6, 17, "Shift register: three wires in, eight outputs", 2, True, INK)
part("U_EXP", 78, 48, fld=(3.5, -20.9, "left"))
for n, net, why in (("14", "TFT_MOSI", "data,"), ("11", "TFT_SCK", "clock,"), ("12", "SR_LATCH", "update the outputs,")):
    x, y = pin("U_EXP." + n); wire((56, y), (x, y)); label(net, (56, y), "l", why)
wire((46, 38), "U_EXP.13"); label("SR_OE", (46, 38), "l", "low = outputs on,"); part("R_OE", 52, 35)
rail("R_OE.1", "+3V3", 1)
wire("U_EXP.10", (63, 56))
wire((63, 56), (63, 59), (54, 59), (54, 57)); rail((54, 57), "+3V3", 1)
gnd("U_EXP.8")
rail("U_EXP.16", "+3V3", 3); part("C_EXP", 64, 31, fld=(-1.9, -.9, "right")); wire((78, 28), (64, 28)); gnd("C_EXP.2")
GW = dict(G_LAMP1="lamp 1,", G_LAMP2="lamp 2,", G_LAMP3="lamp 3,", G_LAMP4="lamp 4,", G_HUM="humidifier,", G_SPARE="spare,", G_AUX1="dosing pump 1,", G_AUX2="dosing pump 2,")
for n in "15 1 2 3 4 5 6 7".split(): net = BY["U_EXP"]["nets"][n]; out_pin("U_EXP." + n, net, 4, GW[net])
note(134, 40, "At power-up and after every restart the\npull-up on SR_OE keeps all eight outputs\noff until the firmware enables them.\n\nThe data and clock wires are shared with\nthe screen, which saves ESP32 pins.")
graphic((4, 76), (196, 76), color=GREY)
note(6, 81, "Lamp cutout loop", 2, True, INK)
connector("J_CUT", "r", [("1", "OUT"), ("2", "BACK"), None, ("3", "G"), ("4", "G")], 14)
part("J_CUT", 18, 98, sym="J_CUT"); wire("J_CUT.1", (31, 98)); rail((31, 98), "+12V", 3)
part("F_CUT", 50, 101, 90); wire("J_CUT.2", "F_CUT.1"); label("CUT_RET", (36, 101)); wire("F_CUT.2", (76, 101)); label("12V_LAMP", (76, 101), "r", "coils of the lamp relays, page 3|")
wire("J_CUT.3", (29, 107), (29, 110)); wire("J_CUT.4", (29, 110), (29, 112)); gnd((29, 112))
part("R_CUT1", 64, 106); wire((64, 101), "R_CUT1.1"); part("R_CUT2", 64, 116); wire("R_CUT1.2", "R_CUT2.1"); gnd("R_CUT2.2"); wire((64, 111), (76, 111)); label("CUT_IO", (76, 111), "r", "tells the ESP32 the loop is closed,")
note(6, 125, "Bridge OUT and BACK with a normally closed thermostat, or with a wire link.\nWhile the loop is open, no lamp relay can close, whatever the firmware does.")
note(84, 116, "27k and 10k scale 12 V down to 3.2 V,\nwhich the ESP32 can read.")


# ================================================================ 8  12 V outputs
def low_side(i, x, y, name, rail_, why):
    part(f"Q_O{i}", x + 34, y + 14); part(f"RG_O{i}", x + 24, y + 17); part(f"D_O{i}", x + 36, y + 4, 270)
    wire((x + 18, y + 14), f"Q_O{i}.1"); label(BY[f"Q_O{i}"]["nets"]["1"], (x + 18, y + 14), "l"); gnd(f"RG_O{i}.2"); gnd(f"Q_O{i}.2"); wire(f"D_O{i}.2", f"Q_O{i}.3"); rail(f"D_O{i}.1", rail_, 1)
    note(x + 6, y + 9, why, 1.4, True, INK)
    return (x + 36, y + 8)
start(8, "Fans and dosing pumps", "")
connector("J_FAN", "l", [("1", "12V"), ("2", "LAMP-"), ("3", "AIR-"), ("4", "MIX-")], 14)
a, b, c = (low_side(i + 1, 0, 20 + 33 * i, n, "12V_FAN", w) for i, (n, w) in enumerate((("FANL", "Lamp fan (spare)"), ("FANA", "Air fan"), ("FANM", "Mixing fan"))))
part("J_FAN", 82, 55, sym="J_FAN"); wire("J_FAN.1", (70, 55)); rail((70, 55), "12V_FAN", 3)
wire(a, (58, a[1]), (58, 58), "J_FAN.2"); wire(b, "J_FAN.3"); wire(c, (58, c[1]), (58, 64), "J_FAN.4")
for q, n in ((a, "FANL_N"), (b, "FANA_N"), (c, "FANM_N")): label(n, (q[0] + 5, q[1]))
connector("J_AUX", "l", [("1", "12V"), ("3", "12V"), ("2", "1-"), ("4", "2-")], 14)
a, b = (low_side(i + 4, 100, 28 + 36 * i, n, "12V_AUX", w) for i, (n, w) in enumerate((("AUX1", "Dosing pump 1"), ("AUX2", "Dosing pump 2"))))
part("J_AUX", 184, 50, sym="J_AUX"); wire("J_AUX.1", (170, 50)); wire("J_AUX.3", (170, 53), (170, 50)); rail((170, 50), "12V_AUX", 3)
wire(a, (158, a[1]), (158, 56), "J_AUX.2"); wire(b, (158, b[1]), (158, 59), "J_AUX.4"); label("AUX1_N", (141, a[1])); label("AUX2_N", (141, b[1]))
note(104, 100, """Each load sits between +12 V and a transistor that connects it to 0 V.
The fans are dimmed by switching them very fast. The dosing pumps are
only turned on or off, through the shift register on page 7.

The diode next to each transistor absorbs the voltage kick of a motor.
The 10k resistor keeps the output off until something drives it.""", 1.5)

# ================================================================ 9  level, leak, pH, EC
start(9, "Level, leak, pH and EC sensors", "")
connector("J_LVL", "r", [("1", "LVL"), ("3", "LEAK"), ("2", "G"), ("4", "G")], 14)
part("J_LVL", 14, 46, sym="J_LVL")
def sense(sig, x0, y, v):
    part(f"RU_{sig}", x0 + 8, y - 5); rail(f"RU_{sig}.1", "+3V3", 1); wire(f"RU_{sig}.2", (x0 + 8, y)); part(f"RS_{sig}", x0 + 21, y, 90); part(f"C_{sig}", x0 + 30, y + 5); wire((x0 + 30, y), f"C_{sig}.1")
    wire(f"RS_{sig}.2", (x0 + 40, y)); gnd(f"C_{sig}.2"); label(f"{sig}_IO", (x0 + 40, y), "r"); label(sig, (x0 + 9, y))
wire("J_LVL.1", (28, 46), (28, 36), (54, 36)); sense("LEVEL", 36, 36, 0)
wire("J_LVL.3", (32, 49), (32, 66), (54, 66)); sense("LEAK", 36, 66, 0)
wire("J_LVL.2", (26, 52), (26, 55)); wire("J_LVL.4", (26, 55), (26, 58)); gnd((26, 58))
note(6, 18, "Switches", 2, True, INK)
note(6, 84, """Level: a float switch between LVL and G.
Leak: two bare wires, or a leak strip, between LEAK and G.
Each line is held at 3.3 V until the switch or the
water connects it to 0 V. The 10k resistor and the
capacitor filter noise from the cable.""", 1.5)
graphic((101, 14), (101, 130), color=GREY)
note(106, 18, "Analogue probe boards (DFRobot Gravity)", 2, True, INK)
for i, (n, y, full) in enumerate((("PH", 42, "pH"), ("EC", 80, "EC")), 1):
    connector(f"J_{n}", "r", [("2", "5V"), None, ("3", "S"), None, ("1", "G")], 14)
    part(f"J_{n}", 114, y - 6, sym=f"J_{n}"); wire(f"J_{n}.2", (127, y - 6)); rail((127, y - 6), "5V_S", 2); wire(f"J_{n}.1", (127, y + 6)); gnd((127, y + 6))
    part(f"RS_AI{i}", 140, y, 90); wire(f"J_{n}.3", f"RS_AI{i}.1"); label(f"AI{i}", (129, y)); part(f"RD_AI{i}", 150, y + 5); part(f"C_AI{i}", 160, y + 5)
    wire(f"RS_AI{i}.2", (170, y)); wire((150, y), f"RD_AI{i}.1"); wire((160, y), f"C_AI{i}.1"); gnd(f"RD_AI{i}.2"); gnd(f"C_AI{i}.2"); label(f"AI{i}_IO", (170, y), "r", full + " ")
note(106, 104, """The probe boards run on 5 V. 10k and 15k scale their
signal by 0.6, into the range the ESP32 can measure.""", 1.5)

# ================================================================ 10  buses
start(10, "1-Wire, I2C and RS485 sensors", "")
note(6, 17, "1-Wire: water temperature (DS18B20)", 2, True, INK)
connector("J_OW", "r", [("1", "3V3"), ("2", "DQ"), ("3", "G"), ("4", "G")], 14)
part("J_OW", 14, 32, sym="J_OW"); wire("J_OW.1", (27, 32)); rail((27, 32), "3V3_S", 2); wire("J_OW.3", (27, 38), (27, 41)); wire("J_OW.4", (27, 41), (27, 43)); gnd((27, 43))
wire("J_OW.2", (100, 35)); part("U_ESD1", 56, 42, sym="SRV05_one", fld=(9, .2, "left"))
for n in "1346": wire(f"U_ESD1.{n}", (pin(f"U_ESD1.{n}")[0], 35))
gnd("U_ESD1.2"); wire("U_ESD1.5", (43, 42), (43, 40)); rail((43, 40), "+3V3", 1)
part("RU_OW", 82, 30); rail("RU_OW.1", "+3V3", 1); wire("RU_OW.2", (82, 35)); part("RS_OW", 103, 35, 90); label("OW", (88, 35)); wire("RS_OW.2", (112, 35)); label("OW_IO", (112, 35), "r")
graphic((4, 52), (196, 52), color=GREY)
note(6, 57, "I2C: air temperature, humidity, CO2, light", 2, True, INK)
connector("J_I2C", "r", [("1", "3V3"), ("3", "SDA"), None, None, None, None, ("4", "SCL"), ("2", "G")], 14)
part("J_I2C", 14, 67, sym="J_I2C"); wire("J_I2C.1", (27, 67)); rail((27, 67), "3V3_S", 2); wire("J_I2C.2", (27, 88)); gnd((27, 88))
wire("J_I2C.3", (100, 70)); wire("J_I2C.4", (100, 85)); label("SDA", (100, 70), "r", "pull-up on page 6|"); label("SCL", (100, 85), "r", "pull-up on page 6|")
part("U_ESD2", 60, 77, fld=(8, 3, "left")); wire("U_ESD2.1", (57, 70)); wire("U_ESD2.6", (63, 70)); wire("U_ESD2.3", (57, 85)); wire("U_ESD2.4", (63, 85))
wire("U_ESD2.5", (47, 77)); rail((47, 77), "+3V3", 1); wire("U_ESD2.2", (72, 77)); gnd((72, 77))
note(132, 20, "The SRV05-4 chips catch static discharge\nthat comes in through a cable, before\nit reaches the ESP32.")
graphic((4, 92), (196, 92), color=GREY)
note(6, 97, "RS485: industrial sensors on long cables", 2, True, INK)
connector("J_RS1", "r", [("1", "12V"), ("3", "A"), None, ("4", "B"), ("2", "G")], 14)
part("J_RS1", 14, 109, sym="J_RS1"); wire("J_RS1.1", (27, 109)); rail((27, 109), "12V_AUX", 2); wire("J_RS1.2", (27, 121)); gnd((27, 121))
part("U_485", 92, 115, fld=(3, -11.6, "left")); wire("J_RS1.3", "U_485.6"); wire("J_RS1.4", "U_485.7"); label("RS_A", (62, 112)); label("RS_B", (62, 118))
part("R_BA", 48, 107); wire("R_BA.2", (48, 112)); rail("R_BA.1", "+3V3", 1); part("R_BB", 48, 124); wire((48, 118), "R_BB.1"); gnd("R_BB.2")
gnd("U_485.5"); part("C_485", 76, 104); wire("U_485.8", (92, 101), (76, 101)); rail((84, 101), "+3V3", 1); gnd("C_485.2")
part("R_RO", 114, 105); wire("U_485.1", (132, 110)); wire("R_RO.2", (114, 110)); rail("R_RO.1", "+3V3", 1); label("RS_RO", (132, 110), "r", "receive,")
wire("U_485.2", (108, 118), (108, 121)); wire("U_485.3", (132, 121)); label("RS_DE", (132, 121), "r", "send or listen,"); part("R_DE", 122, 124)
gnd("R_DE.2"); wire("U_485.4", (132, 114)); label("RS_DI", (132, 114), "r", "send,")
note(56, 124, f"{BY['R_BA']['ref']} and {BY['R_BB']['ref']} hold\nthe idle bus steady.")

# ================================================================ 11  infrared, buzzer
start(11, "Infrared and buzzer", "")
note(6, 17, "Infrared emitter: remote control for the air conditioner", 2, True, INK)
connector("J_IR", "l", [("1", "5V"), ("3", "5V"), ("2", "IR-"), ("4", "IR-")], 14)
part("Q_IR", 38, 50); part("RG_IR", 28, 53); wire((22, 50), "Q_IR.1"); label("IR_PWM", (22, 50), "l"); gnd("RG_IR.2"); gnd("Q_IR.2")
wire("Q_IR.3", (40, 39), (48, 39)); part("R_IR1", 54, 34, 270); part("R_IR2", 54, 44, 270)
wire("R_IR1.2", (48, 34), (48, 44), "R_IR2.2"); wire("R_IR1.1", (62, 34), (62, 44), "R_IR2.1"); label("IR_D", (41, 39))
part("J_IR", 86, 33, sym="J_IR"); wire("J_IR.1", (72, 33)); wire("J_IR.3", (72, 36), (72, 33)); rail((72, 33), "5V_S", 2)
wire((62, 39), "J_IR.2"); wire("J_IR.4", (75, 42), (75, 39)); label("IR_K", (64, 39))
note(6, 63, "Room for two LEDs. The two 100 ohm\nresistors side by side make 50 ohm\nand share the heat.")
graphic((101, 14), (101, 76), color=GREY)
note(106, 17, "Infrared receiver: learns codes from a remote", 2, True, INK)
part("U_IRR", 150, 50, fld=(2, -8.4, "left")); part("R_IRV", 124, 34, 90); part("C_IRV", 136, 39); wire((116, 34), "R_IRV.1"); rail((116, 34), "+3V3", 2)
wire("R_IRV.2", (150, 34), "U_IRR.3"); wire((136, 34), "C_IRV.1"); gnd("C_IRV.2"); gnd("U_IRR.2"); label("IR_VCC", (138, 34)); wire((150, 34), (156, 34)); flag((156, 34), "IR_VCC")
wire("U_IRR.1", (166, 50)); label("IR_RX", (166, 50), "r"); note(106, 63, "The resistor and capacitor keep supply\nnoise away from the receiver.")
graphic((4, 76), (196, 76), color=GREY)
note(6, 81, "Buzzer: alarms", 2, True, INK)
part("Q_BZ", 38, 116); part("RG_BZ", 28, 119); wire((22, 116), "Q_BZ.1"); label("BUZ", (22, 116), "l"); gnd("RG_BZ.2"); gnd("Q_BZ.2")
part("BZ1", 40, 99, fld=(4, -.9, "left")); wire("BZ1.2", "Q_BZ.3"); part("D_BZ", 58, 99, 270); wire("D_BZ.1", (58, 92), (40, 92), "BZ1.1"); rail((49, 92), "+5V", 2); wire("D_BZ.2", (58, 107), (40, 107)); label("BUZ_K", (42, 107))
note(76, 98, "The buzzer makes its own tone, so the firmware\nonly turns it on and off. The diode absorbs\nthe voltage kick of its coil.")

# ================================================================ 12  screen
start(12, "Touch screen", "The names on the plug symbol are the ones printed on a 2.8 inch MSP2807 module.")
TF = "VCC GND CS RESET DC MOSI SCK LED MISO T_CLK T_CS T_DIN T_DO T_IRQ".split()
connector("J_TFT", "l", [(i, n) for i, n in enumerate(TF, 1)] + [(i, "NC") for i in range(15, 23)], 16)
part("J_TFT", 130, 40, sym="J_TFT")
TW = dict(TFT_CS="screen select", EN="reset, together with the ESP32", TFT_DC="data or command", TFT_MOSI="data to screen", TFT_SCK="clock", TFT_BL="backlight", TFT_MISO="data from screen", T_CS="touch select")
TT = {10: "clock, touch", 12: "data to touch", 13: "data from touch"}
for i in range(3, 14):
    net = BY["J_TFT"]["nets"][str(i)]; x, y = pin(f"J_TFT.{i}"); wire((104, y), (x, y)); label(net, (104, y), "l", TT.get(i, TW[net]) + ",")
part("C_TFT", 96, 29); wire("C_TFT.1", (112, 26), (112, 40), "J_TFT.1"); rail((104, 26), "+5V", 2); gnd("C_TFT.2")
wire("J_TFT.2", (108, 43)); gnd((108, 43))
note(146, 44, "The screen plugs into the\nfirst 14 holes of the socket.\nThe other eight stay empty.\n\nThe screen and its touch chip\nshare the clock and data wires.\nThe two select wires say\nwhich one is being talked to.")

problems, crossings = finish()
for s in problems: print("PROBLEM", s)
print(len(problems), "problems,", crossings, "wire crossings")

HEAD = '\t(version 20241209)\n\t(generator "sff")\n\t(generator_version "9.0")\n'
used = sorted(set(re.findall(r'\(lib_id "sff:([^"]+)"', "\n".join(out))))
os.makedirs(OUT, exist_ok=True)
open(f"{OUT}/sff.kicad_sym", "w").write("(kicad_symbol_lib\n" + HEAD + "\n".join(defs[n] for n in used) + "\n)\n")
embedded = "\n".join(re.sub(r'^\t\(symbol "%s"' % re.escape(n), f'\t(symbol "sff:{n}"', defs[n]) for n in used)
W_, H_ = 2 * MARGIN + COLS * PW + (COLS - 1) * GAP, 2 * MARGIN + 3 * PH + 2 * GAP + 34
open(f"{OUT}/controller.kicad_sch", "w").write(
    "(kicad_sch\n" + HEAD + f'\t(uuid "{ROOT}")\n\t(paper "User" {mm(W_)} {mm(H_)})\n\t(title_block (title "Strawberry grow controller") (date "2026-12-31") (rev "3") '
    '(comment 1 "Generated by controller/src/make_schematic.py from parts.py"))\n\t(lib_symbols\n' + embedded + "\n\t)\n" + "\n".join(out)
    + '\n\t(sheet_instances (path "/" (page "1")))\n\t(embedded_fonts no)\n)\n')
open(f"{OUT}/sym-lib-table", "w").write('(sym_lib_table\n  (version 7)\n  (lib (name "sff")(type "KiCad")(uri "${KIPRJMOD}/sff.kicad_sym")(options "")(descr ""))\n)\n')
open(f"{OUT}/fp-lib-table", "w").write('(fp_lib_table\n  (version 7)\n  (lib (name "sff")(type "KiCad")(uri "${KIPRJMOD}/sff.pretty")(options "")(descr ""))\n)\n')
sys.exit(bool(problems))
