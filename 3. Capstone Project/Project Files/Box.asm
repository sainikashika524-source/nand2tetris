// File: Box.asm
// Capstone Project - Make the Computer Draw a Box (Part C)
// Kashika Saini | 2501730233 | ETCCNT301 Nand to Tetris - I
//
// While any key is held down, a black box is shown on the screen.
// When the key is released, the box is cleared (painted white again).
//
// My box (K = 33):
//   first row     = K = 33
//   height        = 20 rows             -> rows 33 to 52
//   width         = 16 * ((33 mod 4) + 1) = 16 * 2 = 32 pixels = 2 words
//   first word    = SCREEN + 32 * 33 = 16384 + 1056 = 17440
//   stop address  = 17440 + 20 * 32 = 18080 (first word of row 53)
//
// One screen row is 32 words. In every row of the box the program writes
// two words (columns 0-15 and 16-31), then moves down one row by adding 32.

(START)
    // ---- read the keyboard and choose the colour ----
    @KBD
    D=M
    @PRESSED
    D;JNE           // a key code that is not 0 means a key is pressed

    @fill
    M=0             // no key: white (all 16 pixels off)
    @PAINT
    0;JMP

(PRESSED)
    @fill
    M=-1            // key held: black (all 16 pixels on, 1111111111111111)

(PAINT)
    // ---- pointer = first word of row 33 ----
    @17440
    D=A
    @pointer
    M=D

(ROWLOOP)
    // left word of this row
    @fill
    D=M
    @pointer
    A=M
    M=D
    // right word of this row (pointer + 1)
    A=A+1
    M=D

    // move pointer down to the next row
    @32
    D=A
    @pointer
    MD=D+M

    // stop after row 52, i.e. when pointer reaches 18080
    @18080
    D=D-A
    @ROWLOOP
    D;JLT

    // box done, check the keyboard again (runs forever)
    @START
    0;JMP
