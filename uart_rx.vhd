library IEEE;
use IEEE.STD_LOGIC_1164.ALL;
use IEEE.NUMERIC_STD.ALL;

entity uart_rx is
    generic (
        BAUD_DIVISOR : integer := 434 -- 50MHz / 115200
    );
    port (
        clk      : in  std_logic;
        rx       : in  std_logic;
        data_out : out std_logic_vector(7 downto 0);
        new_data : out std_logic
    );
end uart_rx;

architecture arch of uart_rx is
    type state_type is (IDLE, START_BIT, DATA_BITS, STOP_BIT);
    signal state : state_type := IDLE;
    
    signal clk_count : integer range 0 to BAUD_DIVISOR := 0;
    signal bit_index : integer range 0 to 7 := 0;
    signal rx_reg    : std_logic_vector(7 downto 0) := (others => '0');
    signal rx_sync   : std_logic := '1';
begin

    process(clk)
    begin
        if rising_edge(clk) then
            rx_sync <= rx; -- Simple synchronization
            
            case state is
                when IDLE =>
                    new_data <= '0';
                    clk_count <= 0;
                    bit_index <= 0;
                    if rx_sync = '0' then -- Start bit detected
                        state <= START_BIT;
                    end if;
                    
                when START_BIT =>
                    if clk_count = BAUD_DIVISOR / 2 then
                        if rx_sync = '0' then
                            clk_count <= 0;
                            state <= DATA_BITS;
                        else
                            state <= IDLE;
                        end if;
                    else
                        clk_count <= clk_count + 1;
                    end if;
                    
                when DATA_BITS =>
                    if clk_count = BAUD_DIVISOR - 1 then
                        clk_count <= 0;
                        rx_reg(bit_index) <= rx_sync;
                        if bit_index = 7 then
                            state <= STOP_BIT;
                        else
                            bit_index <= bit_index + 1;
                        end if;
                    else
                        clk_count <= clk_count + 1;
                    end if;
                    
                when STOP_BIT =>
                    if clk_count = BAUD_DIVISOR - 1 then
                        data_out <= rx_reg;
                        new_data <= '1';
                        state <= IDLE;
                    else
                        clk_count <= clk_count + 1;
                    end if;
            end case;
        end if;
    end process;

end arch;
