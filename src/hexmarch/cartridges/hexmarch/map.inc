; The map lives in RAM, one 128-byte column at a time.
; Each node is anchored by the centre of its stone seal.
.segment "RODATA"
roadX:
.repeat 45,i
 .if (i/5) .mod 2
 .byte 54-10*(i .mod 5)
 .else
 .byte 14+10*(i .mod 5)
 .endif
.endrepeat
roadY:
.repeat 45,i
 .byte 104-11*(i/5)
.endrepeat
road:
 .byte PLAIN,PLAIN,STAR,BOOST,STAR
 .byte STORM,PLAIN,STAR,BOOST,PLAIN
 .byte STAR,STORM,STAR,PLAIN,BOOST
 .byte STAR,PLAIN,STORM,STAR,PLAIN
 .byte BOOST,STAR,STORM,PLAIN,STAR
 .byte PLAIN,BOOST,PLAIN,STORM,STAR
 .byte STAR,PLAIN,BOOST,STAR,STORM
 .byte STAR,PLAIN,BOOST,STORM,STAR
 .byte BOOST,STAR,STORM,PLAIN,GOAL
.segment "CODE"
buildTrack:
 jsr blank
 jsr clear
 ldx #0
: .repeat 36,i
 stz track+i*256,x
 .endrepeat
 inx
 bne :-
 dec mapping
 ; Scatter small ground marks beneath the larger landmarks.
 ldx #0
@ground:
 phx
 jsr rand
 and #63
 clc
 adc #2
 tax
 jsr rand
 and #127
 tay
 lda #DUST
 jsr put
 plx
 inx
 cpx #82
 bne @ground
 stz spot
@island:
 ldx spot
 lda roadX,x
 sta wx
 lda roadY,x
 sta wy
 ; Horizontal deck, four planks between stone landings.
 lda wx
 cmp #54
 beq @right
 clc
 adc #3
 tax
 ldy wy
 dey
 lda #4
 sta tmp2
: lda #SPAN
 jsr put
 iny
 lda #SPAN+1
 jsr put
 dey
 inx
 dec tmp2
 bne :-
 ldx spot
 lda eastWest,x
 ldx wx
 inx
 inx
 inx
 inx
 jsr put
 inc
 iny
 jsr put
@right:
 ldx spot
 lda turns,x
 beq @scenery
 ldx wx
 dex
 ldy wy
 dey
 dey
 lda #6
 sta tmp2
: lda #STAIRS
 jsr put
 inx
 lda #STAIRS+1
 jsr put
 dex
 dey
 dec tmp2
 bne :-
@scenery:
 lda spot
 and #1
 beq @stone
 ; Leave an open stretch between landmarks.
 lda wx
 clc
 adc #3
 tax
 ldy wy
 tya
 sec
 sbc #7
 tay
 lda spot
 and #7
 phx
 tax
 lda sizes,x
 sta width
 lda depths,x
 sta high
 lda scenery,x
 plx
 jsr block
 ldx wx
 inx
 inx
 inx
 inx
 ldy wy
 iny
 iny
 phx
 ldx spot
 lda groundType,x
 plx
 jsr put
@stone:
 ldx wx
 dex
 dex
 dex
 ldy wy
 dey
 lda #6
 sta width
 lda #5
 sta high
 lda #STONE
 jsr block
 ldx spot
 lda road,x
 ldx wx
 dex
 ldy wy
 jsr quad
 ldx spot
 lda road,x
 cmp #PLAIN
 beq @plain
 clc
 adc #4
 ldx wx
 dex
 dex
 ldy wy
 jsr put
 iny
 jsr put
 inx
 inx
 inx
 jsr put
 dey
 jsr put
@plain:
 inc spot
 lda spot
 cmp #45
 beq :+
 jmp @island
:
 ; Forest margins, then the crypt and the final doorway.
 ldy #9
@margin:
 sty wy
 ldx #4
 jsr fir
 ldy wy
 ldx #61
 jsr fir

 lda wy
 clc
 adc #13
 tay
 cpy #117
 bcc @margin
 patch 12,110,ARCH,4,5
 stamp 14,109,CROSS
 stamp 12,116,PEBBLES
 stamp 15,118,PEBBLES


 stamp 18,114,TUFT

 patch 11,119,GRAVE,2,2
 patch 17,118,PINE,2,3
 patch 28,110,ARCH,4,5
 patch 36,112,FIR,4,5
 patch 42,111,GRAVE,2,2
 patch 48,110,PINE,2,3
 patch 55,113,FIR,4,5
 patch 10,112,FLAME,1,2
 patch 17,112,FLAME,1,2
 patch 20,110,FIR,4,5
 patch 24,112,GRAVE,2,2
 patch 52,7,ARCH,4,5
 stamp 54,6,CROSS
 stamp 50,7,EMBER
 stamp 57,7,EMBER
 patch 20,5,GRAVE,2,2
 patch 32,4,SKULL,2,2
 patch 42,5,PINE,2,3
 patch 50,10,FLAME,1,2
 patch 57,10,FLAME,1,2
 stz mapping
 rts
fir:
 lda #4
 sta width
 lda #5
 sta high
 lda #FIR
 jmp block
scenery: .byte FLAME,GRAVE,ARCH,FIR,PINE,FIR,GRAVE,FLAME
sizes: .byte 1,2,4,4,2,4,2,1
depths: .byte 2,2,5,5,3,5,2,2
eastWest:
.repeat 45,i
 .byte EAST+2*((i/5) .mod 2)
.endrepeat
groundType:
.repeat 9
 .byte TUFT,DUST,PEBBLES,EMBER,TUFT
.endrepeat
turns:
.repeat 45,i
 .byte (i .mod 5 = 4) .and (i < 44)
.endrepeat

; Copy a 24 x 23 window and reverse its rows for the rotated VDP.
viewport:
 dec mapping
 ldx camX
 ldy camera
 jsr locate
 stz mapping
 lda #<screen
 sta src
 lda #>screen
 sta src+1
 ldx #24
@column:
 .repeat 23,i
 ldy #3+i
 lda (ptr),y
 ldy #28-i
 sta (src),y
 .endrepeat
 jsr nextWorld
 clc
 lda src
 adc #32
 sta src
 bcc :+
 inc src+1
: dex
 beq :+
 jmp @column
: rts

board:
 jsr viewport
 ldy #0
 lda #3
 jsr panel
 ldy #26
 lda #5
 jsr panel
 inc dirty
 stz runner
@player:
 ldx runner
 cpx turn
 beq @next
 jsr bystander
@next:
 inc runner
 lda runner
 cmp #4
 bne @player
 lda turn
 cmp people
 bcs boardCpu
 write 3,1,"P"
 at 4,1
 lda turn
 inc
 jsr number
 bra :+
boardCpu:
 write 3,1,"CPU"
: ldx turn
 lda hero,x
 at 7,1
 jsr name
 write 18,1,"/44"
 ldx turn
 lda pos,x
 ldx #0
: cmp #10
 bcc :+
 sbc #10
 inx
 bra :-
: pha
 txa
 at 16,1
 jsr number
 pla
 inx
 jsr number
 rts

; Draw the other masks with clipping. Shared spaces use three separate
; perches, leaving the central four tiles free for the active sprite.
bystander:
 lda pos,x
 sta spot
 tay
 ; While the camera is carrying the active mask, reserve its silhouette.
 lda mode
 cmp #WALK
 bne @visible
 jsr moving
 beq @visible
 lda roadX,y
 sec
 sbc camX
 cmp #8
 bcc @visible
 cmp #16
 bcs @visible
 lda roadY,y
 sec
 sbc camera
 cmp #12
 bcc @visible
 cmp #19
 bcs @visible
 rts
@visible:
 lda roadX,y
 sec
 sbc camX
 sta wx
 lda roadY,y
 sec
 sbc camera
 sta wy
 stz index
 stz bonus
 ldx #0
@count:
 cpx runner
 beq @next
 lda pos,x
 cmp spot
 bne @next
 inc bonus
 cpx turn
 beq @next
 cpx runner
 bcs @next
 inc index
@next:
 inx
 cpx #4
 bne @count
 ldx index
 lda bonus
 bne :+
 ldx #3
: lda wx
 clc
 adc perchX,x
 sta wx
 lda wy
 clc
 adc perchY,x
 sta wy
 ldx runner
 lda hero,x
 sta tmp2
 asl
 asl
 asl
 adc tmp2
 adc #FIGURE0
 sta tmp2
 ldy wy
 lda #3
 sta high
@row:
 ldx wx
 lda #3
 sta width
@column:
 cpx #24
 bcs @skip
 cpy #3
 bcc @skip
 cpy #26
 bcs @skip
 lda tmp2
 jsr put
@skip:
 inc tmp2
 inx
 dec width
 bne @column
 iny
 dec high
 bne @row
 rts
perchX: .byte <-5,2,<-2,<-1
perchY: .byte <-4,<-4,<-7,<-4

target:
 ldx turn
 ldy pos,x
 lda roadY,y
 sec
 sbc #15
 sta goal
 lda roadX,y
 sec
 sbc #12
 sta goalX
 rts
moving:
 lda camX
 cmp goalX
 bne :+
 lda camera
 cmp goal
: rts
panMap:
 lda camera
 cmp goal
 beq @horizontal
 bcc :+
 dec camera
 bra @horizontal
: inc camera
@horizontal:
 lda camX
 cmp goalX
 beq :+
 bcc :++
 dec camX
: rts
: inc camX
 rts

pawn:
 lda mode
 cmp #WALK
 beq @follow
 ldx turn
 ldy pos,x
 lda roadX,y
 sec
 sbc camX
 cmp #2
 bcc @out
 cmp #23
 bcs @out
 asl
 asl
 asl
 sec
 sbc #16
 sta sx
 lda roadY,y
 sec
 sbc camera
 cmp #8
 bcc @out
 cmp #26
 bcs @out
 asl
 asl
 asl
 sec
 sbc #32
 sta sy
 bra @float
@follow:
 lda #80
 sta sx
 lda #88
 sta sy
@float:
 lda id
 asl
 asl
 asl
 asl
 sta tmp
 lda mode
 cmp #WALK
 bne @rest
 jsr moving
 beq @rest
 ; Alternate the planted foot twice per span, settling at each landing.
 lda camX
 clc
 adc camera
 lsr
 and #3
 tax
 lda gait,x
 beq @rest
 ora tmp
 sta tmp
 dec sy
@rest:
 jmp paint
@out: rts
gait: .byte 0,64,0,128

; A human can inspect the whole course, then snap back to their mask.
surveyMap:
 lda hit
 and #$b0
 beq @move
 stz survey
 jmp prompt
@move:
 lda pad
 and #15
 bne :+
 lda dirty
 bne :+
 lda survey
 cmp #2
 bne :+
 rts
: lda #2
 sta survey
 lda pad
 and #1
 beq :+
 lda camera
 beq :+
 dec camera
: lda pad
 and #2
 beq :+
 lda camera
 cmp #103
 bcs :+
 inc camera
: lda pad
 and #4
 beq :+
 lda camX
 beq :+
 dec camX
: lda pad
 and #8
 beq :+
 lda camX
 cmp #44
 bcs :+
 inc camX
: jsr board
 write 6,28,"MAP   X BACK"
 rts
