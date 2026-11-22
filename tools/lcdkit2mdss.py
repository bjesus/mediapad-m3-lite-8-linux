#!/usr/bin/env python3
"""
Convert Huawei "lcdkit" panel device-tree nodes (hw,lcdkit-*) into the
Qualcomm MDSS DSI panel format (qcom,mdss-dsi-*) understood by
linux-mdss-dsi-panel-driver-generator.

Usage: lcdkit2mdss.py <input.dts with lcdkit nodes> <output.dts>
The output is a self-contained dts with a fake "mdp" node; compile it with
`dtc -O dtb -o panels.dtb output.dts` and feed the dtb to lmdpdg.py.
"""
import re
import sys

# Direct 1:1 renames: hw,lcdkit-<old> -> qcom,mdss-dsi-<new>
RENAME = {
    "panel-name": "panel-name",
    "panel-xres": "panel-width",
    "panel-yres": "panel-height",
    "panel-framerate": "panel-framerate",
    "dsi-bpp": "bpp",
    "panel-on-command": "on-command",
    "panel-on-command-state": "on-command-state",
    "panel-off-command": "off-command",
    "panel-off-command-state": "off-command-state",
    "traffic-mode": "traffic-mode",
    "lane-map": "lane-map",
    "lane-0-state": "lane-0-state",
    "lane-1-state": "lane-1-state",
    "lane-2-state": "lane-2-state",
    "lane-3-state": "lane-3-state",
    "h-back-porch": "h-back-porch",
    "h-front-porch": "h-front-porch",
    "h-pulse-width": "h-pulse-width",
    "v-back-porch": "v-back-porch",
    "v-front-porch": "v-front-porch",
    "v-pulse-width": "v-pulse-width",
    "h-sync-pulse": "h-sync-pulse",
    "h-sync-skew": "h-sync-skew",
    "bllp-power-mode": "bllp-power-mode",
    "bllp-eof-power-mode": "bllp-eof-power-mode",
    "force-clock-lane-hs": "force-clock-lane-hs",
    "tx-eot-append": "tx-eot-append",
    "lp11-init": "lp11-init",
    "t-clk-pre": "t-clk-pre",
    "t-clk-post": "t-clk-post",
    "panel-timings": "panel-timings",
    "bl-max-level": "bl-max-level",
}

# Physical dimensions use a different prefix
PHYS = {
    "panel-width": "qcom,mdss-pan-physical-width-dimension",
    "panel-height": "qcom,mdss-pan-physical-height-dimension",
}


def convert_node(name: str, body: str) -> str:
    props = {}
    for m in re.finditer(r'^\s*hw,lcdkit-([\w-]+)(?:\s*=\s*(.*?))?;\s*$', body, re.M | re.S):
        props[m.group(1)] = m.group(2)  # None for boolean props

    out = []
    # The physical size uses the key "panel-width/height" in lcdkit, which clashes
    # with the pixel size naming in MDSS, so handle it first.
    for k, qname in PHYS.items():
        if k in props and props[k] is not None:
            out.append(f'{qname} = {props[k]};')
    for k, v in props.items():
        if k in PHYS:
            continue
        if k in RENAME:
            q = f'qcom,mdss-dsi-{RENAME[k]}'
            out.append(f'{q};' if v is None else f'{q} = {v};')

    # Mode: lcdkit "panel-cmd-type" 0 = video, 1 = command
    cmd_type = int(props.get("panel-cmd-type", "<0>").strip("<>"), 0)
    out.append('qcom,mdss-dsi-panel-type = "%s";' %
               ("dsi_cmd_mode" if cmd_type else "dsi_video_mode"))

    # Backlight is an external IC (LP8556), not DCS
    out.append('qcom,mdss-dsi-bl-pmic-control-type = "bl_ctrl_external";')

    # Reset sequence from the lcdkit timing knobs (ms): first high, low, second high
    def ms(key, default):
        v = props.get(key)
        return int(v.strip("<>"), 0) if v else default
    out.append('qcom,mdss-dsi-reset-sequence = <1 %d>, <0 %d>, <1 %d>;' % (
        ms("lcd-rst-first-high", 5), ms("lcd-rst-low", 5), ms("lcd-rst-second-high", 5)))

    if "panel-framerate" not in props:
        out.append('qcom,mdss-dsi-panel-framerate = <60>;')

    node = "qcom,mdss_dsi_" + name.replace("lcdkit_", "")
    inner = "\n".join("\t\t\t" + line for line in out)
    return f"\t\t{node} {{\n{inner}\n\t\t}};\n"


def main():
    src = open(sys.argv[1]).read()
    nodes = []
    for m in re.finditer(r'^\t(lcdkit_\w+) \{\n(.*?)^\t\};', src, re.M | re.S):
        nodes.append(convert_node(m.group(1), m.group(2)))
    if not nodes:
        sys.exit("no lcdkit_* nodes found")
    with open(sys.argv[2], "w") as f:
        f.write("/dts-v1/;\n\n/ {\n\tmdp {\n\t\tcompatible = \"qcom,mdss_mdp\";\n\n")
        f.write("\n".join(nodes))
        f.write("\t};\n};\n")
    print(f"converted {len(nodes)} panel node(s) -> {sys.argv[2]}")


if __name__ == "__main__":
    main()
