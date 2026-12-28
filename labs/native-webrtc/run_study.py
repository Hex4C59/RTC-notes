#!/usr/bin/env python3
"""Run the pinned macOS arm64 Native WebRTC study in a separate directory."""
import argparse
import datetime
import json
import hashlib
import os
from pathlib import Path
import platform
import subprocess
import sys
import urllib.request
import xml.etree.ElementTree as ET

WEBRTC_REVISION = "9639bc0eecccaae35eeb43f16c3ce3118262a7e0"
DEPOT_REVISION = "2fd34a8813b6f34336aad40976cc4223768177f8"
GCLIENT = ('solutions = [{"name": "src", "url": '
           '"https://webrtc.googlesource.com/src.git", "deps_file": "DEPS", '
           '"managed": False, "custom_deps": {}, "custom_vars": {}}]\n'
           'target_os = ["mac"]\n')
GN_ARGS = ('target_os="mac" target_cpu="arm64" is_debug=true symbol_level=1 '
           'rtc_include_tests=true rtc_build_examples=false '
           'rtc_build_cc_test_bins=true use_siso=false use_remoteexec=false')
THREAD_TESTS = tuple("ThreadPostTaskTest." + name for name in (
    "InvokesOnBackgroundThread", "InvokesAsynchronously", "InvokesInPostedOrder"))
PC_TESTS = tuple("PeerConnectionIntegrationTest/PeerConnectionIntegrationTest."
                 + name + "/1" for name in (
    "EndToEndCallWithDtls", "OneWayMediaCall",
    "NewGetStatsManyAudioAndManyVideoStreams",
    "MediaContinuesFlowingAfterIceRestart", "RtcEventLogOutputWriteCalledOnClose"))
TARGETS = ("rtc_base:thread_unittest_bin", "pc:peer_connection_integrationtest_bin")
PHASES = ("sync", "bootstrap", "hooks", "configure", "build", "test")


def validate_report(path, expected):
    """Require every selected test to run, with neither failures nor skips."""
    root = ET.parse(path).getroot()
    cases = root.findall(".//testcase")
    actual = {case.attrib["classname"] + "." + case.attrib["name"]
              for case in cases}
    if len(cases) != len(expected) or actual != set(expected):
        raise RuntimeError("Test names/count differ from the selected tests")
    for case in cases:
        if (case.attrib.get("status") != "run"
                or case.find("failure") is not None
                or case.find("error") is not None
                or case.find("skipped") is not None):
            raise RuntimeError("Test failed, was skipped, or did not run")
    return {"tests": len(cases), "failed": 0, "skipped": 0,
            "cases": sorted(actual)}


class Study:
    def __init__(self, root, jobs, use_system_proxy):
        self.root = root
        self.depot = root / "depot_tools"
        self.checkout = root / "webrtc-checkout"
        self.src = self.checkout / "src"
        self.out = self.src / "out/rtc-study"
        self.jobs = jobs
        self.env = os.environ.copy()
        self.env["PATH"] = str(self.depot) + os.pathsep + self.env.get("PATH", "")
        self.env["DEPOT_TOOLS_UPDATE"] = "0"
        self.env["GIT_TERMINAL_PROMPT"] = "0"
        count = int(self.env.get("GIT_CONFIG_COUNT", "0"))
        self.env["GIT_CONFIG_COUNT"] = str(count + 1)
        self.env["GIT_CONFIG_KEY_" + str(count)] = "http.version"
        self.env["GIT_CONFIG_VALUE_" + str(count)] = "HTTP/1.1"
        if use_system_proxy:
            # Borrow the macOS proxy only for child processes; never print it.
            for scheme, value in urllib.request.getproxies().items():
                if scheme in ("http", "https"):
                    self.env[scheme.upper() + "_PROXY"] = value
        stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S-%f")
        self.logdir = root / "logs" / ("study-" + stamp)
        self.logdir.mkdir(parents=True)
        print("Logs:", self.logdir, flush=True)

    def run(self, args, cwd, label, timeout=None):
        print(label + " starting", flush=True)
        logfile = self.logdir / (label + ".log")
        with logfile.open("w") as output:
            result = subprocess.run([str(arg) for arg in args], cwd=cwd,
                                    env=self.env, stdout=output,
                                    stderr=subprocess.STDOUT, timeout=timeout)
        if result.returncode:
            print(logfile.read_text(errors="replace")[-5000:], file=sys.stderr)
            raise RuntimeError(label + " failed; full log: " + str(logfile))
        print(label + " complete", flush=True)
        return logfile.read_text(errors="replace")

    def revision(self, directory):
        return subprocess.check_output(["git", "rev-parse", "HEAD"],
                                       cwd=directory, env=self.env,
                                       text=True).strip()

    def verify_checkout(self):
        if self.revision(self.depot) != DEPOT_REVISION:
            raise RuntimeError("depot_tools HEAD differs from the pinned revision")
        if self.revision(self.src) != WEBRTC_REVISION:
            raise RuntimeError("WebRTC HEAD differs from the pinned revision")
        for directory in (self.depot, self.src):
            changes = subprocess.check_output(
                ["git", "diff", "--name-only", "HEAD"], cwd=directory,
                env=self.env, text=True).strip()
            if changes:
                raise RuntimeError("Tracked source changes exist; inspect them first")

    def sync(self):
        if not self.depot.exists():
            self.depot.mkdir()
            self.run(["git", "init"], self.depot, "depot-init")
            self.run(["git", "remote", "add", "origin",
                      "https://chromium.googlesource.com/chromium/tools/depot_tools.git"],
                     self.depot, "depot-remote")
            self.run(["git", "-c", "http.version=HTTP/1.1", "fetch", "--depth=1",
                      "origin", DEPOT_REVISION], self.depot, "depot-fetch")
            self.run(["git", "checkout", "--detach", "FETCH_HEAD"], self.depot,
                     "depot-checkout")
        elif self.revision(self.depot) != DEPOT_REVISION:
            raise RuntimeError("Existing depot_tools has a different revision")
        self.checkout.mkdir(exist_ok=True)
        config = self.checkout / ".gclient"
        if config.exists() and config.read_text() != GCLIENT:
            raise RuntimeError("Existing .gclient differs; use a separate directory")
        if not config.exists():
            config.write_text(GCLIENT)
        if (self.src / ".git").exists():
            self.verify_checkout()
        self.run([self.depot / "gclient", "sync", "--no-history", "--nohooks",
                  "--revision", "src@" + WEBRTC_REVISION, "--jobs", str(self.jobs)],
                 self.checkout, "gclient-sync")
        self.verify_checkout()

    def bootstrap(self):
        if self.revision(self.depot) != DEPOT_REVISION:
            raise RuntimeError("depot_tools HEAD differs from the pinned revision")
        self.run([self.depot / "ensure_bootstrap"], self.root, "depot-bootstrap")
        self.run([self.depot / "python-bin/python3", "--version"], self.root,
                 "depot-python-version")

    def hooks(self):
        self.verify_checkout()
        self.run([self.depot / "gclient", "runhooks"], self.checkout, "gclient-hooks")

    def configure(self):
        self.verify_checkout()
        self.run([self.depot / "gn", "gen", "out/rtc-study", "--args=" + GN_ARGS],
                 self.src, "gn-gen")
        for label in TARGETS:
            self.run([self.depot / "gn", "desc", "out/rtc-study", "//" + label,
                      "outputs"], self.src, "gn-" + label.replace(":", "-"))

        config = {"gn_args": GN_ARGS,
                  "args_sha256": hashlib.sha256((self.out / "args.gn").read_bytes()).hexdigest()}
        (self.out / ".rtc-study-configuration.json").write_text(json.dumps(config) + "\n")

    def verify_configuration(self):
        config = json.loads((self.out / ".rtc-study-configuration.json").read_text())
        digest = hashlib.sha256((self.out / "args.gn").read_bytes()).hexdigest()
        if config.get("gn_args") != GN_ARGS or config.get("args_sha256") != digest:
            raise RuntimeError("GN configuration changed; run configure again")

    def build(self):
        self.verify_checkout()
        args_file = self.out / "args.gn"
        if not args_file.exists():
            raise RuntimeError("Run configure first")
        self.verify_configuration()
        # Ninja receives a fixed concurrency limit for this local build.
        self.run([self.depot / "ninja", "-C", "out/rtc-study", "-j",
                  str(self.jobs), *TARGETS], self.src, "ninja-build")
        artifact = {"configuration": json.loads(
                        (self.out / ".rtc-study-configuration.json").read_text()),
                    "binaries": {name: hashlib.sha256((self.out / name).read_bytes()).hexdigest()
                                 for name in ("rtc_base_thread_unittest_bin",
                                              "pc_peer_connection_integrationtest_bin")}}
        (self.out / ".rtc-study-build.json").write_text(json.dumps(artifact) + "\n")

    def test(self):
        self.verify_checkout()
        self.verify_configuration()
        artifact = json.loads((self.out / ".rtc-study-build.json").read_text())
        config = json.loads((self.out / ".rtc-study-configuration.json").read_text())
        if artifact.get("configuration") != config:
            raise RuntimeError("Build the current GN configuration before running tests")
        for name in ("rtc_base_thread_unittest_bin", "pc_peer_connection_integrationtest_bin"):
            digest = hashlib.sha256((self.out / name).read_bytes()).hexdigest()
            if artifact.get("binaries", {}).get(name) != digest:
                raise RuntimeError("Built binary changed; build again before running tests")
        summary = {"webrtc_revision": WEBRTC_REVISION,
                   "depot_revision": DEPOT_REVISION, "gn_args": GN_ARGS,
                   "platform": {"system": platform.system(),
                                "architecture": platform.machine(),
                                "macos": platform.mac_ver()[0]}}
        for label, binary, expected in (
                ("thread", "rtc_base_thread_unittest_bin", THREAD_TESTS),
                ("peer-connection", "pc_peer_connection_integrationtest_bin", PC_TESTS)):
            executable = self.out / binary
            if not executable.is_file():
                raise RuntimeError("Build the selected target first: " + binary)
            self.run([executable, "--gtest_list_tests"], self.src, label + "-list", timeout=60)
            report = self.logdir / (label + "-results.xml")
            self.run([executable, "--gtest_color=no",
                      "--gtest_filter=" + ":".join(expected),
                      "--gtest_output=xml:" + str(report)], self.src, label + "-run", timeout=180)
            summary[label] = validate_report(report, expected)
        (self.logdir / "summary.json").write_text(
            json.dumps(summary, indent=2, ensure_ascii=False) + "\n")
        print("Selected tests passed: 3 thread + 5 PeerConnection; zero skips.",
              flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("all",) + PHASES)
    parser.add_argument("--root", type=Path, required=True,
                        help="Separate Native study directory outside the knowledge vault")
    parser.add_argument("--jobs", type=int, default=4)
    parser.add_argument("--use-system-proxy", action="store_true",
                        help="Borrow system HTTP/HTTPS proxy for child processes")
    args = parser.parse_args()
    if platform.system() != "Darwin" or platform.machine() != "arm64":
        parser.error("This study configuration is for macOS arm64")
    if not 1 <= args.jobs <= 16:
        parser.error("--jobs must be 1..16; choose according to available memory")
    root = args.root.expanduser().resolve()
    vault = Path(__file__).resolve().parents[2]
    if root == vault or vault in root.parents:
        parser.error("Keep downloaded sources and build output outside this vault")
    root.mkdir(parents=True, exist_ok=True)
    study = Study(root, args.jobs, args.use_system_proxy)
    for phase in PHASES if args.phase == "all" else (args.phase,):
        getattr(study, phase)()


if __name__ == "__main__":
    try:
        main()
    except (RuntimeError, subprocess.CalledProcessError, subprocess.TimeoutExpired, OSError, ET.ParseError) as error:
        print("ERROR:", error, file=sys.stderr)
        sys.exit(1)
