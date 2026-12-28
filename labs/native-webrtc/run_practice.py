#!/usr/bin/env python3
"""Build user-editable cases in a pinned official fixture, then restore the baseline."""
import argparse
import hashlib
import json
from pathlib import Path
import platform
import sys
from run_study import Study, validate_report

EXPECTED = tuple('PeerConnectionIntegrationTest/PeerConnectionIntegrationTest.'+n+'/1'
                 for n in ('StudyVideoOnlyOneWay', 'StudyVideoOnlyTwoWay'))
MARKER = '// Tests that send only works without the caller having a decoder factory and'


def main(args):
    root = args.root.expanduser().resolve()
    vault = Path(__file__).resolve().parents[2]
    if platform.system() != 'Darwin' or platform.machine() != 'arm64':
        raise RuntimeError('This practice uses the pinned macOS arm64 build')
    if root == vault or vault in root.parents or not 1 <= args.jobs <= 16:
        raise RuntimeError('Use an external study root and 1..16 build jobs')
    cases = args.cases.expanduser().resolve().read_text()
    if '#include' in cases:
        raise RuntimeError('The cases are inserted inside a namespace; put includes in the baseline header scope instead')
    study = Study(root, args.jobs, False)
    study.verify_checkout()
    study.verify_configuration()
    source = study.src/'pc/peer_connection_integrationtest.cc'
    original = source.read_bytes()
    text = original.decode()
    if text.count(MARKER) != 1:
        raise RuntimeError('Insertion marker differs from the fixed source')
    patched = text.replace(MARKER, cases+'\n\n'+MARKER).encode()
    (study.logdir/'original-peer-connection.cc').write_bytes(original)
    (study.logdir/'practice-cases.inc').write_text(cases)
    manifest = dict(source='pc/peer_connection_integrationtest.cc',
                    original_sha256=hashlib.sha256(original).hexdigest(),
                    patched_sha256=hashlib.sha256(patched).hexdigest(), restored=False)
    manifest_path = study.logdir/'practice-manifest.json'
    manifest_path.write_text(json.dumps(manifest, indent=2)+'\n')
    source.write_bytes(patched)
    try:
        study.run([study.depot/'ninja', '-C', 'out/rtc-study', '-j', str(args.jobs),
                   'pc_peer_connection_integrationtest_bin'], study.src, 'practice-build')
        report = study.logdir/'practice-results.xml'
        study.run([study.out/'pc_peer_connection_integrationtest_bin', '--gtest_color=no',
                   '--gtest_filter='+':'.join(EXPECTED), '--gtest_output=xml:'+str(report)],
                  study.src, 'practice-run', timeout=180)
        summary = validate_report(report, EXPECTED)
        (study.logdir/'practice-summary.json').write_text(json.dumps(summary, indent=2)+'\n')
        print('Practice cases passed: 2 tests, zero failures or skips.', flush=True)
    finally:
        if source.read_bytes() != patched:
            raise RuntimeError('Source changed during practice; preserve it and inspect the saved original. No overwrite was performed.')
        source.write_bytes(original)
        manifest['restored'] = True
        manifest_path.write_text(json.dumps(manifest, indent=2)+'\n')
        # Refresh the official binary and its hash marker after restoring tracked source.
        study.build()
        print('Tracked source and baseline build restored.', flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', required=True, type=Path)
    parser.add_argument('--cases', type=Path, default=Path(__file__).with_name('practice_cases.inc'))
    parser.add_argument('--jobs', type=int, default=4)
    try:
        main(parser.parse_args())
    except Exception as error:
        print('Practice failed: '+str(error), file=sys.stderr)
        raise SystemExit(1)
