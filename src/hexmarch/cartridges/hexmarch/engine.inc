camX: .res 1
goalX: .res 1
wx: .res 1
wy: .res 1
survey: .res 1
mapping: .res 1
spin: .res 1
cursor: .res 1
speed: .res 1
ranks: .res 4
.segment "RODATA"
.include "hexmarch.inc"
loCol:
.repeat 24,i
 .byte <(screen+i*32+31)
.endrepeat
hiCol:
.repeat 24,i
 .byte >(screen+i*32+31)
.endrepeat
regs: .byte 2,$a2,6,$9f,0,$36,7,1
.segment "CODE"
.macro vaddr dest
 lda #<(dest)
 sta VC
 lda #($40 | >(dest))
 sta VC
.endmacro
.macro send source,dest,len
 vaddr dest
 ldx #0
 .repeat (len)/256,i
 :
 lda source+256*i,x
 sta VD
 inx
 bne :-
 .endrepeat
 .if (len) .mod 256
:
 lda source+((len)/256)*256,x
 sta VD
 inx
 cpx #((len) .mod 256)
 bne :-
 .endif
.endmacro
reset:
 sei
 cld
 ldx #$ff
 txs
 inx
: stz 0,x
 inx
 bne :-
: lda regs,x
 sta VC
 txa
 ora #128
 sta VC
 inx
 cpx #8
 bne :-
 lda #7
 sta AY
 lda #$38
 sta AW
 inc seed
 inc people
 send walkers,$2800,1536
 send sparks,$2e00,64
 send friends,$3800,512
 send diceSprites,$3a00,768
 send wings,$3d00,128
 send sparks,$3d80,64
 send basePat,0,COMMON
 send baseCol,$2000,COMMON
 jsr splash
 jsr actors
main:
 bit VC
 wai
 bit VC
 ; Switch sprite tables during blank, in the same frame as the SAT.
 ldx mode
 lda banks,x
 sta VC
 lda #$86
 sta VC
 vaddr $1b00
 ldx #0
: lda sat,x
 sta VD
 inx
 cpx slen
 bcc :-
 lda dirty
 beq tick
 stz dirty
 lda #$e3
 sta VC
 lda #$81
 sta VC
 vaddr $1800
 .repeat 3,i
 ldx #0
: lda screen+i*256,x
 sta VD
 nop
 nop
 inx
 bne :-
 .endrepeat
tick:
 inc frame
 jsr audio
 lda #14
 sta AY
 lda AR
 eor #255
 tax
 eor pad
 stx pad
 and pad
 sta hit
 jsr rand
 jsr logic
 jsr actors
 jmp main
banks: .byte 7,7,5,7,5,5,7,7,7,7,7
rand:
 lda seed
 asl
 rol seed+1
 bcc :+
 eor #$2d
: sta seed
 eor seed+1
 rts
blank:
 lda #$a2
 sta VC
 lda #$81
 sta VC
 rts
; Tile canvas, laid out in VDP scan order. X across, Y down.
locate:
 bit mapping
 bmi world
 lda loCol,x
 sec
 sty tmp
 sbc tmp
 sta ptr
 lda hiCol,x
 sta ptr+1
 rts
world:
 txa
 lsr
 clc
 adc #>track
 sta ptr+1
 txa
 lsr
 tya
 bcc :+
 ora #128
: sta ptr
 rts
next:
 bit mapping
 bmi nextWorld
 lda ptr
 clc
 adc #32
 sta ptr
 bcc :+
 inc ptr+1
: rts
nextWorld:
 lda ptr
 eor #128
 sta ptr
 bmi :+
 inc ptr+1
: rts
put:
 pha
 jsr locate
 pla
 sta (ptr)
 rts
.macro at xx,yy
 ldx #xx
 ldy #yy
.endmacro
.macro stamp xx,yy,t
 at xx,yy
 lda #t
 jsr put
.endmacro
.macro write xx,yy,str
 .local msg
 .pushseg
 .segment "RODATA"
msg: .byte str,255
 .popseg
 at xx,yy
 lda #<msg
 sta src
 lda #>msg
 sta src+1
 jsr label
.endmacro
label:
 jsr locate
 ldy #0
: lda (src),y
 cmp #255
 beq :+
 clc
 adc paper
 sta (ptr)
 jsr next
 iny
 bra :-
: rts
number:
 sec
 adc paper
 jmp put
quad:
 pha
 lda #2
 sta width
 sta high
 pla
block:
 sta tmp2
 stx origin
 sty row
@line:
 ldx origin
 ldy row
 jsr locate
 ldx width
@pixel:
 lda tmp2
 sta (ptr)
 inc tmp2
 jsr next
 dex
 bne @pixel
 inc row
 dec high
 bne @line
 rts
.macro patch xx,yy,t,w,h
 lda #w
 sta width
 lda #h
 sta high
 at xx,yy
 lda #t
 jsr block
.endmacro
clear:
 stz paper
 ldx #0
: stz screen,x
 stz screen+256,x
 stz screen+512,x
 inx
 bne :-
 inc dirty
 rts
panel:
 sta high
 sty row
 lda #PAPER
 sta paper
 ldx #1
@col:
 ldy row
 jsr locate
 ldy high
@fill:
 lda #PAPER
 cpx #1
 bne :+
 lda #SIDE0
: cpx #22
 bne :+
 lda #SIDE1
: cpy high
 bne :+
 lda #TRIM0
: cpy #1
 bne :+
 lda #TRIM2
: sta (ptr)
 dec ptr
 dey
 bne @fill
 inx
 cpx #23
 bne @col
 ldy row
 ldx #1
 lda #EDGE0
 jsr put
 ldx #22
 lda #EDGE1
 jsr put
 lda row
 clc
 adc high
 dec
 tay
 ldx #1
 lda #EDGE2
 jsr put
 ldx #22
 lda #EDGE3
 jmp put
sky:
 jsr clear
 stamp 1,10,SPARK
 stamp 22,12,SPARK
 stamp 2,3,DOTS
 stamp 21,1,DOTS
 stamp 1,16,DOTS
 stamp 22,8,DOTS
 stamp 16,21,SPARK
 stamp 7,19,DOTS
 rts
splash:
 jsr blank
 send extraPat,COMMON,EXTRALEN
 send extraCol,$2000+COMMON,EXTRALEN
 stz mode
 stz timer
 jsr sky
 ldy #3
 ldx #3
 stz index
@tile:
 jsr locate
 phx
 ldx index
 lda logo,x
 sta (ptr)
 plx
 inc index
 inx
 cpx #21
 bne @tile
 ldx #3
 iny
 cpy #13
 bne @tile


 ; Dark title cartouche with engraved gold edges.
 ldx #2
: ldy #1
 lda #RIM0
 jsr put
 ldy #13
 lda #RIM2
 jsr put
 inx
 cpx #22
 bne :-
 ldy #1
: ldx #1
 lda #WALL0
 jsr put
 ldx #22
 lda #WALL1
 jsr put
 iny
 cpy #14
 bne :-
 stamp 1,1,SPARK
 stamp 1,13,SPARK
 stamp 22,1,SPARK
 stamp 22,13,SPARK
 ldy #21
 lda #9
 jsr panel
 write 8,25,"X  PLAY"
 write 8,27,"Z  RULES"
 jmp count
count:
 lda #PAPER
 sta paper
 write 5,23,"< PLAYERS    >"
 at 16,23
 lda people
 jsr number
 inc dirty
 rts
actors:
 stz slen
 lda mode
 bne @single
 lda timer
 bne @end
 stz id
 lda #20
 sta sx
@cast:
 lda id
 asl
 asl
 asl
 asl
 adc frame
 jsr bob
 clc
 adc #120
 sta sy
 jsr friend
 lda sx
 clc
 adc #40
 sta sx
 inc id
 lda id
 cmp #4
 bne @cast
 bra @end
@single:
 jsr actor
 lda mode
 cmp #WIN
 beq @magic
 cmp #ROLL
 beq @end
 cmp #READY
 beq @map
 cmp #WALK
 bne @end
@map:
 lda camX
 cmp goalX
 bne @end
@magic:
 jsr wisps
@end:
 ldx slen
 lda #208
 sta sat,x
 inc slen
 rts
bob:
 lsr
 lsr
 and #15
 tax
 lda wave,x
 rts
wave: .byte 0,0,1,1,2,3,4,4,4,4,3,3,2,1,0,0
friend:
 lda id
 asl
 asl
 asl
 asl
 sta tmp
paint:
 lda #1
 jsr layer
 ldx id
 lda fur,x
 jsr layer
 lda #15
 jsr layer
 lda #8
layer:
 ldx slen
 sta sat+3,x
 lda sx
 dec
 sta sat,x
 lda #224
 sec
 sbc sy
 sta sat+1,x
 lda tmp
 sta sat+2,x
 clc
 adc #4
 sta tmp
 txa
 clc
 adc #4
 sta slen
 rts
; Small motes of light drift in the foreground outside the mask columns.
wisps:
 stz id
@one:
 ldx id
 lda frame
 lsr
 clc
 adc drift,x
 and #127
 clc
 adc #27
 sta sy
 lda frame
 adc drift,x
 jsr bob
 ldx id
 clc
 adc trails,x
 sta sx
 lda frame
 clc
 adc drift,x
 and #60
 bne :+
 lda #176
 bra :++
: lda #180
: ldy mode
 cpy #WIN
 beq :+
 clc
 adc #16
: sta tmp
 lda shades,x
 jsr layer
 inc id
 lda id
 cmp #4
 bne @one
 rts
drift: .byte 0,74,45,95
trails: .byte 1,29,129,155
shades: .byte 6,11,6,11
melody:
 .byte 12,0,19,0,15,0,14,0,12,0,0,7,0,8,7,0
 .byte 12,0,19,0,20,19,15,0,11,0,0,7,0,0,0,0
 .byte 8,0,15,0,12,0,15,14,7,0,14,0,11,0,0,0
 .byte 12,0,15,0,19,0,20,0,15,0,14,11,12,0,0,0
bass: .byte 0,7,0,7,0,8,7,7,8,3,7,2,0,8,7,0
