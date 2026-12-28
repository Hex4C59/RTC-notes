"""A small local conversion test. Read raw output; never open a camera or window."""
import subprocess

def run(image,matrix,range_="tv"):
    cmd=["ffmpeg","-nostdin","-v","error","-f","rawvideo","-pixel_format","yuv420p",
         "-video_size","32x16","-framerate","1","-i","pipe:0","-frames:v","1",
         "-vf",f"scale=in_color_matrix={matrix}:in_range={range_}:out_range=pc,format=rgb24",
         "-threads","1","-f","rawvideo","pipe:1"]
    raw=subprocess.run(cmd,input=image,stdout=subprocess.PIPE,check=True,timeout=15).stdout
    if len(raw)!=32*16*3:raise ValueError("wrong output size")
    rgb=tuple(raw[(8*32+16)*3:(8*32+16)*3+3])
    print(matrix,range_,rgb)
    return rgb

def main():
    n=32*16
    def patch(y,u,v):return bytes([y])*n+bytes([u])*(n//4)+bytes([v])*(n//4)
    def check_rgb(actual,target):
        if max(abs(a-b) for a,b in zip(actual,target))>4:
            raise ValueError(f"unexpected centre pixel {actual} target near {target}")
    check_rgb(run(patch(81,90,240),"bt601"),(254,0,0))
    check_rgb(run(patch(81,90,240),"bt709"),(255,24,0))
    check_rgb(run(patch(16,128,128),"bt601"),(0,0,0))
    check_rgb(run(patch(16,128,128),"bt601","pc"),(16,16,16))
    print("PASS centre pixels, tolerance=4")
if __name__=="__main__":main()
