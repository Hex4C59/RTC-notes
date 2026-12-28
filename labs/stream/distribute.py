"""Short, synthetic single-stream distribution. No external clients, devices or public ports."""
import argparse
from contextlib import contextmanager
import http.client
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import threading
import time

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"playback"))
from source import raw,identify,FRAME_BYTES
from media import verify,call,version

def ff(root,*args):
    return call(["ffmpeg","-v","error","-nostdin","-n",*args],root)

def create(root,gop):
    raw(root)
    ff(root,"-f","rawvideo","-pixel_format","yuv420p","-video_size","160x96","-framerate","25",
       "-i","ids.yuv","-f","s16le","-ar","48000","-ac","1","-i","pulse.pcm",
       "-c:v","libx264","-crf","14","-threads:v","1","-g",str(gop),"-bf","2",
       "-x264-params",f"keyint={gop}:min-keyint={gop}:scenecut=0:open-gop=0:b-adapt=0",
       "-c:a","aac","-b:a","48k","-ar","48000","-f","flv","source.flv")
    ff(root,"-i","source.flv","-map","0:v:0","-map","0:a:0","-c","copy","-f","hls",
       "-hls_time","1","-hls_list_size","0","-hls_segment_filename","part%02d.ts",
       "-hls_flags","independent_segments+temp_file","live.m3u8")

def inspect_flv(stream):
    """Only the baseline one AVC / one AAC stream produced by create()."""
    def get(i,n):
        if i+n>len(stream): raise ValueError("incomplete FLV field")
        return int.from_bytes(stream[i:i+n],"big")
    if stream[:4]!=b"FLV\x01" or get(5,4)!=9 or get(9,4)!=0:raise ValueError("fixture header")
    items=[]
    pos=13
    while pos<len(stream):
        tag=get(pos,1)
        length=get(pos+1,3)
        stamp=get(pos+4,3)+(get(pos+7,1)<<24)
        begin=pos+11
        end=begin+length
        if end+4>len(stream):raise ValueError("incomplete FLV tag")
        if get(end,4)!=11+length:raise ValueError("PreviousTagSize mismatch")
        body=stream[begin:end]
        row={"offset":pos,"type":tag,"data_B":length,"dts_ms":stamp}
        if tag==9:
            if len(body)<5 or body[0]&15!=7:raise ValueError("not baseline AVC")
            row["avc_type"]=body[1]
            row["key_flag"]=body[0]>>4==1
            row["composition_ms"]=int.from_bytes(body[2:5],"big",signed=True)
            if body[1]==1:row["pts_ms"]=stamp+row["composition_ms"]
        elif tag==8:
            if len(body)<2 or body[0]>>4!=10:raise ValueError("not AAC")
            row["aac_type"]=body[1]
        items.append(row)
        pos=end+4
    for label in ("avc_type","aac_type"):
        kinds=[r[label] for r in items if label in r]
        if len(kinds)<2 or kinds[0]!=0 or 1 not in kinds:raise ValueError("configuration missing "+label)
    return items

def decoded(root,name,expected,kind=None):
    opts=["-f",kind] if kind else []
    data=ff(root,*opts,"-i",name,"-map","0:v:0","-an","-fps_mode","passthrough","-threads","1",
            "-pix_fmt","yuv420p","-f","rawvideo","pipe:1")
    ids=[identify(data[i:i+FRAME_BYTES])[0] for i in range(0,len(data),FRAME_BYTES)]
    verify(len(data)%FRAME_BYTES==0 and ids==list(expected),f"decoded IDs {ids}")
    return ids

@contextmanager
def http_source(files,withhold):
    class Local(BaseHTTPRequestHandler):
        protocol_version="HTTP/1.1"
        def log_message(self,*args):pass
        def do_GET(self):
            data=files.get(self.path)
            if data is None or self.path in withhold:
                self.send_error(404)
                return
            self.send_response(200)
            kind=("video/x-flv" if self.path.endswith(".flv") else
                  "video/mp2t" if self.path.endswith(".ts") else "application/vnd.apple.mpegurl")
            self.send_header("Content-Type",kind)
            self.send_header("Connection","close")
            self.send_header("Transfer-Encoding","chunked")
            self.end_headers()
            sent=0
            for size in (5,7,13,4096):
                while sent<len(data):
                    chunk=data[sent:sent+size]
                    self.wfile.write(f"{len(chunk):x}\r\n".encode("ascii")+chunk+b"\r\n")
                    sent+=len(chunk)
                    if size!=4096:break
            self.wfile.write(b"0\r\n\r\n")
    with HTTPServer(("127.0.0.1",0),Local) as server:
        thread=threading.Thread(target=server.serve_forever,args=(0.025,),daemon=True)
        thread.start()
        try:yield server.server_port
        finally:
            server.shutdown()
            thread.join(2)
            verify(not thread.is_alive(),"HTTP worker remains")

def fetch(port,path):
    client=http.client.HTTPConnection("127.0.0.1",port,timeout=5)
    try:
        start=time.perf_counter_ns()
        client.request("GET",path)
        reply=client.getresponse()
        first=reply.read(1)
        first_us=(time.perf_counter_ns()-start)//1000
        return reply.status,first+reply.read(),first_us
    finally:
        client.close()

def web(root,gop):
    source=(root/"source.flv").read_bytes()
    tags=inspect_flv(source)
    videos=[t for t in tags if t.get("avc_type")==1]
    verify(len(videos)==50,"FLV picture count")
    verify(sorted(t["pts_ms"] for t in videos)==[min(t["pts_ms"] for t in videos)+40*i for i in range(50)],
           "expected regular presentation")
    (root/"tags.json").write_text(json.dumps(tags,indent=2),encoding="utf-8")
    for data in (source[:-1],source[:-9],source[:20]):
        try:inspect_flv(data)
        except ValueError:pass
        else:raise AssertionError("accepted truncated data")
    config=next(item for item in tags if item.get("avc_type")==0)
    bad=source[:config["offset"]]+source[config["offset"]+15+config["data_B"]:]
    try:inspect_flv(bad)
    except ValueError as e:verify("configuration missing" in str(e),str(e))
    else:raise AssertionError("lost configuration should fail")
    files={"/live/r8.flv":source,"/live/live.m3u8":(root/"live.m3u8").read_bytes()}
    files.update({"/live/"+part.name:part.read_bytes() for part in root.glob("part*.ts")})
    segments=sorted(path for path in files if path.endswith(".ts"))
    missing=segments[-1]
    withhold={missing}
    with http_source(files,withhold) as port:
        code,body,ttfb=fetch(port,"/live/r8.flv")
        verify(code==200 and body==source,"chunked bytes")
        (root/"received.flv").write_bytes(body)
        decoded(root,"received.flv",range(50))
        code,data,_=fetch(port,"/live/live.m3u8")
        playlist=data.decode("utf-8").splitlines()
        listed=["/live/"+line for line in playlist if line and not line.startswith("#")]
        duration=[float(line.split(":")[1].strip(",")) for line in playlist if line.startswith("#EXTINF:")]
        verify(code==200 and listed==segments,"playlist")
        verify(len(segments)==(2 if gop==25 else 1),"segment count")
        verify(fetch(port,missing)[0]==404,"inject unavailable segment")
        withhold.clear()
        for i,name in enumerate(listed):
            code,part,_=fetch(port,name)
            verify(code==200 and part==files[name],"segment unavailable after repair")
            dest=f"received{i}.ts"
            (root/dest).write_bytes(part)
            decoded(root,dest,range(i*gop,min(50,(i+1)*gop)),"mpegts")
    return {"flv_bytes":len(source),"flv_tags":len(tags),"video_frames":len(videos),
            "first_four_dts_pts_ms":[[v["dts_ms"],v["pts_ms"]] for v in videos[:4]],
            "config_offset":config["offset"],"http_first_body_us":ttfb,
            "listed":listed,"segment_s":duration,"missing_then_recovered":[404,200],
            "screen":"unmeasured"}

def listening(pid,port):
    # Check only this child and the expected loopback port without consuming the only RTMP slot.
    if os.name=="nt":
        records=subprocess.check_output(["netstat","-ano","-p","tcp"],timeout=6).decode("ascii","ignore")
        for line in records.splitlines():
            parts=line.split()
            if len(parts)==5 and parts[0]=="TCP" and parts[1]==f"127.0.0.1:{port}" and parts[-1]==str(pid):
                return True
    elif sys.platform.startswith("linux"):
        sockets=set()
        for fd in Path(f"/proc/{pid}/fd").glob("*"):
            try:sockets.add(os.readlink(fd))
            except OSError:pass
        for line in Path("/proc/net/tcp").read_text().splitlines()[1:]:
            p=line.split()
            if p[1]==f"0100007F:{port:04X}" and p[3]=="0A" and "socket:["+p[9]+"]" in sockets:return True
    else:raise RuntimeError("optional RTMP test supports Windows and Linux")
    return False

def packet_args():
    return ["-show_packets","-show_entries","packet=stream_index,pts,dts,size,data_hash",
            "-of","json","-show_data_hash","sha256"]

def packets(root,name):
    return json.loads(call(["ffprobe","-v","error",*packet_args(),name],root))["packets"]

def publishing(root,check_close=False):
    sent=packets(root,"source.flv")
    # Unless a close exercise is requested, stop after counting *both* tracks.
    video=sum(row["stream_index"]==0 for row in sent)
    audio=sum(row["stream_index"]==1 for row in sent)
    verify(video==50 and audio>0 and video+audio==len(sent),"fixture stream map")
    suffix="close" if check_close else "count"
    log_name=f"receiver-{suffix}.log"
    with socket.socket(socket.AF_INET,socket.SOCK_STREAM) as reserve:
        reserve.bind(("127.0.0.1",0))
        port=reserve.getsockname()[1]
    url=f"rtmp://127.0.0.1:{port}/live/r8"
    opts=["-rtmp_listen","1","-timeout","8","-probesize","4096","-analyzeduration","200000"]
    if check_close:
        command=["ffmpeg","-hide_banner","-nostdin","-v","warning","-n",*opts,
                 "-i",url,"-map","0:v:0","-map","0:a:0","-c","copy","-f","flv","incoming.flv"]
    else:
        command=["ffprobe","-v","warning",*opts,"-read_intervals",f"%+#{len(sent)}",*packet_args(),url]
    dest=root/f"packets-{suffix}.json"
    with (root/log_name).open("xb") as log, dest.open("xb") as output:
        proc=subprocess.Popen(command,cwd=root,stdout=subprocess.DEVNULL if check_close else output,stderr=log)
        try:
            deadline=time.monotonic()+7
            while not listening(proc.pid,port):
                if proc.poll() is not None or time.monotonic()>deadline:
                    raise RuntimeError(f"no private RTMP listener; see {log_name}")
                time.sleep(0.04)
            ff(root,"-i","source.flv","-map","0:v:0","-map","0:a:0","-c","copy","-f","flv",url)
            verify(proc.wait(timeout=12)==0,"receiver exit")
        finally:
            if proc.poll() is None:
                proc.terminate()
                try:proc.wait(timeout=4)
                except subprocess.TimeoutExpired:
                    proc.kill()
                    proc.wait()
    if check_close:
        received=packets(root,"incoming.flv")
        dest.write_text(json.dumps({"packets":received},indent=2),encoding="utf-8")
        decoded(root,"incoming.flv",range(50))
    else:
        received=json.loads(dest.read_bytes())["packets"]
    for stream in (0,1):
        verify([p for p in sent if p["stream_index"]==stream]==
               [p for p in received if p["stream_index"]==stream],
               f"track {stream} changed; see {dest.name} and {log_name}")
    verify(len(received)==len(sent),"unexpected stream")
    warning=(root/log_name).read_text(encoding="utf-8",errors="replace").strip()
    return {"rtmp_"+suffix:{"video_packets":video,"audio_packets":audio,
                           "per_track_equal":True,"receiver_log":warning[-500:] or "(empty)",
                           "close":"inspect log" if check_close else "not tested"}}

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--gop",type=int,choices=(25,50),default=25)
    p.add_argument("--rtmp",action="store_true")
    p.add_argument("--rtmp-close",action="store_true",help="also inspect the unbounded remux receiver's closing log")
    args=p.parse_args()
    root=args.out.resolve()
    create(root,args.gop)
    report={"version":version("ffmpeg"),"gop":args.gop,**web(root,args.gop)}
    if args.rtmp or args.rtmp_close:report.update(publishing(root))
    if args.rtmp_close:report.update(publishing(root,True))
    (root/"report.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
    print(json.dumps(report,ensure_ascii=False))
if __name__=="__main__":
    try:main()
    except subprocess.CalledProcessError as e:
        raise SystemExit(f"{e}\n{(e.stderr or b'').decode('utf-8','replace')[-1300:]}") from e
