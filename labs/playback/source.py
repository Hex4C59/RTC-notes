"""Deterministic test-only YUV420p and short PCM measurement pulses. No devices."""
import argparse
import math
import struct
from pathlib import Path

W,H=160,96
SAMPLES=48000
RATE=25
FRAME_BYTES=W*H*3//2
COUNT=50
FLASHES=(10,35)
DIGITS=(
 ("111","101","101","101","111"),("010","110","010","010","111"),
 ("111","001","111","100","111"),("111","001","111","001","111"),
 ("101","101","111","001","001"),("111","100","111","001","111"),
 ("111","100","111","101","111"),("111","001","010","010","010"),
 ("111","101","111","101","111"),("111","101","111","001","111"))

def picture(index):
    y=bytearray([16])*(W*H)
    def block(x0,y0,width,height,value):
        line=bytes([value])*width
        for row in range(y0,y0+height):
            i=row*W+x0
            y[i:i+width]=line
    # The top eight cells store the id, most significant bit first.
    for pos in range(8):
        block(16+pos*16,8,14,14,235 if index&(128>>pos) else 32)
    for k,char in enumerate(f"{index:02d}"):
        for row,line in enumerate(DIGITS[int(char)]):
            for col,bit in enumerate(line):
                if bit=="1":block(45+40*k+10*col,28+10*row,10,10,210)
    block(8,82,144,8,235 if index in FLASHES else 32)
    return bytes(y)+bytes([128])*(W*H//2)

def identify(pixels):
    if len(pixels)<W*H: raise ValueError("short luma")
    number=0
    for pos in range(8):
        v=pixels[14*W+23+16*pos]
        if 90<v<175:raise ValueError(f"ambiguous bit {pos}")
        number=(number<<1)|int(v>=175)
    return number, pixels[85*W+80]>175

def audio(offset=0,drift=0):
    starts=[frame*1000//RATE+offset+i*drift for i,frame in enumerate(FLASHES)]
    if any(t<0 or t+20>2000 for t in starts) or starts[1]<starts[0]+120:
        raise ValueError("require two complete 20 ms pulses in two seconds, starts at least 120 ms apart")
    pcm=bytearray(2*SAMPLES*2)
    for ms in starts:
        start=ms*SAMPLES//1000
        for n in range(SAMPLES*20//1000):
            value=round(9000*math.cos(2*math.pi*1000*n/SAMPLES))
            struct.pack_into("<h",pcm,2*(start+n),value)
    return bytes(pcm)

def onsets(pcm,threshold=4000):
    starts=[]
    previous=-2*SAMPLES
    for n,(value,) in enumerate(struct.iter_unpack("<h",pcm)):
        if abs(value)<threshold:continue
        if n-previous>SAMPLES//10: starts.append(n)
        previous=n
    return starts

def raw(root,offset=0,drift=0):
    pulse=audio(offset,drift)
    root.mkdir(parents=True,exist_ok=False)
    with (root/"ids.yuv").open("xb") as out:
        for i in range(COUNT):out.write(picture(i))
    with (root/"pulse.pcm").open("xb") as out:out.write(pulse)
    # A portable greyscale image for manual inspection, no external image library.
    with (root/"frame10.pgm").open("xb") as out:
        out.write(f"P5\n{W} {H}\n255\n".encode("ascii"))
        out.write(picture(10)[:W*H])

if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("--out",type=Path,required=True)
    ap.add_argument("--offset",type=int,default=0,help="all pulse starts, milliseconds later")
    ap.add_argument("--drift",type=int,default=0,help="additional shift for second pulse only, ms")
    args=ap.parse_args()
    raw(args.out,args.offset,args.drift)
    print("frames",COUNT,"size",FRAME_BYTES,"pulse_samples",onsets((args.out/"pulse.pcm").read_bytes()))
