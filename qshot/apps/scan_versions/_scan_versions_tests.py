import os
import unittest
import mock
from qshot import Path
from qshot.apps.scan_versions.find_versions_on_disk import find_filesystem_versions
import qshot.lib.qpath
import qshot.lib.qpath._scandir.scandir
from qshot.lib.qpath import file_sequence


class TestFindFilesystemVersions1(unittest.TestCase):

    @mock.patch.object(Path, 'exists')
    def test_find_filesystem_versions_mocked_filesystem(self, mock_exists):
        # Setup
        step = 'comp'
        render_subdirs = ['subdir1', 'subdir2']
        metadata = {
            'path_template': '',
            'projectname': 'hakkebakke',
            'seqname': 'q001.0',
            'shotname': 'q001.0_s004.0'
        }
        minimum_length = 1
        get_stats = False
        exclude_filetypes = None

        # Mock Path.exists()
        mock_exists.return_value = True  # Assume directories always exist

        # Assume these sequences always found
        pdir = 'N:/spermageddon/feature/output'

        # Define a side effect for scandir to yield the expected Path objects
        def scandir_side_effect(path):
            mocked_files = [pdir+'file1.jpg', pdir+'file1.exr',
                            pdir+'file2.exr', pdir+'file2.jpg']

            for file in mocked_files:
                yield file

        with mock.patch('qshot.lib.qpath.scandir', side_effect=scandir_side_effect) as mock_scandir:
            # Call function under test
            fileversions, files = find_filesystem_versions(step, render_subdirs, metadata,
                                                           minimum_length, get_stats, exclude_filetypes)

            # Assert function behaved as expected
            self.assertEqual(len(fileversions), 2)
            self.assertEqual(len(files), 4)

            for k, v in {
                #'_fullres': [<FileSequence N:/spermageddon/feature/outputfile%01d.exr 1-2>],
                #'_proxy': [<FileSequence N:/spermageddon/feature/outputfile%01d.jpg 1-2>],
                #'args': {'requires_fullres': True,
                #         'requires_one_imseq_per_type': True,
                #         'requires_proxy': True},
                'code': 'CODE',
                'dates': None,
                'end': 2,
                'equal_length': None,
                'errors': [],
                'filetypes': ['exr', 'jpg'],
                #'imseqs': [<FileSequence N:/spermageddon/feature/outputfile%01d.exr 1-2>,
                #           <FileSequence N:/spermageddon/feature/outputfile%01d.jpg 1-2>],
                'length': 2,
                'metadata': {'path_template': '',
                             'projectname': 'hakkebakke',
                             'seqname': 'q001.0',
                             'shotname': 'q001.0_s004.0'},
                'missing_frameranges': '',
                'missing_frames': [],
                'name': 'feature',
                'overshoot': None,
                'path_base': 'outputfile%01d.%s',
                'path_full': 'N:/spermageddon/feature/outputfile%01d.exr',
                'path_root': Path('N:/spermageddon/feature'),
                'render_passes': {},
                'size': None,
                'start': 1
                }.items():
                assert fileversions[0][k] == v

            assert [str(imq) for imq in fileversions[0].imseqs] \
                   == ['<FileSequence N:/spermageddon/feature/outputfile%01d.exr 1-2>',
                       '<FileSequence N:/spermageddon/feature/outputfile%01d.jpg 1-2>']
            assert str(fileversions[0]._fullres) == '[<FileSequence N:/spermageddon/feature/outputfile%01d.exr 1-2>]'
            assert str(fileversions[0]._proxy)   == '[<FileSequence N:/spermageddon/feature/outputfile%01d.jpg 1-2>]'

            # Assert mocks called as expected
            mock_exists.assert_called()
            mock_scandir.assert_called()

pdir = 'N:/spermageddon/feature/output/'

class TestFindFilesystemVersions2(unittest.TestCase):
    # Setup common test variables
    step = 'comp'
    render_subdirs = ['subdir1', 'subdir2']

    @mock.patch.object(Path, 'exists')
    @mock.patch('qshot.lib.qpath.scandir',
                side_effect=lambda path: iter([pdir+'file.0001.exr', pdir+'file.0002.exr']))
    def test_find_filesystem_versions_exr_only(self, mock_scandir, mock_exists):
        mock_exists.return_value = True  # Assume directories always exist

        # Call function under test
        fileversions, files = find_filesystem_versions(self.step,
                                                       self.render_subdirs[0],
                                                       get_stats=False)
        # Assert function behaved as expected
        self.assertEqual(len(fileversions), 1)
        self.assertEqual(len(files), 2)


    @mock.patch.object(Path, 'exists')
    @mock.patch(
        'qshot.lib.qpath.scandir',
        side_effect=lambda path: iter(
            [pdir + 'file.0001.jpg', pdir + 'file.0002.jpg', pdir + 'file.0007.jpg']
        )
    )
    def test_find_filesystem_versions_with_gaps(self, mock_scandir, mock_exists):
        mock_exists.return_value = True  # Assume directories always exist

        # Call function under test
        fileversions, files = find_filesystem_versions(
            self.step, self.render_subdirs[0], get_stats=False
        )
        # Assert function behaved as expected
        self.assertEqual(len(fileversions), 1)  # Should be 0 because the sequence has gaps
        self.assertEqual(len(files), 3)

        self.assertEqual(fileversions[0].missing_frameranges, '3-6')
        self.assertEqual(fileversions[0].missing_frames, [3, 4, 5, 6])
        self.assertEqual(
            fileversions[0].errors, ['#0:Missing 4 frames', '#2:Missing fullres']
        )

    @mock.patch.object(Path, 'exists')
    @mock.patch('qshot.lib.qpath.scandir',
                side_effect=lambda path: iter([pdir+'file.0001.jpg']))
    def test_find_filesystem_versions_single_frame(self, mock_scandir, mock_exists):
        mock_exists.return_value = True  # Assume directories always exist
        # Call function under test
        fileversions, files = find_filesystem_versions(self.step,
                                                       self.render_subdirs[0],
                                                       get_stats=False)
        # Assert function behaved as expected
        self.assertEqual(len(fileversions), 1)
        self.assertEqual(len(files), 1)

    def test_find_filesystem_versions_no_render_subdirs(self):
        # Test case where render_subdirs is None
        with self.assertRaises(TypeError):
            find_filesystem_versions(self.step, None)

        # Test case where render_subdirs is an empty list
        with self.assertRaises(TypeError):
            find_filesystem_versions(self.step, [])

    def test_find_filesystem_versions_invalid_subdir_type(self):
        # Test case where render_subdirs is not a list or string
        with self.assertRaises(TypeError):
            find_filesystem_versions(self.step, 12345)


class TestFileSequence(unittest.TestCase):
	def test_extract_render_passes(self):

		import qshot.lib.qpath.file_sequence as qpseq
		import qshot.apps.scan_versions.filesystem_version as fsv
		import qshot.apps.scan_versions.find_versions_on_disk as fvd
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

		imseqs = qpseq.extract_sequences(files, get_stats=False) # type: list[FileSequence]
		passes = fvd.extract_render_passes(imseqs)
		self.assertEqual(
		    list(sorted(passes[0].keys())),
		    ['Z', 'crypto_asset', 'crypto_material', 'crypto_object', 'emission']
		)
		self.assertEqual(
		    str(passes[1][0]),
		    '<FileSequence N:/spermageddon/feature/q020.0_s002.0-main-v004.%05d.exr 0-19>'
		)
		self.assertEqual(
		    str(passes[1][1]),
		    '<FileSequence N:/spermageddon/feature/q020.0_s002.0-main-v004.%05d.jpg 0-19>'
		)


if __name__ == '__main__':
    unittest.main()
