import json, tempfile, unittest
from pathlib import Path
from lab import fixture,scan,patch,commit

class ProfileTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.p=Path(self.tmp.name)/'sample';fixture(self.p)

    def test_independent_known_edges(self):
        r=scan(self.p)
        self.assertEqual(r['actual']['main.o'],['config.h','main.c'])
        self.assertEqual({(f['type'],f['dependency']) for f in r['findings']},{('MISSING','config.h'),('REDUNDANT','unused.h')})

    def test_unchanged_reuses_both_targets(self):
        r=scan(self.p,scan(self.p));self.assertEqual(r['reused'],['main.o','helper.o']);self.assertEqual(r['refreshed'],[])

    def test_include_added_invalidates_cache(self):
        old=scan(self.p)
        (self.p/'main.c').write_text('#include "extra.h"\n'+(self.p/'main.c').read_text());commit(self.p,'new include')
        r=scan(self.p,old)
        self.assertIn(['MISSING','main.o','extra.h'],r['added']);self.assertEqual(len(r['refreshed']),2)

    def test_patch_preserves_redundant_dependency(self):
        r=scan(self.p);diff,plan=patch(self.p,r)
        self.assertIn('+main.o: main.c unused.h config.h',diff)
        self.assertNotIn('-\tgcc',diff)
        self.assertNotIn('config.h',(self.p/'Makefile').read_text())

    def test_old_report_rejected(self):
        r=scan(self.p);r['commit']='0'*40
        with self.assertRaisesRegex(ValueError,'STALE_REPORT'):patch(self.p,r)

    def test_unsafe_dependency_rejected(self):
        r=scan(self.p);r['findings']=[{'type':'MISSING','target':'main.o','dependency':'../outside.h'}]
        with self.assertRaisesRegex(ValueError,'UNSAFE_PATH'):patch(self.p,r)

    def test_unsupported_configuration_rejected(self):
        (self.p/'Makefile').write_text((self.p/'Makefile').read_text().replace('-O0','-include unknown.h'))
        with self.assertRaisesRegex(ValueError,'UNSUPPORTED_FLAGS'):scan(self.p)

class StudentE10B(unittest.TestCase):
    def test_build_failure_keeps_original_makefile(self):
        from lab import validate
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory)
            p=root/'sample'
            fixture(p)
            diff,plan=patch(p,scan(p))
            candidate=root/'candidate.patch'
            candidate.write_text(diff)
            before=(p/'Makefile').read_bytes()
            (p/'main.c').write_text('this is invalid C;\n')
            result=validate(p,candidate,root/'validation')
            self.assertTrue(result['checks']['patch_applies'])
            self.assertFalse(result['checks'].get('build',False))
            self.assertIn('COMMAND_FAILED',result['error'])
            self.assertFalse(result['accepted'])
            self.assertTrue(result['rollback'])
            self.assertTrue(result['source_unchanged'])
            self.assertEqual((p/'Makefile').read_bytes(),before)

    def test_still_missing_candidate_rejected_and_source_kept(self):
        import difflib
        from lab import validate
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory)
            p=root/'sample'
            fixture(p)
            # 候选可应用、能构建、测试通过：把 config.h 加到 helper.o 而不是 main.o。
            # main.o 的 MD 仍在；只有头文件变化与重检能否发现它。
            text=(p/'Makefile').read_text()
            changed=text.replace('helper.o: helper.c','helper.o: helper.c config.h')
            diff=''.join(difflib.unified_diff(text.splitlines(True),changed.splitlines(True),fromfile='a/Makefile',tofile='b/Makefile'))
            candidate=root/'still-md.patch'
            candidate.write_text(diff)
            before=(p/'Makefile').read_bytes()
            result=validate(p,candidate,root/'validation')
            self.assertTrue(result['checks']['patch_applies'])
            self.assertTrue(result['checks']['build'])
            self.assertTrue(result['checks']['test'])
            self.assertFalse(result['checks']['header_change'])
            self.assertFalse(result['checks']['no_missing'])
            self.assertFalse(result['accepted'])
            self.assertTrue(result['rollback'])
            self.assertTrue(result['source_unchanged'])
            self.assertIsNone(result['error'])
            self.assertEqual((p/'Makefile').read_bytes(),before)
            self.assertEqual(result['failed_checks'],['header_change','no_missing'])


if __name__=='__main__':unittest.main()
