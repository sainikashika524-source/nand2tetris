# Capstone Project: Make the Computer Draw a Box

Nand to Tetris – I (ETCCNT301), K.R. Mangalam University
**Kashika Saini · Roll no. 2501730233 · K = 33**

While any key is held, the Hack computer shows a black box on the screen. When the key is released, the box is cleared.

| Item | Rule | Value |
|---|---|---|
| Start row | K | row 33 (first word 16384 + 32×33 = 17440) |
| Height | fixed | 20 rows (33–52) |
| Width | 16 × ((K mod 4) + 1) | 32 pixels = 2 words |
| Assembler extra feature | K mod 3 = 0 | symbol table listing |

## Files
| File | Part | What it is |
|---|---|---|
| `CPU.hdl`, `Memory.hdl`, `Computer.hdl` | A | Hack CPU, memory map, full computer |
| `assembler.py` | B | Two-pass Hack assembler (Parser / Code / SymbolTable) that prints the symbol table |
| `tests/` | B | Add, Max, Rect, Pong: source, my output, official output |
| `Box.asm`, `Box.hack`, `Box_symbols.txt` | C | Box program, machine code from my assembler, symbol listing |
| `screenshots/` | – | Official Web IDE test runs |
| `ETCCNT301_Capstone_Report_2501730233.pdf` | – | Report |

## How to run
**Part A:** in the Nand2Tetris Web IDE Hardware Simulator, choose Project 5, paste each `.hdl` file, then run `CPU.tst`, `Memory.tst`, `ComputerAdd.tst`, `ComputerMax.tst` and `ComputerRect.tst`. If a test seems stuck at "Outputs: 0", press Reset, then Step once, then Run.

**Part B:**
```
python assembler.py Box.asm           # writes Box.hack and Box_symbols.txt
python assembler.py tests/Pong.asm    # then compare tests/Pong.hack with tests/Pong.official.hack
```

**Part C:** in the CPU Emulator, load `Box.hack`, set the speed to Fast, press Run, click "Enable Keyboard" and hold any key.
