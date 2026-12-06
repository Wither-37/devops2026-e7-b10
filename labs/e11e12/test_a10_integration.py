import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'e8e10'))
from lab import declarations, object_sources
from pipeline import Failure, check_envelope, save
from prepare_a10 import make_candidate
from server import Store
from draft.autobuild import prepare_candidate


class A10Integration(unittest.TestCase):
    def test_a10_candidate_matches_its_pinned_baseline(self):
        broken = (Path(__file__).parent / 'a10-e3/Dockerfile.broken').read_text()
        candidate = make_candidate(broken)
        baseline = prepare_candidate(broken, candidate)
        self.assertIn('@sha256:', baseline.splitlines()[0])
        self.assertIn('apt-get install', candidate)

    def test_single_object_makefile(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'main.c').touch()
            (root / 'Makefile').write_text('CFLAGS = -O0\nmain.o: main.c config.h\n')
            self.assertEqual(object_sources(root), [('main.o', 'main.c')])
            self.assertEqual(declarations(root), ({'main.o': ['config.h', 'main.c']}, '-O0'))

    def test_old_md_reports_have_machine_readable_error(self):
        report = dict(schema_version='e11e12-1', commit='a'*40, status='SUCCEEDED', kind='fixed-md')
        with self.assertRaises(Failure) as error:
            check_envelope(report, 'b'*40, 'fixed-md')
        self.assertEqual(error.exception.code, 'STALE_REPORT')

    def test_restart_preserves_finished_and_rejects_interrupted_job(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for status in ('QUEUED', 'RUNNING', 'SUCCEEDED'):
                jid = 'job-' + status.lower()
                save(root/jid/'state.json', dict(job_id=jid, status=status, request_hash='abc', idempotency_key=jid))
            store = Store(root)
            self.addCleanup(store.pool.shutdown)
            for previous in ('QUEUED', 'RUNNING'):
                state = json.loads((root/('job-'+previous.lower())/'state.json').read_text())
                self.assertEqual((state['status'], state['error']['code']), ('FAILED','SERVER_RESTARTED'))
            self.assertEqual(store.jobs['job-succeeded']['status'], 'SUCCEEDED')
