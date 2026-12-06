.MODEL SMALL
.STACK 100H
.DATA
    ; Marks of five students in four exams
    MARKS DW 67, 45, 98, 33
          DW 70, 56, 87, 44
          DW 82, 72, 89, 40
          DW 80, 67, 95, 50
          DW 78, 76, 92, 60

    AVERAGES DB 4 DUP(?)
        
    STR1 DB 'Test:      1    2    3    4 $'
    STR2 DB 13,10, 'Averages: $'

.CODE
MAIN PROC
    MOV AX, @DATA
    MOV DS, AX

    MOV SI, OFFSET MARKS
    MOV DI, OFFSET AVERAGES

    MOV CX, 4   ; Number of exams

EXAM_LOOP:
    XOR AX, AX  ; Clear sum
    MOV BP, 5   ; Number of students

SUM_LOOP:
    ADD AX, [SI]   ; Add exam marks
    ADD SI, 8      ; Move to next student

    DEC BP
    JNZ SUM_LOOP

    MOV BL, 5      ; Number of students
    DIV BL         ; Divide sum by 5

    MOV [DI], AL   ; Store average
    INC DI

    SUB SI, 40     ; Return to first student
    ADD SI, 2      ; Move to next exam

    LOOP EXAM_LOOP
    
    LEA DX, STR1
    MOV AH, 09H
    INT 21H

    ; Display class averages
    LEA DX, STR2
    MOV AH, 09H
    INT 21H

    MOV SI, OFFSET AVERAGES
    MOV CX, 4

DISPLAY_LOOP:
    XOR AX, AX
    MOV AL, [SI]

    CALL PRINT_NUM

    MOV DL, ' '
    MOV AH, 02H
    INT 21H

    MOV DL, ' '
    MOV AH, 02H
    INT 21H

    MOV DL, ' '
    MOV AH, 02H
    INT 21H

    INC SI

    LOOP DISPLAY_LOOP

    ; Exit program
    MOV AH, 4CH
    INT 21H
MAIN ENDP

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