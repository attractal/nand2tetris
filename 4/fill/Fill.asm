// This file is part of www.nand2tetris.org
// and the book "The Elements of Computing Systems"
// by Nisan and Schocken, MIT Press.
// File name: projects/4/Fill.asm

// Runs an infinite loop that listens to the keyboard input. 
// When a key is pressed (any key), the program blackens the screen,
// i.e. writes "black" in every pixel. When no key is pressed, 
// the screen should be cleared.

//// Replace this comment with your code.
@color
M=0

(LOOp)
    @SCREEN
    D=A
    @pixels
    M=D // pixels = SCREEN

    @KBD
    D=M // D = KBD
    @BLACK
    D;JGT // if KBD > 0, goto BLACK 

    @color
    M=0 // color = 0 (black)
    @COLOR_SCREEN
    0;JMP

    (BLACK)
        @color
        M=-1 // color = -1 (white)
    
    (COLOR_SCREEN)
        @color
        D=M
        @pixels
        A=M
        M=D

        @pixels
        M=M+1
        D=M

        @24576
        D=D-A
        @COLOR_SCREEN
        D;JLT
    @LOOP
    0;JMP