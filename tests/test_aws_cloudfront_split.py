from pathlib import Path
import tempfile
import unittest

from build_aws_cloudfront import split_build


class AwsCloudFrontSplitTests(unittest.TestCase):
    def test_splits_only_the_root_entry_page_to_aws(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            source = root / 'pages-output'
            source.mkdir()
            (source / 'index.html').write_text('<html>game</html>')
            (source / 'chunk-index.js').write_text('globalThis.GAME_CHUNKS={};')
            (source / 'b' / 'build').mkdir(parents=True)
            (source / 'b' / 'build' / 'loader.js').write_text('worker loader')
            (source / '__support' / 'index.html').parent.mkdir(parents=True)
            (source / '__support' / 'index.html').write_text('support')
            (source / '_headers').write_text('/*\\n  Cross-Origin-Embedder-Policy: require-corp\\n')
            aws = root / 'aws-output'
            cloudflare = root / 'cloudflare-assets-output'

            split_build(source, aws, cloudflare)

            self.assertEqual([p.relative_to(aws).as_posix() for p in aws.rglob('*') if p.is_file()], ['index.html'])
            self.assertFalse((cloudflare / 'index.html').exists())
            self.assertEqual((cloudflare / 'chunk-index.js').read_text(), 'globalThis.GAME_CHUNKS={};')
            self.assertEqual((cloudflare / 'b' / 'build' / 'loader.js').read_text(), 'worker loader')
            self.assertEqual((cloudflare / '__support' / 'index.html').read_text(), 'support')
            self.assertTrue((cloudflare / '_headers').is_file())
            self.assertTrue((source / 'index.html').is_file())

    def test_requires_fresh_separate_output_directories(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            source = root / 'pages-output'
            source.mkdir()
            (source / 'index.html').write_text('game')
            aws = root / 'aws-output'
            cloudflare = root / 'cloudflare-assets-output'
            cloudflare.mkdir()
            with self.assertRaisesRegex(ValueError, 'fresh output'):
                split_build(source, aws, cloudflare)
            with self.assertRaisesRegex(ValueError, 'separate'):
                split_build(source, aws, aws)


if __name__ == '__main__':
    unittest.main()
