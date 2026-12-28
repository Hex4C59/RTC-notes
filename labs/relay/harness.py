"""Independent local transport and test adapter for the tiny relay protocol."""
import json
import os
from pathlib import Path
import socket
import struct
import subprocess
import threading
import time

HERE=Path(__file__).resolve().parent
WIN=os.name=="nt"

def require(ok,text):
    if not ok:
        raise AssertionError(text)

def build(target,source=None,student=False,sanitize=False,unit=False,compiler="g++"):
    if unit:
        source=HERE/"unit.cpp"
    elif source is None:
        source=HERE/"server.cpp"
    args=[compiler,"-std=c++17","-Wall","-Wextra","-Wpedantic"]
    if sanitize:
        if WIN: raise ValueError("Use Linux GCC or Clang for this sanitizer command.")
        args+=["-O1","-g","-fsanitize=address,undefined","-fno-sanitize-recover=all",
               "-fno-omit-frame-pointer","-fno-pie","-no-pie"]
    else: args+=["-O2"]
    if student: args+=["-DPRACTICE"]
    args+=[str(source),"-o",str(target)]
    if WIN and not unit: args+=["-lws2_32","-lpsapi"]
    subprocess.run(args,check=True,timeout=100)

def frame(number,data=b""):
    return struct.pack("!II",4+len(data),number)+data

def exact(sock,n,allow_end=False):
    result=bytearray()
    while len(result)<n:
        chunk=sock.recv(n-len(result))
        if not chunk:
            if not result and allow_end: return None
            raise EOFError(f"partial: {len(result)} of {n} B")
        result.extend(chunk)
    return bytes(result)

def recv_one(sock):
    first=exact(sock,4,True)
    if first is None:return None
    size=struct.unpack("!I",first)[0]
    require(4<=size<=65536,"wire lost its next length")
    return first+exact(sock,size)

def identifier(data):
    return struct.unpack_from("!I",data,4)[0]

class Session:
    def __init__(self,binary,*flags):
        self.bin=binary
        self.args=[str(binary),*map(str,flags)]
        self.fds=[]
        self.rows=[]
        self.process=None
        self.stdout_error=None
    def reader(self):
        try:
            for line in self.process.stdout:
                self.rows.append(json.loads(line))
                self.changed.set()
        except Exception as e:
            self.stdout_error=e
        finally:
            self.changed.set()
    def __enter__(self):
        self.changed=threading.Event()
        self.process=subprocess.Popen(self.args,stdout=subprocess.PIPE,text=True,encoding="utf-8")
        self.thread=threading.Thread(target=self.reader,daemon=True)
        self.thread.start()
        try:
            require(self.changed.wait(7) and self.rows,"server did not print readiness JSON")
            self.port=self.rows[0]["port"]
            require(isinstance(self.port,int) and 1<=self.port<=65535,"invalid port")
            return self
        except BaseException:
            self.__exit__(None,None,None)
            raise
    def connect(self,role,receive_buffer=None):
        sock=socket.socket(socket.AF_INET,socket.SOCK_STREAM)
        self.fds.append(sock)
        sock.settimeout(8)
        sock.setsockopt(socket.IPPROTO_TCP,socket.TCP_NODELAY,1)
        if receive_buffer is not None:
            sock.setsockopt(socket.SOL_SOCKET,socket.SO_RCVBUF,receive_buffer)
        sock.connect(("127.0.0.1",self.port))
        sock.sendall(role)
        require(exact(sock,1)==b"+","missing role reply")
        return sock
    def finish(self,timeout=9):
        status=self.process.wait(timeout=timeout)
        self.thread.join(2)
        require(not self.thread.is_alive(),"log reader stuck")
        if self.stdout_error:raise self.stdout_error
        require(status==0,f"server exit {status}")
        last=self.rows[-1]
        require("end" in last,"missing summary")
        require(last["opened"]==last["closed"] and last["active"]==0,"resource accounting")
        require(sum("peer" in r for r in self.rows)==last["opened"],"missing close record")
        return last
    def peers(self,role):
        return [r for r in self.rows if r.get("role")==role]
    def __exit__(self,*_):
        for sock in self.fds: sock.close()
        if self.process is not None:
            try:self.process.wait(timeout=1)
            except subprocess.TimeoutExpired:
                self.process.kill()
                self.process.wait(timeout=5)
            self.thread.join(timeout=2)
            self.process.stdout.close()

def pass_through(binary,units,read_size=32768,write_size=65540):
    """Return the actual bytes received, their timestamps, and private server counters.
    The producer waits for each received unit. Use the separate load run for a fixed rate.
    """
    with Session(binary,"--read",read_size,"--piece",write_size) as run:
        viewer=run.connect(b"N")
        publisher=run.connect(b"P")
        arrivals=[]
        for unit in units:
            start=time.perf_counter_ns()
            publisher.sendall(unit)
            result=recv_one(viewer)
            end=time.perf_counter_ns()
            require(result==unit,"relay changed an independent sample")
            arrivals.append((result,start,end))
        publisher.shutdown(socket.SHUT_WR)
        require(recv_one(viewer) is None,"unexpected trailing data")
        status=run.finish()
        require(status["end"]=="eof" and status["frames"]==len(arrivals),"incomplete publish")
        return arrivals,run.rows
