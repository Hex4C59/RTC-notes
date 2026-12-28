#!/usr/bin/env python3
"""把本机实验服务器和构建缓存放到指定目录；不改系统代理或Go配置。"""
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import urllib.request


def main():
    if len(sys.argv) != 2:
        print('用法：python3 labs/rtc-local-server/build_local.py 输出目录', file=sys.stderr)
        return 2
    go = shutil.which('go')
    if not go:
        print('未找到Go。按讲义安装Go后，在新终端检查 go version。', file=sys.stderr)
        return 1
    version = subprocess.check_output([go, 'version'], text=True).strip()
    match = re.search(r'go(\d+)\.(\d+)', version)
    if not match or tuple(map(int, match.groups())) < (1, 26):
        print('本项目需要Go 1.26.0或以上；当前：' + version, file=sys.stderr)
        return 1
    output = Path(sys.argv[1]).expanduser().resolve()
    output.mkdir(parents=True, exist_ok=True)
    env = os.environ.copy()
    env['GOMODCACHE'] = str(output / 'gomodcache')
    env['GOCACHE'] = str(output / 'gocache')
    env['GOTOOLCHAIN'] = 'local'
    reused_proxy = False
    for scheme, value in urllib.request.getproxies().items():
        if scheme not in ('http', 'https'):
            continue
        if scheme + '_proxy' not in env and scheme.upper() + '_PROXY' not in env:
            env[scheme.upper() + '_PROXY'] = value
            reused_proxy = True
    print(version, flush=True)
    if reused_proxy:
        print('为本次Go子进程复用Python检测到的HTTP代理配置；不输出代理地址。', flush=True)
    binary = output / ('rtc-local-server.exe' if os.name == 'nt' else 'rtc-local-server')
    result = subprocess.run([go, 'build', '-mod=readonly', '-o', str(binary), '.'],
                            cwd=Path(__file__).resolve().parent, env=env)
    if result.returncode:
        print('构建失败。区分依赖下载错误和Go编译错误，保存上方的实际错误。', file=sys.stderr)
        return result.returncode
    print('构建完成：' + str(binary))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
