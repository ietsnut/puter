"""Original pixel designs. Compile upright art to rotated TMS Graphics II data."""
from collections import Counter
import math

out = open("build/hexmarch.inc","w")
def emit(s):
    print(s,file=out)
def data(name, values):
    emit(name+":")
    for start in range(0,len(values),16):
        emit(" .byte "+",".join(map(str,values[start:start+16])))
def bits(col):
    return sum(int(v)<<i for i,v in enumerate(col))

# Five by seven lettering, MSB on the left.
glyphs = """
00000000000000 0e11131519110e 040c040404040e 0e11010204081f 1e01010e01011e
02060a121f0202 1f10101e01011e 0608101e11110e 1f010204080808 0e11110e11110e 0e11110f01020c
0e11111f111111 1e11111e11111e 0f10101010100f 1e11111111111e 1f10101e10101f 1f10101e101010
0f10101711110f 1111111f111111 0e04040404040e 0702020212120c 11121418141211 1010101010101f
111b1515111111 11191513111111 0e11111111110e 1e11111e101010 0e11111115120d 1e11111e141211
0f10100e01011e 1f040404040404 1111111111110e 111111110a0a04 1111111515150a 11110a040a1111
11110a04040404 1f01020408101f 04040404040004 0004041f040400 0000001f000000 01010204081010
02040810080402 08040201020408 040e1504040404 04040404150e04 0e110102040004
""".split()
alphabet=" 0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ!+-/<>^v?"
assert len(glyphs)==len(alphabet)
emit('.charmap $20,0')
for n,c in enumerate(alphabet[1:],1):
    emit(f".charmap {ord(c)},{n}")
tiles=[]
def tile(rows):
    pat,clr=[],[]
    for column in zip(*rows):
        count=Counter(column)
        colors=list(count)
        if len(colors)>2:
            colors=sorted(count,key=count.get,reverse=True)[:2]
        a,b=colors[0],colors[-1]
        pat.append(bits(v==b for v in column))
        clr.append(a+16*b)
    return bytes(pat+clr)
def mark(name):
    emit(f"{name} = {len(tiles)}")
def block(pic):
    for y in range(0,len(pic),8):
        for x in range(0,len(pic[0]),8):
            yield tile([r[x:x+8] for r in pic[y:y+8]])
def art(name,rows,colors):
    mark(name)
    assert all(len(r)==len(rows[0]) for r in rows),name
    tiles.extend(block([[colors[c] for c in r] for r in rows]))
tiles.append(tile([[1]*8]*8))
mark("PAPER")
for g in glyphs:
    tiles.append(tile([[1 if n & (32>>x) else 11 for x in range(8)] for n in bytes.fromhex(g)+b'\0']))
art("SPARK",["...#....","...#....","..###...",".#####..","..###...","...#....","...#....","........"],{".":1,"#":11})
art("DOTS",["........","........","..##....","..##...."]+["........"]*4,{".":1,"#":6})
def stencil(name,rows,ink=11,bg=1):
    art(name,rows.split(),{".":bg,"#":ink})
def mirrors(name,rows,ink,bg):
    for i in range(4):
        art(name+str(i),[r[::-1] if i&1 else r for r in rows[::(-1 if i&2 else 1)]],{'.':bg,'#':ink})
mirrors("EDGE",["...#####","..#.....",".#.#####","#.##..##","#.#.##.#","#.#.##.#","#.##..##","#.######"],11,1)
mirrors("TRIM",["........","########","........","########","########","########","########","########"],11,1)
mirrors("SIDE",[".#.#####"]*8,11,1)
stencil("SUN", """
.......##.......
..#....##....#..
...#..####..#...
....##....##....
...#...##...#...
...#..####..#...
..#..######..#..
###.########.###
###.########.###
..#..######..#..
...#..####..#...
...#...##...#...
....##....##....
...#..####..#...
..#....##....#..
.......##.......""",6)
mirrors("RIM",["........","########","........","........","........","........","........","........"],11,1)
mirrors("WALL",[".#......"]*8,11,1)
common=len(tiles)
# Logo, drawn in chunky rounded strokes on two baselines.
logo=[[1]*144 for _ in range(80)]
letters=dict(H=[99,99,99,127,99,99,99], E=[127,97,96,124,96,97,127],
 X=[99,99,54,28,54,99,99],M=[99,119,127,107,99,99,99],
 A=[28,54,99,99,127,99,99],R=[126,99,99,126,108,102,99],C=[62,99,96,96,96,99,62])
for word,sx,sy,base,color in [('HEX',6,5,2,11),('MARCH',3,4,46,6)]:
    points=set()
    for i,c in enumerate(word):
        for y,n in enumerate(letters[c]):
            for x in range(7):
                if n & (64>>x):
                    for j in range(sy):
                        for k in range(sx):
                            ox=(144-len(word)*8*sx+sx)//2
                            u=ox+i*sx*8+x*sx+k
                            v=base+y*sy+j
                            if j==0 and y==0 and k==0 and x==0: continue
                            points.add((u,v))
    for dx,dy,col in [(1,3,10 if color==11 else 8),(0,0,color)]:
        for x,y in points:
            logo[y+dy][x+dx]=col
title=tiles[:]
layout=[]
for t in block(logo):
    if t not in title:title.append(t)
    layout.append(title.index(t))
data("logo",layout)

# Masks for four separately coloured sprite layers.
friends=[
(11, """p..p........p..p
p..p..p..p..p..p
pp.p.pp..pp.p.pp
.p.pp......pp.p.
.ppp..p..p..ppp.
...ppwwppwwpp...
....pwwwwwwp....
....ppwwwwpp....
....p##ww##p....
....pr#ww#rp....
.....ppwwpp.....
......pwwp......
.....#p##p#.....
....r#p##p#r....
...rr#pppp#rr...
..pppr####rppp.."""),
(5, """.....ppppp......
...pp####ppp....
..pp#pppp##pp...
..p#pp##ppp#p...
.pp###pp####pp..
.p#pp####pp##p..
.p##rw###wr##p..
pp##rr#wwrr##pp.
p#####www#####p.
p#pp#wwp##pp##p.
pp##wwp###pp#pp.
.p#wp###pp##pp..
.pppppppp##ppp..
pp##prrrpp###pp.
p##ppprpppp###pp
..pp##p##pppp..."""),
(13, """.......pp.......
......p##p......
.....p#ww#p.....
....p######p....
...p##pppp##p...
..p#pp####pp#p..
.p#p##wwww##p#p.
p#p#wwrrrrww#p#p
p#p#wr#ww#rw#p#p
.p#pww#rr#wwp#p.
..p#ppwwwwpp#p..
...p##pppp##p...
....pp####pp....
..pp##pwwp##pp..
.p###pp##pp###p.
ppppp##pp##ppppp"""),
(8, """..p..........p..
.pp..........pp.
.p#p........p#p.
.p#pppppppppp#p.
.pp#pp####pp#pp.
..pp##pppp##pp..
..p#ww####ww#p..
..p##ww##ww##p..
.p#p##pppp##p#p.
.p##p######p##p.
..p#ww#ww#ww#p..
..pp#w#ww#w#pp..
...pp######pp...
....#pppppp#....
..pp##pwwp##pp..
.pp##pp##pp##pp.""")]
sprites=[]
def sprite(pic,c):
    assert all(len(r)==16 for r in pic)
    for half in (8,0):
        for column in zip(*pic[half:half+8]):
            sprites.append(bits(v==c for v in column))
# The map figures have a different silhouette from the portrait masks.
# p = coat colour, w = ivory, r = vermilion, # = ink, . = clear.
# The seven rows below each bust are replaced in the two stride frames.
walkers = [
# Hart: branching antlers, red mantle, split ivory tabard and hooves.
("""p..p........p..p
pp.p........p.pp
.p.pp......pp.p.
..pppwwwwwwppp..
....wwwwwwww....
....w##ww##w....
.....wrwwrw.....
......w##w......
....rrrwwrrr....
...pp#rrrr#pp...
...pp#pwwp#pp...
...ww#pwwp#ww...
...r#ppwwpp#r...
..rr#pp##pp#rr..
.....pp..pp.....
....www..www....""",
"""...pp#rrrr#pp...
...pp#pwwp#ww...
...pp#pwwp###...
...wwppwwpp#r...
..rr#pp##ppprr..
.....pp..www....
....www........."""),
# Rook: swept hood, long beak, feathered sleeves and skinny talons.
("""......ppppp.....
.....pp##ppp....
....pp####ppp...
....p#rr###pp...
...pp#rr###pp...
...p#www###pp...
...www####pp....
..ww..ppppp.....
.....rrrprrrr...
....pp#rrr#pp...
...pppp#w#pppp..
..pp#pp###pp#pp.
..p##pppppp##pp.
....pp#pp#pp..p.
.....w....w.....
....ww...ww.....""",
"""....pp#rrr#ppp..
...pppp#w#pp#pp.
..pp#pp###pp..p.
..p##pppppp.....
.p..pp#pp#pp....
.....w...www....
....ww.........."""),
# Omen: a pointed cowl, a single eye, and a long flared cassock.
(""".......pp.......
......p##p......
.....p#pp#p.....
....p#wwww#p....
...p#wwrrww#p...
...p#wr##rw#p...
....p#wwww#p....
.....pp##pp.....
....pppwwppp....
...pp#prrp#pp...
..ppp#pwwp#ppp..
..pwp#p##p#pwp..
....pp#pp#pp....
...pp#pwwp#pp...
..ppppp##ppppp..
....ww....ww....""",
"""...pp#prrp#ppp..
..ppp#pwwp#pwp..
..ppp#p##p#ppp..
..pwp#ppp#pp....
...pp#pwwp#ppp..
..ppppp##pwww...
....ww.........."""),
# Grin: horns, shoulder spikes, belt, boots and an upturned tail.
("""...p........p...
..pp........pp..
..pp#pppppp#pp..
...pp######pp...
....pww##wwp....
....p######p....
....p#w##w#p....
.....pwwwwp.....
..p.ppp##ppp.p..
..ppp#pppp#ppp..
...pp#p##p#pp..p
...ww##ww##ww.pp
.....pppppp..#p.
.....pp##ppppp..
.....pp..pp.....
....ppp..ppp....""",
"""..ppp#pppp#ppp..
...pp#p##p#ww..p
...pp##ww###..pp
...wwpppppp..#p.
.....pp##ppppp..
.....pp..ppp....
....ppp.........""")]

for col,pic in friends:
    for c in "#pwr":
        sprite(pic.split(),c)
data("friends",sprites)
data("fur",[c for c,_ in friends])
sprites=[]
for pose in range(3):
    for idx,(rest,step) in enumerate(walkers):
        pic=rest.split()
        assert len(pic)==16 and len(step.split())==7
        if pose:
            legs=step.split()
            if pose==2:
                # Grin keeps the tail on the same side as the feet trade places.
                if idx==3:
                    legs=["..ppp#pppp#ppp..","...ww#p##p#pp..p","....###ww##pp.pp",
                          ".....ppppppww#p.",".....pp##ppppp..","....ppp..pp.....",".........ppp...."]
                else:
                    legs=[s[::-1] for s in legs]
            pic[9:]=legs
        for c in "#pwr":
            sprite(pic,c)
        if pose==0:
            # Other players are drawn on the tile plane. Keep the colour
            # identity of the cloak and the negative space around each limb.
            col=friends[idx][0]
            # A vertical 8-pixel strip gets black plus one ink. Tint the
            # whole strip when the mask, eye or boot needs a light accent.
            rows=[["."]*24]+[[pic[y*16//21][x*2//3] for x in range(24)] for y in range(21)]+[["."]*24]*2
            hues=[ [col]*24 for _ in range(3) ]
            def tint(band,x0,x1,ink):
                hues[band][x0:x1]=[ink]*(x1-x0)
            if idx==0:
                tint(0,8,16,15)
                tint(1,9,15,15)
                tint(1,5,8,8)
                tint(1,16,19,8)
            elif idx==1:
                tint(1,3,10,15)
                tint(2,8,10,15)
                tint(2,15,17,15)
            elif idx==2:
                tint(0,9,15,15)
                rows[7][11:14]=["#"]*3
                tint(1,11,13,15)
                tint(2,11,13,15)
            else:
                tint(1,9,11,15)
                tint(1,13,15,15)
            mark("FIGURE"+str(idx))
            tiles.extend(block([[1 if c in ".#" else hues[y//8][x] for x,c in enumerate(row)]
                                for y,row in enumerate(rows)]))
data("walkers",sprites)
sprites=[]
# Six phases of a possessed die spinning, blinking and sticking its tongue out.
for i in range(6):
    pic=[]
    angle=i*math.pi/6
    for y in range(16):
        row=""
        for x in range(16):
            u,v=x-7.5,y-7.5
            a=round(7.5+u*math.cos(angle)+v*math.sin(angle))
            b=round(7.5-u*math.sin(angle)+v*math.cos(angle))
            c="."
            if 2<=a<=13 and 2<=b<=13 and not (a in (2,13) and b in (2,13)):
                c="p" if b>=12 or a==13 else "w"
                if a in (4,5,10,11) and b in ([6] if i==2 else [5,6,7]):c="#"
                if b==9 and 5<=a<=10 or b==8 and a in (4,11):c="#"
                if 8<=a<=9 and 10<=b<=11+i%3:c="r"
            row+=c
        pic.append(row)
    for c in "#pwr":sprite(pic,c)
data("diceSprites",sprites)
sprites=[]
# Hinged wings, raised and lowered. Their inner edges meet the die.
for rows in ["""
................
.######.........
..########......
...###..####....
....####..###...
.....####..###..
.....#.###..###.
......#####..##.
.......##.###.#.
........#####.#.
..........#####.
...........####.
.............##.
................
................
................""", """
................
................
................
................
..........#####.
......####...##.
....###..####.#.
...##.####..###.
..######.####.#.
.###..#####.###.
.##.###..#####..
...###..####....
..##...###......
......##........
................
................"""]:
    pic=rows.split()
    sprite(pic,"#")
    sprite([line[::-1] for line in pic],"#")
data("wings",sprites)
sprites=[]
for radius in (1,0):
    sprite(["".join("#" if abs(x-7)+abs(y-7)<=radius else "." for x in range(16)) for y in range(16)],"#")
data("sparks",sprites)
for name,color in [('BAR',14),('ZONE',3)]:
    art(name,["........"]+["#######."]*6+["........"],{'.':11,'#':color})
for opening in (False,True):
    pic=[]
    for y in range(16):
        row=[]
        for x in range(16):
            a,b=x*2-15,y*2-11
            v=11
            if abs(a)<=1 and b>=0:v=12
            if ((abs(a)-6)**2+(b-14)**2<21 and (abs(a)+b>16)):v=3
            if opening:
                if any((a-7*math.cos(i*math.pi/3))**2+(b-7*math.sin(i*math.pi/3))**2<26 for i in range(6)): v=6
                if a*a+b*b<31:v=1
            elif (a*a*2+(b-2)**2)<44:v=3
            row.append(v)
        pic.append(row)
    mark("FLOWER" if opening else "BUD")
    tiles.extend(block(pic))
stencil("PINE","""
.......#........
.......##.......
......###.......
.....####.......
......####......
.....######.....
....#######.....
......####......
.....######.....
....###.####....
...####.#####...
.....#####......
....###.####....
...####.#####...
..####..######..
.###.####.#####.
....###.####....
...####.#####...
..####..######..
.####...#######.
###...####...###
.......##.......
.......##.......
.....######.....""",12)
stencil("GRAVE","""
......####......
.....#....#.....
.....#....#.....
..####....####..
.#............#.
.#...######...#.
..####....####..
.....#....#.....
.....#....#.....
.....#....#.....
.....#....#.....
....##....##....
..###########...
.#############..
###..###...####.
................""",14)
stencil("CANDLE","""
........
....#...
...##...
..####..
..####..
...##...
........
..####..
..#.##..
..#.##..
..####..
..####..
..####..
.######.
...##...
..####..
...##...
...##...
..####..
...##...
...##...
..####..
.######.
########""",6,11)
stencil("SEAL","""
.......##.......
......####......
.....##..##.....
.####......####.
..##...##...##..
..#..######..#..
..#.#..##..#.#..
.#.#..####..#.#.
.#.#..####..#.#.
..#.#..##..#.#..
..#..######..#..
..##...##...##..
.####......####.
.....##..##.....
......####......
.......##.......""",6,11)
stencil("FILIGREE","""
..####..
.#....#.
#..##..#
..#..#..
##....##
...##...
..#..#..
##....##""",1,11)
stencil("RULE","""........ ........ ...##... ###..### ...##... ........ ........ ........""",6,11)
stencil("SKULL","""
....########....
..############..
.##############.
.##############.
################
###....##....###
###....##....###
###....##....###
.##############.
..#####..#####..
....###..###....
....########....
....#.####.#....
....#.####.#....
................
................""",14)
stencil("SIGIL","""
...##...
.######.
##.##.##
#..##..#
#..##..#
##.##.##
.######.
...##...""",8)
mirrors("OVAL",["......##","....##..","...#..##","..#.####",".#.#####",".#.#####","#.######","#.######"],1,11)
# Upright pixels. Ground level lies below the top face, exposing the front wall.
def platform():
    pic=[]
    for y in range(40):
        line=[]
        for x in range(48):
            d=min(x,47-x)
            # A broad cut stone with one lit lip and a single shaded riser.
            top=max(1,10-d)
            bottom=min(27,18+d)
            ink=1
            if top<=y<=bottom:
                ink=14
            elif bottom+1<y<=bottom+7:
                ink=10 if y>=24 else 14
            line.append(ink)
        pic.append(line)
    mark("STONE")
    tiles.extend(block(pic))
platform()

for name,col,sym in [
 ("PLAIN",14,["........"]*8),
 ("STAR",11,["...##...","...##...","########",".######.","..####..","..####..",".##..##.",".#....#."]),
 ("BOOST",3,["...##...","..####..",".######.","##.##.##","...##...","...##...","...##...","........"]),
 ("STORM",8,["...##...","...##...","...##...","...##...","##.##.##",".######.","..####..","...##..."]),
 ("GOAL",15,["##..##.."]*2+["..##..##"]*2+["##..##.."]*2+["..##..##"]*2)]:
    art(name,["".join(v*2 for v in r) for r in sym for _ in range(2)],{".":col,"#":1})
    if name!="PLAIN":
        mark("FILL"+name)
        tiles.append(tile([[col]*8]*8))
stencil("SPAN","""
........
........
........
........
#######.
#######.
#######.
#######.
#######.
#######.
#######.
........
########
........
........
........""",10)
stencil("STAIRS","""
.##############.
.##############.
................
................
.##############.
.##############.
................
................""",10)
# Hatched evergreens and branching roots.
wood=[]
for y in range(40):
    row=[]
    for x in range(32):
        d=abs(x-15)
        on=(d<2 and 28<=y<=37) or (y>34 and y==35+d//3 and d<12)
        for t,r in [(0,6),(6,9),(12,12),(18,15)]:
            if 0<=y-t<=13 and d<=(y-t)*r//13 and y-t>=d//3 and (y-t<10 or d>(y-t-10)*r//5):
                on= (x<16 and (y+x//3)%5!=1) or (x>=16 and (y-x//3)%5==2) or d<2 or d==(y-t)*r//13
        row.append(12 if on else 1)
    wood.append(row)
mark("FIR")
tiles.extend(block(wood))
# Ruined arch. Gold keystone, red inner gate, two stone piers.
arch=[]
for y in range(40):
    row=[]
    for x in range(32):
        d=min(x,31-x)
        c=1
        if y<16:
            if y>=14-d and (y+d not in (16,20)):c=10 if d>=11 else 14
        elif d<8:
            if y in (16,18,35,37,38) or (1<=d<=6 and d!=4 and 20<=y<=33):c=14
        elif y<37 and (d==9 or (d%3==0 and y>24-d//2)):c=6
        row.append(c)
    arch.append(row)
mark("ARCH")
tiles.extend(block(arch))
stencil("FLAME","""
....#...
...##...
..###.#.
.######.
.##.###.
..#..#..
........
.######.
..####..
...##...
...##...
..####..
...##...
...##...
..####..
.######.""",8)
stencil("TUFT","""
........
........
......#.
..#..#..
#.#.#..#
.#.#..#.
..####..
........""",12)
stencil("DUST","""
........
........
..#.....
........
......#.
.....#..
........
........""",10)

# Inlay in the central plank of the walkway indicates travel direction.
for name,sign in [("EAST",1),("WEST",-1)]:
    rows=["........"]*4+["##..###.","###..##.","####..#.","#####..#","####..#.","###..##.","##..###.","........","########"]+["........"]*3
    art(name,[r[::sign] for r in rows],{'.':1,'#':11})
stencil("PEBBLES","""
........
...###..
..#...#.
..####..
........
.##...#.
........
........""",14)
stencil("CROSS","""
...##...
...##...
.######.
...##...
...##...
...##...
...##...
..####..""",10)
stencil("EMBER","""
........
...#....
..###...
.#.#.#..
..###...
...#....
........
........""",6)

print("Tiles",len(tiles),"Title",len(title))
assert max(len(title),len(tiles))<=256
for name,bank in [('base',tiles),('extra',title[common:])]:
    data(name+"Pat",list(b''.join(t[:8] for t in bank)))
    data(name+"Col",list(b''.join(t[8:] for t in bank)))
emit(f"COMMON = {common*8}")
emit(f"BASELEN = {len(tiles)*8}")
emit(f"EXTRALEN = {(len(title)-common)*8}")
data("freqLo",[round(111861/(261.63*2**(n/12)))%256 for n in range(36)])
data("freqHi",[round(111861/(261.63*2**(n/12)))//256 for n in range(36)])
