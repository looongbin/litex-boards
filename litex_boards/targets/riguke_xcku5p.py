#!/usr/bin/env python3

#
# This file is part of LiteX-Boards.
#
# Copyright (c) 2020 Florent Kermarrec <florent@enjoy-digital.fr>
# Copyright (c) 2022 Sylvain Munaut <tnt@246tNt.com>
# SPDX-License-Identifier: BSD-2-Clause

import os

from migen import *

from litex.gen import *

from litex_boards.platforms import riguke_xcku5p

from litex.soc.integration.soc_core import *
from litex.soc.integration.builder import *

from litex.soc.cores.clock import *
from litex.soc.cores.led import LedChaser
# from litex.soc.cores.xadc import ZynqUSPSystemMonitor

from litedram.modules import MT40A512M16
from litedram.phy import usddrphy

from liteeth.phy.usrgmii import LiteEthPHYRGMII
from liteeth.phy.usp_gty_1000basex import USP_GTY_1000BASEX

from litepcie.phy.usppciephy import USPPCIEPHY
from litepcie.software import generate_litepcie_software

# CRG ----------------------------------------------------------------------------------------------

class CRG(LiteXModule):
    def __init__(self, platform, sys_clk_freq):
        self.rst       = Signal()
        self.cd_sys    = ClockDomain()
        self.cd_sys4x  = ClockDomain()
        self.cd_pll4x  = ClockDomain()
        self.cd_eth    = ClockDomain()
        self.cd_idelay = ClockDomain()

        self.pll = pll = USPMMCM(speedgrade=-1)
        self.comb += pll.reset.eq(self.rst)
        pll.register_clkin(platform.request("clk"), 200e6)

        # DDR4 SDRAM -------------------------------------------------------------------------------
        pll.create_clkout(self.cd_pll4x, sys_clk_freq*4, buf=None, with_reset=False)
        pll.create_clkout(self.cd_idelay, 400e6)
        pll.create_clkout(self.cd_eth, 200e6, margin=0)
        platform.add_false_path_constraints(self.cd_sys.clk, pll.clkin) # Ignore sys_clk to pll.clkin path created by SoC's rst.

        self.specials += [
            Instance("BUFGCE_DIV",
                p_BUFGCE_DIVIDE=4,
                i_CE=1, i_I=self.cd_pll4x.clk, o_O=self.cd_sys.clk),
            Instance("BUFGCE",
                i_CE=1, i_I=self.cd_pll4x.clk, o_O=self.cd_sys4x.clk),
        ]

        self.idelayctrl = USPIDELAYCTRL(cd_ref=self.cd_idelay, cd_sys=self.cd_sys)

# BaseSoC -----------------------------------------------------------------------------------------

class BaseSoC(SoCCore):
    def __init__(self, sys_clk_freq=100e6,
        with_ethernet   = False,
        with_sdcard     = False,
        with_spi_sdcard = False,
        with_pcie       = False,
        with_led_chaser = True,
        **kwargs):

        platform = riguke_xcku5p.Platform()

        # CRG --------------------------------------------------------------------------------------
        self.crg = CRG(platform, sys_clk_freq)

        # SoCCore ----------------------------------------------------------------------------------
        # kwargs["with_jtagbone"] = True

        SoCCore.__init__(self, platform, sys_clk_freq, ident="LiteX SoC on XCKU5P", **kwargs)

        # DDR4 SDRAM -------------------------------------------------------------------------------

        self.ddrphy = usddrphy.USPDDRPHY(
            pads             = platform.request("ddram"),
            memtype          = "DDR4",
            sys_clk_freq     = sys_clk_freq,
            iodelay_clk_freq = 400e6)
        self.add_sdram("sdram",
            phy           = self.ddrphy,
            module        = MT40A512M16(sys_clk_freq, "1:4"),# maybe 8
            size          = 0x80000000,
            l2_cache_size = kwargs.get("l2_size", 8192)
        )

        # Ethernet ---------------------------------------------------------------------------------
        if with_ethernet:
            # RGMII Ethernet PHY -------------------------------------------------------------------
            # self.ethphy = LiteEthPHYRGMII(
            #     clock_pads = self.platform.request("eth_clocks"),
            #     pads       = self.platform.request("eth"),
            #     usp        = True,
            #     tx_delay   = 0,
            #     rx_delay   = 0)
            # self.add_ethernet(phy=self.ethphy)

            # RGMII Ethernet PHY -------------------------------------------------------------------
            self.ethphy = USP_GTY_1000BASEX(
                self.crg.cd_eth.clk,
                data_pads    = self.platform.request("qsfp28_sfp", 0),
                sys_clk_freq = self.clk_freq,
                refclk_from_fabric = True)
            self.add_ethernet(phy=self.ethphy,
                              dynamic_ip=True)

            resetl = platform.request("qsfp28_resetl", 0)
            lpmode = platform.request("qsfp28_lpmode", 0)

            reset_cycles = int(sys_clk_freq * 10e-3)  # 1ms as tested with multiple SFP modules
            reset_count = Signal(max=reset_cycles+1, reset=reset_cycles)
            self.sync += [
                If(ResetSignal("sys"),
                    reset_count.eq(reset_cycles)
                ).Elif(reset_count != 0,
                    reset_count.eq(reset_count - 1)
                )
            ]

            self.comb += resetl.eq(~(ResetSignal("sys") | (reset_count != 0)))
            self.comb += lpmode.eq(0)

        # SDCARD -------------------------------------------------------------------------------------
        if with_sdcard:
            self.add_sdcard(software_debug=False)
        if with_spi_sdcard:
            self.add_spi_sdcard()

        # PCIE -------------------------------------------------------------------------------------
        if with_pcie:
            self.pcie_phy = USPPCIEPHY(platform, platform.request("pcie_x4"),
                data_width = 128,
                bar0_size  = 0x20000
                )

            user_config = {
                "EN_GT_SELECTION": True,
                "SELECT_QUAD": "GTY_Quad_224",
                # "PCIe_Blk_Locn": "X0Y0"
            }
            self.pcie_phy.update_config(user_config)
            self.add_pcie(phy=self.pcie_phy, ndmas=1)

        # Leds -------------------------------------------------------------------------------------
        if with_led_chaser:
            self.leds = LedChaser(
                pads         = platform.request_all("user_led"),
                sys_clk_freq = sys_clk_freq)


# Build --------------------------------------------------------------------------------------------

def main():
    from litex.build.parser import LiteXArgumentParser
    parser = LiteXArgumentParser(platform=riguke_xcku5p.Platform, description="LiteX SoC on XCKU5P.")
    parser.add_target_argument("--sys-clk-freq",   default=100e6, type=float, help="System clock frequency.")
    parser.add_argument("--with-ethernet",         action="store_true",      help="Enable Ethernet support.")
    sdopts = parser.target_group.add_mutually_exclusive_group()
    sdopts.add_argument("--with-spi-sdcard",       action="store_true", help="Enable SPI-mode SDCard support.")
    sdopts.add_argument("--with-sdcard",           action="store_true", help="Enable SDCard support.")
    parser.add_target_argument("--with-pcie",       action="store_true",       help="Enable PCIe support.")
    parser.add_target_argument("--driver",          action="store_true",       help="Generate PCIe driver.")
    args = parser.parse_args()

    soc = BaseSoC(
        sys_clk_freq    = args.sys_clk_freq,
        with_ethernet   = args.with_ethernet,
        with_sdcard     = args.with_sdcard,
        with_spi_sdcard = args.with_spi_sdcard,
        with_pcie       = args.with_pcie,
        **parser.soc_argdict
    )

    builder  = Builder(soc, **parser.builder_argdict)
    if args.build:
        builder.build(**parser.toolchain_argdict)

    if args.driver:
        generate_litepcie_software(soc, os.path.join(builder.output_dir, "driver"))

    if args.load:
        prog = soc.platform.create_programmer()
        prog.load_bitstream(builder.get_bitstream_filename(mode="sram"))

if __name__ == "__main__":
    main()
