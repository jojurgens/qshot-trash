from __future__ import absolute_import, division

import unittest
import re

SAVED_NEW = []
import os
import re
from qshot.apps.scan_versions.find_versions_on_disk import extract_render_passes_legacy as old_pooper
from qshot.lib.qpath.file_sequence import FileSequence
from .extract_aovs import extract_aovs


PROJECTPATH = 'N:/fullgass/feature/output/render/'



def _makeMockySeqs(patterns):

    files = []
    for filename in patterns:
        if PROJECTPATH not in filename:
            filename = PROJECTPATH + filename

        files.extend([filename % i for i in range(1001, 1053)])

    sequences = {}
    for f in files:
        pattern = re.sub(r'\.\d+\.(\w+)$', r'.%05d.\1', f)
        sequences.setdefault(pattern, []).append(f)
    assert len(patterns) == len(sequences)

    imseqs = []
    for pattern, seq_files in sequences.items():
        fs = FileSequence(seq_files, get_stats=False)
        imseqs.append(fs)
    return imseqs


class TestOldFunction(unittest.TestCase):
    def setUp(self):
        os.environ['RUNNING_UNITTEST'] = 'True'

    def tesxt_bigOldUglyTestOhNo(self):

        # this is shit, but might help you undersyand how things work
        files = []
        for filename in [
            u'q020.0_s002.0-main-v004-crypto_asset.%05d.exr',
            u'q020.0_s002.0-main-v004.%05d.exr',
            u'q020.0_s002.0-main-v004.%05d.jpg',
            u'q020.0_s002.0-main-v004-crypto_material.%05d.exr',
            u'q020.0_s002.0-main-v004-crypto_object.%05d.exr',
            u'q020.0_s002.0-main-v004-emission.%05d.exr',
            u'q020.0_s002.0-main-v004-Z.%05d.exr'
            ]:
            files.extend([('N:/spermageddon/feature/' + filename % i) for i in range(20)])

        import qshot.lib.qpath.file_sequence as fseq
        imseqs = fseq.extract_sequences(files, get_stats=False) # type: list[fseq.FileSequence]
        aovs, main, colorspace = old_pooper(imseqs)

        assert str(main[0]) == '<FileSequence N:/spermageddon/feature/q020.0_s002.0-main-v004.%05d.exr 0-19>'
        assert str(main[1]) == '<FileSequence N:/spermageddon/feature/q020.0_s002.0-main-v004.%05d.jpg 0-19>'

        assert list(sorted(aovs.keys())) == [
            'Z',
            'crypto_asset',
            'crypto_material',
            'crypto_object',
            'emission',
        ]
        assert colorspace == ''


        # Once again, with feeling...

        # this is shit, but might help you undersyand how things work
        files = []
        for filename in [
            u'q020.0_s002.0-main-v004-ACEScg-crypto_asset.%05d.exr',
            u'q020.0_s002.0-main-v004-ACEScg.%05d.exr',
            u'q020.0_s002.0-main-v004-ACEScg.%05d.jpg',
            u'q020.0_s002.0-main-v004-ACEScg-crypto_material.%05d.exr',
            u'q020.0_s002.0-main-v004-ACEScg-crypto_object.%05d.exr',
            u'q020.0_s002.0-main-v004-ACEScg-emission.%05d.exr',
            u'q020.0_s002.0-main-v004-ACEScg-Z.%05d.exr'
            ]:
            files.extend([('N:/spermageddon/feature/' + filename % i) for i in range(20)])

        import qshot.lib.qpath.file_sequence as fseq
        imseqs = fseq.extract_sequences(files, get_stats=False) # type: list[fseq.FileSequence]
        aovs, main, colorspace = old_pooper(imseqs)

        exr, jpg = main
        assert (
            (exr.name, exr.start, exr.end, exr.filetype, len(exr.files))
            == ('q020.0_s002.0-main-v004-ACEScg', 0, 19, 'exr', 20)
        )
        assert (
            (jpg.name, jpg.start, jpg.end, jpg.filetype, len(jpg.files))
            == ('q020.0_s002.0-main-v004-ACEScg', 0, 19, 'jpg', 20)
        )

        assert list(sorted(aovs.keys())) == [
            'Z',
            'crypto_asset',
            'crypto_material',
            'crypto_object',
            'emission',
        ]

        aov = aovs['Z'][0]
        assert (
            (aov.name, aov.start, aov.end, aov.filetype, len(aov.files))
            == ('q020.0_s002.0-main-v004-ACEScg-Z', 0, 19, 'exr', 20)
        )
        assert colorspace == 'ACEScg'


    def test_basic_case(self):
        basename = 'q020.0_s002.0-main-v004'
        patterns = [
           basename + '-crypto_asset.%05d.exr',
           basename + '.%05d.exr',
           basename + '.%05d.jpg',
           basename + '-crypto_material.%05d.exr',
           basename + '-crypto_object.%05d.exr',
           basename + '-emission.%05d.exr',
           basename + '-Z.%05d.exr'
        ]

        imseqs = _makeMockySeqs(patterns)

        aovs, main, colorspace = old_pooper(imseqs)
        for filetype, imseq in zip(('exr', 'jpg'), main):
            self.assertEqual(
                (imseq.name, imseq.start, imseq.end, imseq.filetype, len(imseq.files)),
                (basename, 1001, 1052, filetype, 52),
            )

        self.assertEqual(
            sorted(aovs.keys()),
            ['Z', 'crypto_asset', 'crypto_material', 'crypto_object', 'emission']
        )

        for aov_name in ['Z', 'crypto_asset', 'crypto_material', 'crypto_object', 'emission']:
            aov = aovs[aov_name][0]
            expect_name = aov.name.split('-v004')[0] + '-v004-' + aov_name
            self.assertEqual(
                (aov.name, aov.start, aov.end, aov.filetype, len(aov.files)),
                (expect_name, 1001, 1052, 'exr', 52),
            )


    def test_old_format_with_beauty(self):
        patterns = [
            'q001.0_s001.0-render-FG-v002.%05d.jpg',
            'q001.0_s001.0-render-FG-v002.%05d.exr',
            'q001.0_s001.0-render-FG-v002-beauty.%05d.exr',
            'q001.0_s001.0-render-FG-v002-Z.%05d.exr',
        ]
        imseqs = _makeMockySeqs(patterns)

        aovs, main, colorspace = old_pooper(imseqs)
        self.assertIn('Z', aovs)
        self.assertEqual(len(main), 2)
        self.assertEqual(main[0].filetype, 'jpg')
        self.assertEqual(main[1].filetype, 'exr')

    def test_with_ACEScg(self):
        patterns = [
            'q002.0_s009.0-render-main-v002-ACEScg.%05d.exr',
            'q002.0_s009.0-render-main-v002-ACEScg.%05d.jpg',
            'q002.0_s009.0-render-main-v002-ACEScg-CombinedDiffuse.%05d.exr',
            'q002.0_s009.0-render-main-v002-ACEScg-Z.%05d.exr',
        ]
        imseqs = _makeMockySeqs(patterns)

        aovs, main, colorspace = old_pooper(imseqs)
        self.assertIn('CombinedDiffuse', aovs)
        self.assertIn('Z', aovs)
        self.assertEqual(colorspace, 'ACEScg')
        self.assertEqual(len(main), 2)


    # Mismatched frameranges are pretty brokenm, just fuckit
    ##def test_mismatch_fullres_proxy_count(self):
    ##    patterns = [
    ##        'q020.0_s002.0-main-v004.%05d.exr',
    ##        'q020.0_s002.0-main-v004.%05d.jpg',
    ##    ]
    ##    imseqs = _makeMockySeqs(patterns)
    ##
    ##    # Simulate more frames in JPG by duplicating the JPG sequence
    ##    imseqs[1].files.extend(imseqs[1].files[:1])
    ##
    ##    with self.assertRaises(Exception) as context:
    ##        old_pooper(imseqs)
    ##    self.assertIn('exr/jpg frames mismatch', str(context.exception))


    def test_mismatched_file_types(self):
        patterns = [
            'q020.0_s002.0-main-v004.%05d.exr',
            'q020.0_s002.0-main-v004.%05d.tif',  # jpg and exr mismatch
        ]
        imseqs = _makeMockySeqs(patterns)

        with self.assertRaises(Exception) as context:
            aovs, main, colorspace = old_pooper(imseqs)
        self.assertIn('Did not find pair of exr and jpg/png', str(context.exception))

    def test_missing_files(self):
        patterns = [
            'q020.0_s002.0-main-v004.%05d.exr',  # Missing jpg files
        ]
        imseqs = _makeMockySeqs(patterns)

        aovs, main, colorspace = old_pooper(imseqs)
        self.assertEqual(len(main), 1)
        self.assertEqual(main[0].filetype, 'exr')


class TestCompareOldNew(unittest.TestCase):
    def setUp(self):
        os.environ['RUNNING_UNITTEST'] = 'True'

    def _makeMockySeqs(self, patterns):
        files = []
        for filename in patterns:
            if PROJECTPATH not in filename:
                filename = PROJECTPATH + filename
            files.extend([filename % i for i in range(1001, 1053)])

        sequences = {}
        for f in files:
            pattern = re.sub(r'\.\d+\.(\w+)$', r'.%05d.\1', f)
            sequences.setdefault(pattern, []).append(f)

        imseqs = []
        for pattern, seq_files in sequences.items():
            fs = FileSequence(seq_files, get_stats=False)
            imseqs.append(fs)
        return imseqs

    def compare_results(self, result_old, result_new):
        aovs_old, main_old, colorspace_old = result_old
        aovs_new, main_new, colorspace_new = result_new

        # Compare AOVs
        self.assertEqual(sorted(aovs_old.keys()), sorted(aovs_new.keys()))
        for key in aovs_old:
            self.assertEqual(len(aovs_old[key]), len(aovs_new[key]))
            for seq_old, seq_new in zip(aovs_old[key], aovs_new[key]):
                self.assertEqual(seq_old.name, seq_new.name)
                self.assertEqual(seq_old.files, seq_new.files)
                self.assertEqual(seq_old.filetype, seq_new.filetype)

        # Compare main sequences
        self.assertEqual(len(main_old), len(main_new))
        for seq_old, seq_new in zip(main_old, main_new):
            self.assertEqual(seq_old.name, seq_new.name)
            self.assertEqual(seq_old.files, seq_new.files)
            self.assertEqual(seq_old.filetype, seq_new.filetype)

        # Compare colorspace
        self.assertEqual(colorspace_old, colorspace_new)

    def test_basic_case(self):
        basename = 'q020.0_s002.0-main-v004'
        patterns = [
            basename + '-crypto_asset.%05d.exr',
            basename + '.%05d.exr',
            basename + '.%05d.jpg',
            basename + '-crypto_material.%05d.exr',
            basename + '-crypto_object.%05d.exr',
            basename + '-emission.%05d.exr',
            basename + '-Z.%05d.exr'
        ]

        imseqs = _makeMockySeqs(patterns)
        result_old = old_pooper(imseqs)
        result_new = extract_aovs(imseqs)
        self.compare_results(result_old, result_new)

    def test_old_format_with_beauty(self):
        patterns = [
            'q001.0_s001.0-render-FG-v002-beauty.%05d.exr',
            'q001.0_s001.0-render-FG-v002-beauty.%05d.jpg',
            'q001.0_s001.0-render-FG-v002-Z.%05d.exr',
        ]

        imseqs = _makeMockySeqs(patterns)
        result_old = old_pooper(imseqs)
        result_new = extract_aovs(imseqs)
        self.compare_results(result_old, result_new)

    def test_with_ACEScg(self):
        patterns = [
            'q002.0_s009.0-render-main-v002-ACEScg.%05d.exr',
            'q002.0_s009.0-render-main-v002-ACEScg.%05d.jpg',
            'q002.0_s009.0-render-main-v002-ACEScg-CombinedDiffuse.%05d.exr',
            'q002.0_s009.0-render-main-v002-ACEScg-Z.%05d.exr',
        ]

        imseqs = _makeMockySeqs(patterns)
        result_old = old_pooper(imseqs)
        result_new = extract_aovs(imseqs)
        self.compare_results(result_old, result_new)


class TestNewOnly(unittest.TestCase):
    def setUp(self):
        os.environ['RUNNING_UNITTEST'] = 'True'

    def test_mismatch_fullres_proxy_count(self):
        patterns = [
            'q020.0_s002.0-main-v004.%05d.exr',
            'q020.0_s002.0-main-v004.%05d.jpg',  # jpg has more frames
            'q020.0_s002.0-main-v004.someRandomAOV.%05d.exr',
        ]

        imseqs = _makeMockySeqs(patterns)

        # Simulate more frames in JPG by duplicating the JPG sequence
        imseqs[1].files.extend(
            [f.replace('v004.0', 'v004.1') for f in imseqs[1].files]
        )
        #imseqs[1].end = 11052
        imseqs[1].frameranges['existing'].extend(range(11001, 11052))

        with self.assertRaises(Exception) as context:
            extract_aovs(imseqs)

        self.assertIn(
            'Fullres/proxy frame count mismatch (52/103)', str(context.exception)
        )

    def test_mismatch_fullres_proxy_framerange(self):
        patterns = [
            'q020.0_s002.0-main-v004.%05d.exr',
            'q020.0_s002.0-main-v004.%05d.jpg',  # jpg has same count but different frame ranges
        ]

        imseqs = _makeMockySeqs(patterns)

        # Simulate same frame count but different frame ranges in the JPG sequence
        imseqs[1].frameranges['existing_ranges_str'] = 'whatevv'

        # Just test the new function without comparing to the old one
        with self.assertRaises(Exception) as context:
            extract_aovs(imseqs)

        self.assertIn(
            'Fullres/proxy same length, but mismatch in frame ranges', str(context.exception)
        )

    def test_mismatched_file_types(self):
        patterns = [
            'q020.0_s002.0-main-v004.%05d.exr',
            'q020.0_s002.0-main-v004.%05d.tif',  # Mismatched file types
        ]

        imseqs = _makeMockySeqs(patterns)

        with self.assertRaises(Exception) as context:
            extract_aovs(imseqs)
        self.assertIn('Unexpected file types, oh no: exr, tif', str(context.exception))


class TestNewWithMock(unittest.TestCase):

    def setUp(self):
        os.environ['RUNNING_UNITTEST'] = 'True'

    def test_legacy_naming_convention(self):
        # Case for old naming convention with 'beauty'
        imseqs = [
            _MockFileSequence('sequence-v001-beauty.exr', 'exr', 'ACEScg', [1, 2, 3]),
            _MockFileSequence('sequence-v001-beauty.jpg', 'jpg', '', [1, 2, 3])
        ]
        aovs, main, colorspace = extract_aovs(imseqs)
        self.assertEqual(len(main), 2)
        self.assertEqual(colorspace, '')

    def test_frame_count_mismatch(self):
        # Case where fullres and proxy frame count mismatch
        imseqs = [
            _MockFileSequence('sequence-v001-beauty.exr', 'exr', 'ACEScg', [1, 2, 3]),
            _MockFileSequence('sequence-v001-beauty.jpg', 'jpg', '', [1, 2])
        ]
        with self.assertRaises(Exception):
            extract_aovs(imseqs)

    def test_unexpected_file_types(self):
        # Case where file types are not exr/jpg or exr/png
        imseqs = [
            _MockFileSequence('sequence-v001-beauty.cr2', 'cr2', '', [1, 2, 3]),
            _MockFileSequence('sequence-v001-beauty.jpg', 'jpg', '', [1, 2, 3, 4])
        ]
        with self.assertRaises(Exception):
            extract_aovs(imseqs)

    def test_frame_ranges_mismatch(self):
        # Case where frame ranges are the same length but different ranges
        imseqs = [
            _MockFileSequence('sequence-v001-beauty.exr', 'exr', 'ACEScg', [1, 2, 3]),
            _MockFileSequence('sequence-v001-beauty.jpg', 'jpg', '', [1, 2, 4])
        ]
        with self.assertRaises(Exception):
            extract_aovs(imseqs)

    def test_no_acescg_in_name(self):
        # Case where ACEScg is not in any of the image sequence names
        imseqs = [
            _MockFileSequence('sequence-v001.exr', 'exr', '', [1, 2, 3]),
            _MockFileSequence('sequence-v001.jpg', 'jpg', '', [1, 2, 3])
        ]
        aovs, main, colorspace = extract_aovs(imseqs)
        self.assertEqual(colorspace, '')

    def test_one_filetype_only(self):
        # Case where ACEScg is not in any of the image sequence names
        imseqs = [
            _MockFileSequence('q020.0_s002.0-main-v004.%05d.exr', 'exr', '', [1, 2, 3]),
        ]
        with self.assertRaises(Exception) as context:
            extract_aovs(imseqs)
        self.assertIn('Did not find pair of exr and jpg/png', str(context.exception))

# Example of a mock FileSequence class for testing
class _MockFileSequence:
    def __init__(self, name, filetype, colorspace, existing):
        self.name = name
        self.filetype = filetype
        self.colorspace = colorspace
        self.frameranges = {
            'existing': existing,
            'existing_ranges_str': ','.join(map(str, existing))
        }

if __name__ == '__main__':
    unittest.main()
