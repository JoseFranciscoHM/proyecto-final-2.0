library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;
library lpm;
use lpm.lpm_components.all;

entity fondo_rom is
    port (
        address : in std_logic_vector(18 downto 0);
        clock   : in std_logic;
        q       : out std_logic_vector(3 downto 0)
    );
end fondo_rom;

architecture arch of fondo_rom is
begin
    rom_inst : lpm_rom
        generic map (
            lpm_widthad => 19,
            lpm_numwords => 307200,
            lpm_outdata => "UNREGISTERED",
            lpm_address_control => "REGISTERED",
            lpm_file => "fondo_rom.mif",
            lpm_width => 4
        )
        port map (
            inclock => clock,
            address => address,
            q => q
        );
end arch;
