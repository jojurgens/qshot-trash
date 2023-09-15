import os
import unittest
import mock
from unittest.mock import patch, Mock, call

from qshot import Path
from qshot.apps.scan_versions.find_versions_on_disk import find_filesystem_versions
from qshot.apps.scan_versions.find_versions_on_disk import _test as find_versions_on_disk_test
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



class TestFindVersions(unittest.TestCase):
    def test_find_versions_on_disk(self):
        find_versions_on_disk_test()

    @patch('os.listdir')
    @patch('qshot.lib.qpath.qpath._isdir')
    @patch('qshot.lib.qpath.qpath.Path.exists')
    @patch('qshot.apps.scan_versions.find_versions_on_disk.LOG')
    def test_get_subdirs_old_basic(self, mock_log, mock_isdir,  mock_exists, mock_listdir):
        mock_listdir.side_effect = [
            ['main'],  # Return subdirectories for first call
            ['v001']   # Return subdirectories for second call
        ]
        mock_isdir.side_effect = [True, True, True]
        mock_exists.side_effect = [True, True, True]

        result = qshot.apps.scan_versions.find_versions_on_disk._get_subdirs_old(
            'crowdsim', 'N:/myMovie/feature/output/crowdsim/q047.8/shots/q047.8_s005.0'
        )

        expected_result = [Path('N:/myMovie/feature/output/crowdsim/q047.8/shots/q047.8_s005.0/main/v001/preview')]
        self.assertEqual(result, expected_result)


if __name__ == '__main__':
    unittest.main()


import unittest
from unittest.mock import patch, Mock
from qshot.apps.scan_versions import __main_py3 as main

class Test_main(unittest.TestCase):
        # Some quick ChatGPT tests, mainly to assert that __main__ actually gets
        # imported and runs properly

    @patch("qshot.apps.scan_versions.__main_py3.path_mapping.driveletter")
    @patch("qshot.apps.scan_versions.__main_py3.LOG.debug")
    def test_resolve_paths(self, mock_log_debug, mock_driveletter):
        # Mocking driveletter to return the same value it receives
        mock_driveletter.side_effect = lambda x: x

        # Testing with only render_rootdir
        render_rootdir, render_dirs = main.resolve_paths(render_rootdir="some_path")
        self.assertEqual(render_rootdir, "some_path")
        self.assertIsNone(render_dirs)

    @patch("_qshot_bootstrap.global_argparse")
    def test__parse_arguments(self, mock_global_argparse):
        # You'll mock the behavior of global_argparse and the parser it returns
        mock_parser = Mock()
        mock_global_argparse.return_value = mock_parser

        main._parse_arguments()

        # Assert that the expected arguments were added
        mock_parser.add_argument.assert_any_call('-project', type=str)


    @patch("qshot.apps.scan_versions.__main_py3.api.resolve")
    @patch("qshot.apps.scan_versions.__main_py3.api.resolve_entities")
    @patch("qshot.apps.scan_versions.__main_py3.scan.scan_shot")
    @patch("qshot.apps.scan_versions.__main_py3.qshot.sql.helpers.replace_sessions")
    @patch("qshot.apps.scan_versions.__main_py3.resolve_paths")
    @patch("qshot.apps.scan_versions.__main_py3.LOG.debug")
    def test_run(
        self,
        mock_log_debug,
        mock_resolve_paths,
        mock_replace_sessions,
        mock_scan_shot,
        mock_resolve_entities,
        mock_api_resolve
        ):
        # Mock values
        mock_project = Mock()
        mock_project.id = 1
        mock_shot = Mock()
        mock_shot.id = 2

        mock_api_resolve.return_value = mock_project
        mock_resolve_entities.return_value = [mock_shot]

        mock_version = {"type": "Version", "id": 123, "name": "Sample Version"}  # Sample Shotgun Version
        mock_scan_shot.return_value = [mock_version]

        mock_resolve_paths.return_value = ("some_path", ["dir1", "dir2"])

        # Call the function
        versions = main.run(
            project="some_project",
            shots=["shot1"],
            steps=["comp"],
            render_rootdir="root_dir",
            render_dirs=["dir1", "dir2"],
            set_version_status="status",
            set_task_status="task_status",
            thumbnails_only=False,
            manifest="manifest_path",
            skip_thumbnails=None
        )

        # Assertions
        self.assertEqual(versions, [mock_version])

        # Ensure resolve was called correctly
        mock_api_resolve.assert_called_once_with('Project', "some_project")

        # Ensure resolve_entities was called correctly
        mock_resolve_entities.assert_called_once_with('Shot', ["shot1"], project=mock_project, joinedload=['versions', 'sequence'])

        # Ensure scan_shot was called with correct arguments
        expected_call = call(
            project=1,
            shot=2,
            step="comp",
            render_rootdir="some_path",
            render_dirs=["dir1", "dir2"],
            set_version_status="status",
            set_task_status="task_status",
            thumbnails_only=False,
            skip_thumbnails=None,
            manifest="manifest_path",
            instafail=main.INSTAFAIL
        )
        mock_scan_shot.assert_has_calls([expected_call])

        # Ensure replace_sessions was called
        mock_replace_sessions.assert_called_once()

    # ... more test methods ...

if __name__ == '__main__':
    unittest.main()