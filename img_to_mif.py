from PIL import Image
import sys
import os

def convert_fondo_to_mif(img_path, mif_path, vhd_path, target_w=640, target_h=480):
    img = Image.open(img_path).convert('RGBA')
    iw, ih = img.size

    target_ratio = target_w / target_h
    img_ratio = iw / ih

    if img_ratio > target_ratio:
        crop_h = ih
        crop_w = int(ih * target_ratio)
    else:
        crop_w = iw
        crop_h = int(iw / target_ratio)

    left = (iw - crop_w) // 2
    top = (ih - crop_h) // 2
    cropped = img.crop((left, top, left + crop_w, top + crop_h))
    resized = cropped.resize((target_w, target_h), Image.Resampling.LANCZOS)

    depth = target_w * target_h
    width = 4

    with open(mif_path, 'w') as f:
        f.write(f"WIDTH={width};\n")
        f.write(f"DEPTH={depth};\n\n")
        f.write("ADDRESS_RADIX=UNS;\n")
        f.write("DATA_RADIX=BIN;\n\n")
        f.write("CONTENT BEGIN\n")

        for y in range(target_h):
            addr_start = y * target_w
            for x in range(target_w):
                r, g, b, a = resized.getpixel((x, y))
                br = 1 if r > 127 else 0
                bg = 1 if g > 127 else 0
                bb = 1 if b > 127 else 0
                ba = 1 if a > 128 else 0
                nibble = f"{ba}{br}{bg}{bb}"
                addr = addr_start + x
                f.write(f"{addr} : {nibble};\n")

        f.write("END;\n")

    with open(vhd_path, 'w') as f:
        f.write("library ieee;\n")
        f.write("use ieee.std_logic_1164.all;\n")
        f.write("use ieee.numeric_std.all;\n")
        f.write("library lpm;\n")
        f.write("use lpm.lpm_components.all;\n\n")
        f.write("entity fondo_rom is\n")
        f.write("    port (\n")
        f.write("        address : in std_logic_vector(18 downto 0);\n")
        f.write("        clock   : in std_logic;\n")
        f.write("        q       : out std_logic_vector(3 downto 0)\n")
        f.write("    );\n")
        f.write("end fondo_rom;\n\n")
        f.write("architecture arch of fondo_rom is\n")
        f.write("begin\n")
        f.write("    rom_inst : lpm_rom\n")
        f.write("        generic map (\n")
        f.write("            lpm_widthad => 19,\n")
        f.write("            lpm_numwords => 307200,\n")
        f.write("            lpm_outdata => \"REGISTERED\",\n")
        f.write("            lpm_address_control => \"REGISTERED\",\n")
        f.write("            lpm_file => \"fondo_rom.mif\",\n")
        f.write("            lpm_width => 4\n")
        f.write("        )\n")
        f.write("        port map (\n")
        f.write("            inclock => clock,\n")
        f.write("            address => address,\n")
        f.write("            q => q\n")
        f.write("        );\n")
        f.write("end arch;\n")

if __name__ == "__main__":
    input_img = sys.argv[1] if len(sys.argv) > 1 else 'futbol_fondo.png'
    mif_output = "fondo_rom.mif"
    vhd_output = "fondo_rom.vhd"
    convert_fondo_to_mif(input_img, mif_output, vhd_output)
    print(f"OK: {mif_output} and {vhd_output} created from {input_img}")
