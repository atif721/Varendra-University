.MODEL SMALL
.STACK 100H
.DATA
    ARRAY DW 10, 20, 30, 40, 50
    N DW 5

    STR1 DB 'Data: $'
    STR2 DB 0DH, 0AH, 'Reversed Array: $'

.CODE
MAIN PROC
    MOV AX, @DATA
    MOV DS, AX

    ; Display original array
    LEA DX, STR1
    MOV AH, 09H
    INT 21H

    MOV SI, OFFSET ARRAY
    MOV CX, N
    CALL DISPLAY_ARRAY

    ; Reverse the array
    MOV SI, OFFSET ARRAY
    MOV BX, N
    CALL REVERSE

    ; Display reversed array
    LEA DX, STR2
    MOV AH, 09H
    INT 21H

    MOV SI, OFFSET ARRAY
    MOV CX, N
    CALL DISPLAY_ARRAY

    ; Exit program
    MOV AH, 4CH
    INT 21H
MAIN ENDP

; Procedure to reverse the array
REVERSE PROC
    PUSH AX
    PUSH BX
    PUSH CX
    PUSH SI
    PUSH DI

    MOV DI, SI
    MOV CX, BX
    DEC BX
    SHL BX, 1
    ADD DI, BX
    SHR CX, 1

    JCXZ REVERSE_DONE

XCHG_LOOP:
    MOV AX, [SI]
    XCHG AX, [DI]
    MOV [SI], AX

    ADD SI, 2
    SUB DI, 2

    LOOP XCHG_LOOP

REVERSE_DONE:
    POP DI
    POP SI
    POP CX
    POP BX
    POP AX

    RET
REVERSE ENDP

; Procedure to display array elements
DISPLAY_ARRAY PROC
DISPLAY_LOOP:
    MOV AX, [SI]
    CALL PRINT_NUM

    MOV DL, ' '
    MOV AH, 02H
    INT 21H

    ADD SI, 2

    LOOP DISPLAY_LOOP

    RET

DISPLAY_ARRAY ENDP

; Procedure to print decimal numbers
PRINT_NUM PROC
    PUSH AX
    PUSH BX
    PUSH CX
    PUSH DX

    MOV BX, 10
    XOR CX, CX

    CMP AX, 0
    JNE CONVERT

    MOV DL, '0'
    MOV AH, 02H
    INT 21H
    JMP PRINT_DONE

CONVERT:
    XOR DX, DX
    DIV BX

    PUSH DX
    INC CX

    CMP AX, 0
    JNE CONVERT

PRINT_LOOP:
    POP DX
    ADD DL, '0'

    MOV AH, 02H
    INT 21H

    LOOP PRINT_LOOP

PRINT_DONE:
    POP DX
    POP CX
    POP BX
    POP AX

    RET
PRINT_NUM ENDP
END MAIN