.setcpu "65C02"
VD = $7f10
VC = $7f11
AY = $7f40
AW = $7f41
AR = $7f42
screen = $200
track = $1000
sat = $800
TITLE=0
DRAFT=1
READY=2
ROLL=3
WALK=4
NEWS=5
INTRO=6
PLAY=7
RESULT=8
WIN=9
INFO=10
.segment "ZEROPAGE"
ptr: .res 2
src: .res 2
paper: .res 1
width: .res 1
high: .res 1
origin: .res 1
row: .res 1
tmp: .res 1
tmp2: .res 1
mode: .res 1
timer: .res 1
frame: .res 1
dirty: .res 1
pad: .res 1
hit: .res 1
seed: .res 2
people: .res 1
turn: .res 1
hero: .res 4
pos: .res 4
used: .res 4
focus: .res 1
small: .res 1
die: .res 1
steps: .res 1
distance: .res 1
event: .res 1
bonus: .res 1
trial: .res 1
won: .res 1
index: .res 1
sequence: .res 4
runner: .res 1
spot: .res 1
sx: .res 1
sy: .res 1
id: .res 1
slen: .res 1
music: .res 1
beat: .res 1
fade: .res 1
effect: .res 1
life: .res 1
power: .res 1
direction: .res 1
phase: .res 1
camera: .res 1
goal: .res 1
.include "engine.inc"
ping:
 sta effect
 lda #10
 sta life
 rts
audio:
 lda beat
 bne @decay
 lda #18
 sta beat
 ldx music
 lda melody,x
 beq :+
 tay
 stz AY
 lda freqLo,y
 sta AW
 lda #1
 sta AY
 lda freqHi,y
 sta AW
 lda #8
 sta fade
: txa
 and #3
 bne :+
 txa
 lsr
 lsr
 tax
 ldy bass,x
 lda #2
 sta AY
 lda freqLo,y
 asl
 sta AW
 lda #3
 sta AY
 lda freqHi,y
 rol
 sta AW
 lda #9
 sta AY
 lda #6
 sta AW
: inc music
 lda music
 and #63
 sta music
@decay:
 dec beat
 lda beat
 cmp #4
 bne :+
 lda #9
 sta AY
 stz AW
: lda #8
 sta AY
 lda fade
 sta AW
 beq :+
 lda frame
 and #1
 beq :+
 dec fade
: lda #10
 sta AY
 lda life
 sta AW
 beq :+
 dec life
 ldy effect
 lda #4
 sta AY
 lda freqLo,y
 sta AW
 lda #5
 sta AY
 lda freqHi,y
 sta AW
 lda life
 and #3
 bne :+
 inc effect
 inc effect
: rts

logic:
 lda mode
 asl
 tax
 jmp (handlers,x)
handlers:
 .word menu,choose,ready,rolling,walking,notice,brief,playing,result,victory,inspect
menu:
 lda timer
 beq @normal
 lda hit
 and #$b0
 bne :+
 rts
:
 jmp splash
@normal:
 lda hit
 and #12
 beq :+
 jsr change
 jmp count
: lda hit
 and #32
 beq :+
 jmp help
: lda hit
 and #$90
 bne :+
 rts
:
 jsr blank
 send basePat+COMMON,COMMON,BASELEN-COMMON
 send baseCol+COMMON,$2000+COMMON,BASELEN-COMMON
 stz turn
 stz focus
 stz trial
 ldx #3
: stz pos,x
 stz used,x
 dex
 bpl :-
 inc mode
 lda #24
 jsr ping
 jmp card
change:
 lda hit
 and #8
 beq @less
 inc people
 lda people
 cmp #5
 bcc click
 lda #1
 sta people
 bra click
@less:
 dec people
 bne click
 lda #4
 sta people
click:
 lda #19
 jmp ping
help:
 inc timer
 jsr clear
 ldy #4
 lda #24
 jsr panel
 write 5,6,"FIRST TO 44"
 write 5,9,"PASS THE PAD"
 write 5,11,"< >   DIE"
 write 5,13,"X     ROLL"
 write 5,15,"^ v   MAP"
 write 5,18,"^ +2    v -2"
 write 5,20,"STAR  TRY +4"
 write 9,25,"X BACK"
 rts

; Draft clockwise. Taken cards drop out of the deck.
choose:
 lda hit
 and #12
 beq @take
 jsr cycle
 jsr click
 jmp card
@take:
 lda hit
 and #$90
 beq @out
 lda #27
 jsr ping
@pick:
 ldx turn
 lda focus
 sta hero,x
 tax
 inc used,x
 inc turn
 lda turn
 cmp #4
 bne :+
 stz turn
 lda #89
 sta camera
 lda #2
 sta camX
 jsr buildTrack
 jmp newTurn
: jsr cycle
 lda turn
 cmp people
 bcs @pick
 jmp card
@out: rts
cycle:
 lda hit
 and #4
 beq :+
 dec focus
 dec focus
: inc focus
 lda focus
 and #3
 sta focus
 tax
 lda used,x
 bne cycle
 rts
names:
 .byte "HART",255,0,"ROOK",255,0,"OMEN",255,0,"GRIN",255,0
name:
 sta tmp
 asl
 adc tmp
 asl
 clc
 adc #<names
 sta src
 lda #>names
 adc #0
 sta src+1
 jmp label
card:
 jsr sky
cardBody:
 ldy #5
 lda #20
 jsr panel
 ldx #9
@inset:
 ldy #7
: lda #0
 jsr put
 iny
 cpy #11
 bne :-
 ldy #6
 lda #RIM0
 jsr put
 ldy #11
 lda #RIM2
 jsr put
 inx
 cpx #15
 bne @inset
 ldy #7
: ldx #8
 lda #WALL0
 jsr put
 ldx #15
 lda #WALL1
 jsr put
 iny
 cpy #11
 bne :-
 stamp 8,6,OVAL0
 stamp 15,6,OVAL1
 stamp 8,11,OVAL2
 stamp 15,11,OVAL3
 at 10,13
 lda focus
 jsr name
 lda mode
 cmp #INFO
 beq :+
 stamp 3,10,PAPER+41
 stamp 20,10,PAPER+42
: patch 5,8,CANDLE,1,3
 patch 18,8,CANDLE,1,3
 patch 3,6,SEAL,2,2
 patch 19,6,SEAL,2,2
 stamp 3,19,FILIGREE
 stamp 20,19,FILIGREE
 stamp 2,23,FILIGREE
 stamp 21,23,FILIGREE
 stamp 8,13,FILIGREE
 stamp 15,13,FILIGREE
 ldx #3
: ldy #15
 lda #RULE
 jsr put
 inx
 cpx #21
 bne :-
 lda focus
 bne :+
 write 6,19,"ROLL 1 AS 4"
 jmp cardDone
: cmp #1
 bne :+
 write 6,19,"+2 ON 5 OR 6"
 jmp cardDone
: cmp #2
 bne :+
 write 5,19,"LAST ALONE +2"
 jmp cardDone
: write 6,19,"CURSE TO +2"
cardDone:
 ldy #26
 lda #5
 jsr panel
 lda mode
 cmp #INFO
 bne :+
 write 9,28,"Z BACK"
 rts
: write 4,28,"P   < >   X PICK"
 at 5,28
 lda turn
 inc
 jmp number

.include "map.inc"

actor:
 lda mode
 cmp #ROLL
 bne :+
 jmp demon
: ldx turn
 lda hero,x
 sta id
 lda mode
 cmp #INFO
 beq :+
 cmp #DRAFT
 bne @race
:
 lda focus
 sta id
 lda #55
 bra @big
@race:
 cmp #INTRO
 bcs :+
 jmp pawn
:
 lda #32
@big:
 sta sy
 lda frame
 jsr bob
 adc sy
 sta sy
 lda #80
 sta sx
 jmp friend
newTurn:
 stz survey
 jsr target
 stz small
 lda #READY
 sta mode
 lda #44
 sta timer
prompt:
 jsr board
 jsr moving
 beq :+
 patch 11,27,SEAL,2,2
 rts
:
 write 3,27,"<  1-6  >"
 lda small
 beq :+
 stamp 8,27,PAPER+4
: lda turn
 cmp people
 bcs :+
 write 14,27,"X ROLL"
 write 4,29,"Z CARD    ^ MAP"
 rts
: patch 15,27,SEAL,2,2
 rts
ready:
 lda survey
 beq :+
 jmp surveyMap
: jsr moving
 beq :+
 jsr panMap
 jmp prompt
: lda turn
 cmp people
 bcc @human
 dec timer
 beq startRoll
 rts
@human:
 lda hit
 and #3
 beq :+
 inc survey
 jmp surveyMap
: lda hit
 and #32
 beq :+
 lda #INFO
 sta mode
 ldx turn
 lda hero,x
 sta focus
 jmp card
: lda hit
 and #12
 beq :+
 lda small
 eor #1
 sta small
 jsr click
 jmp prompt
: lda hit
 and #$90
 bne startRoll
 rts
startRoll:
 inc mode
 lda #64
 sta timer
 stz power
 stz event
 stz direction
 stz spin
 jsr sky
castDecor:
 patch 1,9,SUN,2,2
 patch 21,9,SUN,2,2
 patch 11,17,SKULL,2,2
 stamp 6,5,SIGIL
 stamp 17,5,SIGIL
 stamp 6,15,SIGIL
 stamp 17,15,SIGIL
 ldy #22
 lda #6
 jsr panel
 lda small
 bne :+
 write 8,24,"FATE DIE"
 bra castDone
: write 8,24,"IMP DIE"
castDone:
 patch 17,24,SEAL,2,2
 stamp 4,24,PAPER+46-1
 rts
inspect:
 lda hit
 and #$b0
 beq :+
 lda #READY
 sta mode
 jmp prompt
: rts

demon:
 lda timer
 lsr
 lsr
 and #15
 tax
 lda arc,x
 sta sy
 lda swing,x
 sta sx
 lda spin
 asl
 asl
 asl
 asl
 clc
 adc #64
 sta tmp
 lda #1
 jsr layer
 lda #10
 jsr layer
 lda #11
 ldx small
 beq :+
 lda #13
: jsr layer
 lda #8
 jsr layer
 lda timer
 and #8
 clc
 adc #160
 sta tmp
 lda sx
 sec
 sbc #32
 sta sx
 lda #14
 jsr layer
 lda sx
 clc
 adc #64
 sta sx
 lda #14
 jmp layer
arc: .byte 84,89,82,74,68,64,62,61,60,61,62,64,68,74,82,89
swing: .byte 80,84,89,93,94,93,89,84,80,76,71,67,66,67,71,76
rolling:
 dec timer
 beq settle
 lda timer
 and #3
 bne noRoll
 inc spin
 lda spin
 cmp #6
 bne :+
 stz spin
: jsr rand
@sample:
 cmp #252
 bcc :+
 jsr rand
 bra @sample
: cmp #6
 bcc :+
 sbc #6
 bra :-
: ldx small
 beq :+
 cmp #3
 bcc :+
 sbc #3
: inc
 sta die
 inc dirty
 lda spin
 asl
 adc #9
 jsr ping
 jmp showDie
noRoll:
 rts
showDie:
 at 4,27
 lda mode
 cmp #ROLL
 bne :+
 ldy #24
: lda die
 jmp number
settle:
 lda die
 sta steps
 ldx turn
 lda hero,x
 beq @hart
 cmp #1
 beq @rook
 cmp #2
 bne @go
 lda pos,x
 ldx #3
@last:
 cpx turn
 beq @skip
 cmp pos,x
 bcs @go
@skip:
 dex
 bpl @last
 bra @extra
@rook:
 lda die
 cmp #5
 bcc @go
 bra @extra
@hart:
 lda die
 cmp #1
 bne @go
 inc steps
@extra:
 inc steps
 inc steps
 inc power
@go:
 lda steps
 sta distance
 lda #22
 jsr ping
 lda #32
 sta timer
 inc mode
 jmp travel

travel:
 jsr board
 lda event
 bne travelSpecial
 jsr showDie
 write 8,27,"MOVE"
 at 14,27
 lda distance
 jsr number
 lda power
 beq :++
 write 7,29,"CARD +"
 lda #2
 ldx turn
 ldy hero,x
 bne :+
 inc
: ldx #13
 ldy #29
 jsr number
: rts
travelSpecial:
 jmp story
walking:
 jsr moving
 beq :+
 jsr panMap
 jmp travel
: dec timer
 bne @out
 lda steps
 beq land
 ldx turn
 lda direction
 beq :+
 dec pos,x
 bra @step
: inc pos,x
@step:
 jsr target
 dec steps
 lda pos,x
 cmp #44
 bne :+
 stz steps
: lda #4
 sta timer
 lda steps
 eor #15
 clc
 adc #10
 jsr ping
 jmp travel
@out: rts
land:
 ldx turn
 ldy pos,x
 cpy #44
 bne :+
 jmp champion
: lda event
 beq :+
 jmp advance
: lda road,y
 cmp #STAR
 bne :+
 jmp challenge
: cmp #PLAIN
 bne :+
 jmp advance
: inc mode
 lda #52
 sta timer
 lda #2
 sta steps
 sta event
 lda road,y
 cmp #BOOST
 beq @up
 lda hero,x
 cmp #3
 beq @coat
 inc direction
 lda #5
 jsr ping
 bra @draw
@coat:
 inc power
 lda #3
 sta event
 bra :+
@up:
 dec event
: lda #28
 jsr ping
@draw:
 jsr board
story:
 lda event
 cmp #1
 bne :+
 write 5,28,"ASCEND    +2"
 rts
: cmp #2
 bne :+
 write 5,28,"CURSE     -2"
 rts
: cmp #3
 bne :+
 write 5,28,"BLOOD PACT +2"
 rts
: write 5,28,"RITE WON  +4"
 rts
notice:
 dec timer
 bne :+
 lda #WALK
 sta mode
 inc timer
: rts
advance:
 inc turn
 lda turn
 and #3
 sta turn
 jmp newTurn

; A star offers one of three events. Bonus movement never chains.
challenge:
 lda #INTRO
 sta mode
 lda #70
 sta timer
 inc trial
 lda trial
 cmp #3
 bcc :+
 stz trial
: lda #29
 jsr ping
 jsr arena

 lda turn
 cmp people
 bcs :+
 write 6,21,"X START  +4"
 rts
: write 10,21,"CPU"
 rts
arena:
 jsr sky

 patch 4,5,SUN,2,2
 patch 18,5,SUN,2,2
 ldy #10
 lda #15
 jsr panel
 stamp 3,12,FILIGREE
 stamp 20,12,FILIGREE
 ldx #3
: ldy #17
 lda #RULE
 jsr put
 inx
 cpx #21
 bne :-
 lda mode
 cmp #RESULT
 bne :+
 rts
: lda trial
 beq petal
 cmp #1
 beq aim
 write 6,12,"ECHO RITUAL"
 write 5,15,"REPEAT ARROWS"
 rts
aim:
 write 7,12,"SOUL SNARE"
 write 7,15,"X ON GREEN"
 rts
petal:
 write 6,12,"GRAVE BLOOM"
 write 7,15,"X AT BLOOM"
 rts
brief:
 lda turn
 cmp people
 bcc @human
 dec timer
 bne briefOut
 jsr rand
 cmp #144
 bcs :+
 jmp success
: jmp miss
@human:
 lda hit
 and #$90
 beq briefOut
 inc mode
 jsr arena
 stz phase
 stz index
 stz cursor
 lda trial
 beq plant
 cmp #1
 beq slider
 ldx #3
: phx
 jsr rand
 and #3
 plx
 sta sequence,x
 dex
 bpl :-
 lda #120
 sta timer
 write 8,22,"REMEMBER"
 ldx #0
: stx index
 lda sequence,x
 jsr arrow
 ldx index
 inx
 cpx #4
 bne :-
 stz index
briefOut: rts
plant:
 jsr rand
 and #127
 clc
 adc #64
 sta timer
 patch 11,19,BUD,2,2
 rts
slider:
 lda #1
 sta speed
 jsr rand
 and #15
 sta cursor
 jmp meter
playing:
 lda trial
 beq growing
 cmp #1
 beq slide
 jmp repeatArrows
growing:
 lda phase
 bne @open
 lda hit
 and #$10
 beq :+
 jmp miss
: dec timer
 bne @out
 inc phase
 lda #26
 sta timer
 lda #24
 jsr ping
 inc dirty
 patch 11,19,FLOWER,2,2
 rts
@open:
 lda hit
 and #$10
 beq :+
 jmp success
: dec timer
 bne @out
 jmp miss
@out: rts
slide:
 lda hit
 and #$10
 beq @move
 lda cursor
 cmp #7
 bcc @bad
 cmp #10
 bcs @bad
 jmp success
@bad: jmp miss
@move:
 lda frame
 and #3
 bne meterOut
 lda cursor
 bne :+
 lda #1
 sta speed
: cmp #16
 bne :+
 lda #255
 sta speed
: lda cursor
 clc
 adc speed
 sta cursor
meter:
 inc dirty
 ldx #4
@fill:
 ldy #20
 lda #BAR
 cpx #11
 bcc :+
 cpx #14
 bcs :+
 lda #ZONE
: jsr put
 iny
 lda #PAPER
 jsr put
 inx
 cpx #21
 bne @fill
 lda cursor
 clc
 adc #4
 tax
 ldy #21
 lda #PAPER+43
 jsr put
meterOut:
 rts
arrow:
 clc
 adc #PAPER+41
 pha
 lda index
 asl
 asl
 adc #5
 tax
 ldy #19
 pla
 jmp put
buttons: .byte 4,8,1,2
repeatArrows:
 lda phase
 bne echoInput
 dec timer
 bne echoOut
 inc phase
 inc dirty
 write 5,19,"             "
 write 8,22,"YOUR GO!"
 jmp click
echoInput:
 lda hit
 and #15
 beq echoOut
 ldx index
 ldy sequence,x
 cmp buttons,y
 bne miss
 inc dirty
 tya
 jsr arrow
 inc index
 lda index
 cmp #4
 beq success
 jmp click
echoOut: rts

miss:
 stz won
 lda #3
 jsr ping
 bra report
success:
 lda #1
 sta won
 lda #29
 jsr ping
report:
 lda #RESULT
 sta mode
 lda #72
 sta timer
 jsr arena
 lda won
 beq :+
 write 8,12,"VICTORY"
 patch 11,14,SEAL,2,2
 write 11,20,"+4"
 rts
: write 10,12,"MISS"
 write 11,20,"+0"
 rts
result:
 dec timer
 beq :+
 rts
: lda won
 bne :+
 jmp advance
: lda #4
 sta event
 sta steps
 lda #WALK
 sta mode
 lda #22
 sta timer
 jmp travel

champion:
 lda #WIN
 sta mode
 stz music
 stz beat
 lda #30
 jsr ping
 jsr sky

 patch 5,5,SKULL,2,2
 patch 17,5,SKULL,2,2
 ldy #10
 lda #20
 jsr panel
 stamp 3,12,FILIGREE
 stamp 20,12,FILIGREE
 write 12,12,"WINS"
 ldx #3
: ldy #14
 lda #RULE
 jsr put
 inx
 cpx #21
 bne :-
 ldx turn
 lda hero,x
 at 7,12
 jsr name
 stz runner
@sort:
 ldx runner
 stz index
 ldy #0
@rank:
 lda pos,x
 cmp pos,y
 bcc @higher
 bne @next
 tya
 cmp runner
 bcs @next
@higher:
 inc index
@next:
 iny
 cpy #4
 bne @rank
 ldy index
 txa
 sta ranks,y
 inc runner
 cpx #3
 bne @sort
 stz runner
@list:
 lda runner
 asl
 clc
 adc #16
 sta sy
 tay
 ldx #3
 lda runner
 inc
 jsr number
 ldx runner
 lda ranks,x
 sta spot
 cmp people
 bcs @bot
 ldx #6
 lda #PAPER+26
 jsr put
 inx
 lda spot
 inc
 jsr number
 bra @identity
@bot:
 ldx #6
 lda #PAPER+13
 jsr put
 inx
 lda #PAPER+26
 jsr put
 inx
 lda #PAPER+31
 jsr put
@identity:
 ldx spot
 lda hero,x
 ldx #10
 jsr name
 ldy sy
 ldx spot
 lda pos,x
 ldx #0
: cmp #10
 bcc :+
 sbc #10
 inx
 bra :-
: pha
 txa
 ldx #18
 jsr number
 pla
 inx
 jsr number
 inc runner
 lda runner
 cmp #4
 bne @list
 write 8,27,"X AGAIN"
 lda #60
 sta timer
 rts
victory:
 lda timer
 beq :+
 dec timer
 rts
: lda hit
 and #$90
 beq :+
 jmp splash
: rts

.segment "VECTORS"
.word reset,reset,reset
