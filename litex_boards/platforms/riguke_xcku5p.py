from litex.build.generic_platform import *
from litex.build.xilinx import XilinxUSPPlatform, VivadoProgrammer
from litex.build.openfpgaloader import OpenFPGALoader

# IOs ----------------------------------------------------------------------------------------------

_io = [
    # Clk / Rst.
    ("clk", 0,
        Subsignal("p", Pins("T24"), IOStandard("DIFF_SSTL12")),
        Subsignal("n", Pins("U24"), IOStandard("DIFF_SSTL12")),
    ),

    # Button
    ("key", 0, Pins("K9"), IOStandard("LVCMOS33")),
    ("key", 1, Pins("K10"), IOStandard("LVCMOS33")),
    ("key", 2, Pins("J10"), IOStandard("LVCMOS33")),
    ("key", 3, Pins("J11"), IOStandard("LVCMOS33")),

    # Leds.
    ("user_led", 0, Pins("H9"), IOStandard("LVCMOS33")),
    ("user_led", 1, Pins("J9"), IOStandard("LVCMOS33")),
    ("user_led", 2, Pins("G11"), IOStandard("LVCMOS33")),
    ("user_led", 3, Pins("H11"), IOStandard("LVCMOS33")),

    ("serial", 0,
        Subsignal("rx", Pins("AD13"), IOStandard("LVCMOS33")),
        Subsignal("tx", Pins("AC14"), IOStandard("LVCMOS33")),
    ),

    # DDR4 SDRAM
    ("ddram", 0,
        Subsignal("a",       Pins(
            "Y22 Y25 W23 V26 R26 U26 R21",
            "W25 R20 Y26 R25 V23 AA24 W26"),
            IOStandard("SSTL12_DCI")),
        Subsignal("act_n", Pins("P24"), IOStandard("SSTL12_DCI")),
        Subsignal("ba",    Pins("P21 P26"), IOStandard("SSTL12_DCI")),
        Subsignal("bg",    Pins("R22"), IOStandard("SSTL12_DCI")),
        Subsignal("ras_n", Pins("T25"), IOStandard("SSTL12_DCI")), # A16
        Subsignal("cas_n", Pins("AA25"), IOStandard("SSTL12_DCI")), # A15
        Subsignal("we_n",  Pins("P23"), IOStandard("SSTL12_DCI")), # A14
        Subsignal("cke",   Pins("P20"), IOStandard("SSTL12_DCI")),
        Subsignal("clk_n", Pins("W24"), IOStandard("DIFF_POD12")),
        Subsignal("clk_p", Pins("V24"), IOStandard("DIFF_POD12")),
        Subsignal("cs_n",  Pins("P25"), IOStandard("SSTL12_DCI")),
        Subsignal("dm",    Pins("AE25 AE22 AD20 Y20"),
            IOStandard("POD12_DCI")),
        Subsignal("dq", Pins(
            "AF24 AF25 AD24 AB26 AC24 AB25 AD25 AB24",
            "AC21 AD23 AD21 AC22 AB21 AE23 AE21 AC23",
            "AE16 AD19 AD16 AF17 AC19 AF19 AF18 AE17",
            "AA20 AA18 AA19 Y18 AB20 Y17 AB19 AA17"),
            IOStandard("POD12_DCI")),
        Subsignal("dqs_n", Pins("AD26 AB22 AD18 AC17"),
            IOStandard("DIFF_POD12_DCI")),
        Subsignal("dqs_p", Pins("AC26 AA22 AC18 AB17"),
            IOStandard("DIFF_POD12_DCI")),
        Subsignal("odt",     Pins("R23"), IOStandard("SSTL12_DCI")),
        Subsignal("reset_n", Pins("P19"), IOStandard("LVCMOS12"))),

    # SDCard
    ("spisdcard", 0,
        Subsignal("clk",  Pins("Y15")),
        Subsignal("mosi", Pins("AA15")),
        Subsignal("cs_n", Pins("AB15")),
        Subsignal("miso", Pins("AB14")),
        IOStandard("LVCMOS33"),
    ),

    ("sdcard", 0,
        Subsignal("clk", Pins("Y15")),
        Subsignal("cmd", Pins("AA15")),
        Subsignal("det", Pins("Y16")),
        Subsignal("data", Pins("AB14 AA14 AB16 AB15")),
        IOStandard("LVCMOS33"),
    ),

    # RGMII Clock
    ("eth_clocks", 0,
        Subsignal("tx", Pins("M25")),
        Subsignal("rx", Pins("K22")),
        IOStandard("LVCMOS18")
    ),

    # RGMII Ethernet
    ("eth", 0,
        Subsignal("mdio",  Pins("M19")),
        Subsignal("mdc",   Pins("L19")),
        Subsignal("rx_ctl",  Pins("K23")),
        Subsignal("rx_data", Pins("L24 L25 K25 K26")),
        Subsignal("tx_ctl",  Pins("M26")),
        Subsignal("tx_data", Pins("L23 L22 L20 K20")),
        Misc("SLEW=FAST"),
        IOStandard("LVCMOS18"),
    ),

    # QSFP28 Clock
    ("qsfp28_clocks", 0,
        Subsignal("p", Pins("V7")),
        Subsignal("n", Pins("V6"))
    ),

    # QSFP28
    ("qsfp28", 0,
        Subsignal("sda", Pins("AE13")),
        Subsignal("scl", Pins("AE15")),

        Subsignal("clk_n", Pins("K10")),
        Subsignal("clk_p", Pins("K11")),

        Subsignal("txp", Pins("AA5 W5 U5 R5")),
        Subsignal("txn", Pins("AA4 W4 U4 R4")),
        Subsignal("rxp", Pins("Y2 V2 T2 P2")),
        Subsignal("rxn", Pins("Y1 V1 T1 P1")),

        Subsignal("modsell", Pins("W13")),
        Subsignal("resetl", Pins("W12")),
        Subsignal("modprsl", Pins("AA13")),
        Subsignal("intl", Pins("Y13")),
        Subsignal("lpmode", Pins("W14")),
    ),
    ("qsfp28_resetl", 0, Pins("W12"), IOStandard("LVCMOS33"), Misc("PULLUP TRUE")),
    ("qsfp28_lpmode", 0, Pins("W14"), IOStandard("LVCMOS33"), Misc("PULLUP TRUE")),

    # Individual SFP breakouts
    ("qsfp28_sfp", 0,
        Subsignal("txp", Pins("AA5")),
        Subsignal("txn", Pins("AA4")),
        Subsignal("rxp", Pins("Y2")),
        Subsignal("rxn", Pins("Y1")),
    ),
    ("qsfp28_sfp", 1,
        Subsignal("txp", Pins("W5")),
        Subsignal("txn", Pins("W4")),
        Subsignal("rxp", Pins("V2")),
        Subsignal("rxn", Pins("V1")),
    ),
    ("qsfp28_sfp", 2,
        Subsignal("txp", Pins("U5")),
        Subsignal("txn", Pins("U4")),
        Subsignal("rxp", Pins("T2")),
        Subsignal("rxn", Pins("T1")),
    ),
    ("qsfp28_sfp", 3,
        Subsignal("txp", Pins("R5")),
        Subsignal("txn", Pins("R4")),
        Subsignal("rxp", Pins("P2")),
        Subsignal("rxn", Pins("P1")),
    ),

    ("pcie_x4", 0,
        Subsignal("rst_n", Pins("T19"), IOStandard("LVCMOS12")),
        Subsignal("clk_p", Pins("AB7")),
        Subsignal("clk_n", Pins("AB6")),
        Subsignal("rx_p",  Pins("AB2 AD2 AE4 AF2")),
        Subsignal("rx_n",  Pins("AB1 AD1 AE3 AF1")),
        Subsignal("tx_p",  Pins("AC5 AD7 AE9 AF7")),
        Subsignal("tx_n",  Pins("AC4 AD6 AE8 AF6"))
    ),
]

# Connectors ---------------------------------------------------------------------------------------

_connectors = [
    ("HPC", {
        "CLK0_N"        : "H24",
        "CLK0_P"        : "H23",
        "CLK1_N"        : "B20",
        "CLK1_P"        : "B19",
        "LA00_CC_N"     : "G25",
        "LA00_CC_P"     : "G24",
        "LA01_CC_N"     : "J24",
        "LA01_CC_P"     : "J23",
        "LA02_N"        : "H22",
        "LA02_P"        : "H21",
        "LA03_N"        : "J20",
        "LA03_P"        : "J19",
        "LA04_N"        : "G26",
        "LA04_P"        : "H26",
        "LA05_N"        : "F25",
        "LA05_P"        : "F24",
        "LA06_N"        : "G21",
        "LA06_P"        : "G20",
        "LA07_N"        : "D25",
        "LA07_P"        : "D24",
        "LA08_N"        : "C26",
        "LA08_P"        : "D26",
        "LA09_N"        : "E26",
        "LA09_P"        : "E25",
        "LA10_N"        : "B26",
        "LA10_P"        : "B25",
        "LA11_N"        : "A25",
        "LA11_P"        : "A24",
        "LA12_N"        : "C24",
        "LA12_P"        : "D23",
        "LA13_N"        : "E23",
        "LA13_P"        : "F23",
        "LA14_N"        : "B24",
        "LA14_P"        : "C23",
        "LA15_N"        : "H19",
        "LA15_P"        : "H18",
        "LA16_N"        : "D21",
        "LA16_P"        : "E21",
        "LA17_CC_N"     : "C19",
        "LA17_CC_P"     : "C18",
        "LA18_CC_N"     : "D20",
        "LA18_CC_P"     : "D19",
        "LA19_N"        : "A23",
        "LA19_P"        : "A22",
        "LA20_N"        : "E20",
        "LA20_P"        : "F20",
        "LA21_N"        : "B21",
        "LA21_P"        : "C21",
        "LA22_N"        : "G16",
        "LA22_P"        : "H16",
        "LA23_N"        : "B22",
        "LA23_P"        : "C22",
        "LA24_N"        : "A18",
        "LA24_P"        : "A17",
        "LA25_N"        : "D18",
        "LA25_P"        : "E18",
        "LA26_N"        : "A20",
        "LA26_P"        : "A19",
        "LA27_N"        : "F19",
        "LA27_P"        : "F18",
        "LA28_N"        : "B17",
        "LA28_P"        : "C17",
        "LA29_N"        : "E17",
        "LA29_P"        : "E16",
        "LA30_N"        : "C16",
        "LA30_P"        : "D16",
        "LA31_N"        : "F15",
        "LA31_P"        : "G15",
        "LA32_N"        : "A15",
        "LA32_P"        : "B15",
        "LA33_N"        : "D15",
        "LA33_P"        : "E15",
        "DP0_C2M_N"     : "N4",
        "DP0_C2M_P"     : "N5",
        "DP0_M2C_N"     : "M1",
        "DP0_M2C_P"     : "M2",
        "DP1_C2M_N"     : "L4",
        "DP1_C2M_P"     : "L5",
        "DP1_M2C_N"     : "K1",
        "DP1_M2C_P"     : "K2",
        "DP2_C2M_N"     : "J4",
        "DP2_C2M_P"     : "J5",
        "DP2_M2C_N"     : "H1",
        "DP2_M2C_P"     : "H2",
        "DP3_C2M_N"     : "G4",
        "DP3_C2M_P"     : "G5",
        "DP3_M2C_N"     : "F1",
        "DP3_M2C_P"     : "F2",
        "DP4_C2M_N"     : "F6",
        "DP4_C2M_P"     : "F7",
        "DP4_M2C_N"     : "D1",
        "DP4_M2C_P"     : "D2",
        "DP5_C2M_N"     : "E4",
        "DP5_C2M_P"     : "E5",
        "DP5_M2C_N"     : "C3",
        "DP5_M2C_P"     : "C4",
        "DP6_C2M_N"     : "D6",
        "DP6_C2M_P"     : "D7",
        "DP6_M2C_N"     : "B1",
        "DP6_M2C_P"     : "B2",
        "DP7_C2M_N"     : "B6",
        "DP7_C2M_P"     : "B7",
        "DP7_M2C_N"     : "A3",
        "DP7_M2C_P"     : "A4",
        "GBTCLK0_M2C_N" : "P6",
        "GBTCLK0_M2C_P" : "P7",
        "GBTCLK1_M2C_N" : "K6",
        "GBTCLK1_M2C_P" : "K7",
        "SCL"           : "F10",
        "SDA"           : "F9",
        "PWRGD"         : "G10",
    }),

    ("GPIO", {
         3: "D10",  4: "D11",
         5: "E10",  6: "E11",
         7: "B11",  8: "C11",
         9: "C9",  10: "D9",
        11: "A9",  12: "B9",
        13: "A10", 14: "B10",
        15: "A12", 16: "A13",
        17: "A14", 18: "B14",
        19: "C13", 20: "C14",
        21: "B12", 22: "C12",
        23: "D13", 24: "D14",
        25: "E12", 26: "E13",
        27: "F13", 28: "F14",
        29: "F12", 30: "G12",
        31: "G14", 32: "H14",
        33: "J14", 34: "J15",
        35: "H13", 36: "J13",
    }),
]

# Platform -----------------------------------------------------------------------------------------

class Platform(XilinxUSPPlatform):
    default_clk_name   = "clk"
    default_clk_period = 1e9/200e6

    def __init__(self, toolchain="vivado"):
        XilinxUSPPlatform.__init__(self, "xcku5p-ffvb676-2-i", _io,  _connectors, toolchain=toolchain)

        # Configure SPI Flash
        self.toolchain.bitstream_commands = [
            "set_property CFGBVS GND [current_design]",
            "set_property BITSTREAM.GENERAL.COMPRESS TRUE [current_design]",
            "set_property BITSTREAM.CONFIG.CONFIGRATE 85.0 [current_design]",
            "set_property CONFIG_VOLTAGE 1.8 [current_design]",
            "set_property BITSTREAM.CONFIG.SPI_BUSWIDTH 4 [current_design]",
            "set_property BITSTREAM.CONFIG.SPI_FALL_EDGE Yes [current_design]",
            # for RGMII
            "set_property UNAVAILABLE_DURING_CALIBRATION TRUE [get_ports eth_tx_data[1]]"
        ]

    def create_programmer(self, name='vivado'):
        if name == 'vivado':
            return VivadoProgrammer(flash_part="mx25u51245gxxj-spi-x1_x2_x4")
        else:
            return OpenFPGALoader("")

    def do_finalize(self, fragment):
        XilinxUSPPlatform.do_finalize(self, fragment)
        self.add_period_constraint(self.lookup_request("clk", loose=True), 1e9/200e6)
        self.add_period_constraint(self.lookup_request("eth_clocks:rx", loose=True), 1e9/125e6)
        self.add_period_constraint(self.lookup_request("eth_clocks:tx", loose=True), 1e9/125e6)
