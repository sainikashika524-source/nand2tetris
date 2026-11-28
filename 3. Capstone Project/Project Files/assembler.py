"""
assembler.py - Hack Assembler (Capstone Project, Part B)
Kashika Saini | 2501730233 | ETCCNT301 Nand to Tetris - I | K = 33

Usage:
    python assembler.py Prog.asm

Output:
    Prog.hack          - the machine code (one 16-bit binary word per line)
    Prog_symbols.txt   - the symbol table (extra feature, see below)

The program is split the same way as in the book (Chapter 6):
    Parser       reads the .asm file and breaks each line into its fields
    Code         turns the dest / comp / jump fields into bits
    SymbolTable  keeps symbol -> address pairs
    assemble()   runs the two passes

Pass 1 only looks for labels like (LOOP) and stores the ROM address of the
instruction that comes after the label. No code is produced in pass 1.
Pass 2 translates every instruction. When @name uses a symbol that is not
in the table yet, it is a new variable and gets the next free RAM address,
starting at 16.

Extra feature (K mod 3 = 33 mod 3 = 0): print the symbol table.
After assembling, every label and every variable is listed with the address
it was given. The table is shown on the screen and also saved to
Prog_symbols.txt. Predefined symbols (R0-R15, SP, SCREEN, ...) are not listed
because their values never change.
"""

import sys
import os


# --------------------------------------------------------------------------
# Parser
# --------------------------------------------------------------------------
class Parser:
    """Reads an .asm file and gives back one instruction at a time."""

    A_INSTRUCTION = "A"
    C_INSTRUCTION = "C"
    L_INSTRUCTION = "L"   # a label declaration like (LOOP)

    def __init__(self, path):
        self.lines = []
        with open(path) as f:
            for raw in f:
                text = raw.split("//")[0]      # drop comments
                text = "".join(text.split())   # drop all spaces and tabs
                if text:
                    self.lines.append(text)
        self.index = -1
        self.current = ""

    def reset(self):
        self.index = -1
        self.current = ""

    def has_more_lines(self):
        return self.index + 1 < len(self.lines)

    def advance(self):
        self.index += 1
        self.current = self.lines[self.index]

    def instruction_type(self):
        if self.current.startswith("@"):
            return Parser.A_INSTRUCTION
        if self.current.startswith("(") and self.current.endswith(")"):
            return Parser.L_INSTRUCTION
        return Parser.C_INSTRUCTION

    def symbol(self):
        """@xxx -> xxx,  (xxx) -> xxx"""
        if self.instruction_type() == Parser.A_INSTRUCTION:
            return self.current[1:]
        return self.current[1:-1]

    def dest(self):
        if "=" in self.current:
            return self.current.split("=")[0]
        return ""

    def comp(self):
        part = self.current
        if "=" in part:
            part = part.split("=")[1]
        return part.split(";")[0]

    def jump(self):
        if ";" in self.current:
            return self.current.split(";")[1]
        return ""


# --------------------------------------------------------------------------
# Code
# --------------------------------------------------------------------------
class Code:
    """Translates the mnemonics of a C-instruction into binary."""

    # comp mnemonic -> a c1 c2 c3 c4 c5 c6   (a = 1 when M is used)
    COMP_TABLE = {
        "0":   "0101010",
        "1":   "0111111",
        "-1":  "0111010",
        "D":   "0001100",
        "A":   "0110000",  "M":   "1110000",
        "!D":  "0001101",
        "!A":  "0110001",  "!M":  "1110001",
        "-D":  "0001111",
        "-A":  "0110011",  "-M":  "1110011",
        "D+1": "0011111",
        "A+1": "0110111",  "M+1": "1110111",
        "D-1": "0001110",
        "A-1": "0110010",  "M-1": "1110010",
        "D+A": "0000010",  "D+M": "1000010",
        "D-A": "0010011",  "D-M": "1010011",
        "A-D": "0000111",  "M-D": "1000111",
        "D&A": "0000000",  "D&M": "1000000",
        "D|A": "0010101",  "D|M": "1010101",
    }

    JUMP_TABLE = {
        "":    "000",
        "JGT": "001",
        "JEQ": "010",
        "JGE": "011",
        "JLT": "100",
        "JNE": "101",
        "JLE": "110",
        "JMP": "111",
    }

    @staticmethod
    def dest(mnemonic):
        # d1 = A, d2 = D, d3 = M ; any order is allowed (MD, DM, AMD ...)
        bits = ""
        for register in "ADM":
            bits += "1" if register in mnemonic else "0"
        return bits

    @staticmethod
    def comp(mnemonic):
        if mnemonic not in Code.COMP_TABLE:
            raise ValueError("unknown comp field '" + mnemonic + "'")
        return Code.COMP_TABLE[mnemonic]

    @staticmethod
    def jump(mnemonic):
        if mnemonic not in Code.JUMP_TABLE:
            raise ValueError("unknown jump field '" + mnemonic + "'")
        return Code.JUMP_TABLE[mnemonic]


# --------------------------------------------------------------------------
# SymbolTable
# --------------------------------------------------------------------------
class SymbolTable:
    """symbol -> address, starting with the predefined Hack symbols."""

    def __init__(self):
        self.table = {
            "SP": 0, "LCL": 1, "ARG": 2, "THIS": 3, "THAT": 4,
            "SCREEN": 16384, "KBD": 24576,
        }
        for i in range(16):
            self.table["R" + str(i)] = i
        self.predefined = set(self.table)
        self.labels = []      # in the order they were found
        self.variables = []   # in the order they were found

    def add_entry(self, symbol, address):
        self.table[symbol] = address

    def contains(self, symbol):
        return symbol in self.table

    def get_address(self, symbol):
        return self.table[symbol]


# --------------------------------------------------------------------------
# the two passes
# --------------------------------------------------------------------------
def first_pass(parser, symbols):
    rom_address = 0
    while parser.has_more_lines():
        parser.advance()
        if parser.instruction_type() == Parser.L_INSTRUCTION:
            label = parser.symbol()
            symbols.add_entry(label, rom_address)
            symbols.labels.append(label)
        else:
            rom_address += 1


def second_pass(parser, symbols):
    machine_code = []
    next_variable = 16
    parser.reset()
    while parser.has_more_lines():
        parser.advance()
        kind = parser.instruction_type()

        if kind == Parser.L_INSTRUCTION:
            continue    # labels do not produce code

        if kind == Parser.A_INSTRUCTION:
            value = parser.symbol()
            if value.isdigit():
                number = int(value)
            else:
                if not symbols.contains(value):
                    symbols.add_entry(value, next_variable)
                    symbols.variables.append(value)
                    next_variable += 1
                number = symbols.get_address(value)
            machine_code.append(format(number, "016b"))

        else:  # C-instruction
            word = ("111"
                    + Code.comp(parser.comp())
                    + Code.dest(parser.dest())
                    + Code.jump(parser.jump()))
            machine_code.append(word)

    return machine_code


def symbol_table_report(symbols, asm_name):
    """Extra feature: a readable listing of labels and variables."""
    lines = []
    lines.append("Symbol table for " + asm_name)
    lines.append("-" * 40)
    lines.append("%-20s %-10s %s" % ("Symbol", "Kind", "Address"))
    lines.append("-" * 40)
    for name in symbols.labels:
        lines.append("%-20s %-10s %d" % (name, "label", symbols.get_address(name)))
    for name in symbols.variables:
        lines.append("%-20s %-10s %d" % (name, "variable", symbols.get_address(name)))
    lines.append("-" * 40)
    lines.append("%d labels (ROM addresses), %d variables (RAM addresses from 16)"
                 % (len(symbols.labels), len(symbols.variables)))
    return "\n".join(lines)


def assemble(asm_path):
    parser = Parser(asm_path)
    symbols = SymbolTable()

    first_pass(parser, symbols)
    machine_code = second_pass(parser, symbols)

    base = os.path.splitext(asm_path)[0]
    hack_path = base + ".hack"
    with open(hack_path, "w", newline="\n") as out:
        for word in machine_code:
            out.write(word + "\n")

    report = symbol_table_report(symbols, os.path.basename(asm_path))
    with open(base + "_symbols.txt", "w", newline="\n") as out:
        out.write(report + "\n")

    print("Wrote", hack_path, "(" + str(len(machine_code)) + " instructions)")
    print()
    print(report)


if __name__ == "__main__":
    if len(sys.argv) != 2 or not sys.argv[1].endswith(".asm"):
        print("Usage: python assembler.py Prog.asm")
        sys.exit(1)
    assemble(sys.argv[1])
