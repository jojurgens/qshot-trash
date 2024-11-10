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

""

class TestFindVersions(unittest.TestCase):
    def test_find_versions_on_disk(self):
        import warnings
        warnings.warn('Disabled test')
"""
        find_versions_on_disk_test()
    #qshot.lib.qpath.qpath
    #qshot.lib.qpath.qpath.Path
    @patch('os.listdir')
    @patch('qshot.lib.qpath.Path.isdir')
    @patch('qshot.lib.qpath.Path.exists')
    @patch('qshot.apps.scan_versions.find_versions_on_disk.LOG')
    def test_get_subdirs_old_basic(self, x, mock_Qpath_isdir,  mock_Qpath_exists, mock_os_listdir):
        mock_os_listdir.side_effect = [
            ['main'],  # Return subdirectories for first call
            ['v001']   # Return subdirectories for second call
        ]
        mock_Qpath_isdir.side_effect = [True, True, True]
        mock_Qpath_exists.side_effect = [True, True, True]

        result = qshot.apps.scan_versions.find_versions_on_disk._get_subdirs_old(
            'crowdsim', 'N:/myMovie/feature/output/crowdsim/q047.8/shots/q047.8_s005.0'
        )

        expected_result = [Path('N:/myMovie/feature/output/crowdsim/q047.8/shots/q047.8_s005.0/main/v001/preview')]
        self.assertEqual(result, expected_result)
"""



import unittest
from unittest.mock import patch, MagicMock
from qshot.apps.scan_versions.__main__ import run, str_to_list
import unittest
from unittest.mock import patch, MagicMock
from qshot.apps.scan_versions.__main__ import run, str_to_list, arseparse


class TestStrToList(unittest.TestCase):
    def test_str_to_list(self):
        self.assertEqual(str_to_list('123'), 123)
        self.assertEqual(str_to_list('abc'), 'abc')
        self.assertEqual(str_to_list('123abc'), '123abc')
        self.assertEqual(str_to_list('123,'), 123)
        self.assertEqual(str_to_list(''), '')
        self.assertIsNone(str_to_list(None))


class TestArseparse(unittest.TestCase):
    def test_arseparse(self):
        parser = arseparse()

        # Test parsing required arguments
        args = parser.parse_args(['-project', 'TestProject', '-steps', 'comp,fx'])
        self.assertEqual(args.project, 'TestProject')
        self.assertEqual(args.steps, ['comp,fx'])

        # Test parsing steps as multiple arguments
        args = parser.parse_args(['-project', 'TestProject', '-steps', 'comp', 'fx'])
        self.assertEqual(args.steps, ['comp', 'fx'])

        # Test defaults
        args = parser.parse_args(['-project', 'TestProject', '-steps', 'comp'])
        self.assertIsNone(args.shots)
        self.assertEqual(args.set_version_status, None)
        self.assertEqual(args.set_task_status, None)


class TestRunFunction(unittest.TestCase):
    def setUp(self):
        # Patching external dependencies
        self.patcher_api_resolve_one_strict = patch('qshot.apps.scan_versions.__main__.api.resolve_one_strict')
        self.mock_resolve_one_strict = self.patcher_api_resolve_one_strict.start()

        self.patcher_api_resolve_entities = patch('qshot.apps.scan_versions.__main__.api.resolve_entities')
        self.mock_resolve_entities = self.patcher_api_resolve_entities.start()

        self.patcher_scan_shot = patch('qshot.apps.scan_versions.__main__.scan.scan_shot')
        self.mock_scan_shot = self.patcher_scan_shot.start()

        self.patcher_replace_sessions = patch('qshot.apps.scan_versions.__main__.qshot.sql.helpers.replace_sessions')
        self.mock_replace_sessions = self.patcher_replace_sessions.start()

        self.patcher_Version = patch('qshot.apps.scan_versions.__main__.Version')
        self.mock_Version = self.patcher_Version.start()

        self.patcher_Shot = patch('qshot.apps.scan_versions.__main__.Shot')
        self.mock_Shot = self.patcher_Shot.start()

        self.patcher_LOG = patch('qshot.apps.scan_versions.__main__.LOG')
        self.mock_LOG = self.patcher_LOG.start()

        # Mocking project and shot objects
        self.mock_project = MagicMock()
        self.mock_project.id = 1008
        self.mock_project.code = 'kardemommeby'
        self.mock_project.name = 'Kardemommeby'
        self.mock_resolve_one_strict.return_value = self.mock_project

        self.mock_shot = MagicMock()
        self.mock_shot.id = 45182
        self.mock_shot.code = 'q027.0_s001.0'
        self.mock_shot.retired = False
        self.mock_project.shots = [self.mock_shot]

        self.mock_resolve_entities.return_value = [self.mock_shot]

    def tearDown(self):
        patch.stopall()

    def test_run_no_shots_provided(self):
        # When shots are not provided and shots_with_versions is False
        run(
            project='TestProject',
            shots=None,
            steps=['comp', 'fx'],
            render_rootdir=None,
            render_dirs=None,
            set_version_status=None,
            set_task_status=None,
            thumbnails_only=False,
            shots_with_versions=False,
            manifest=None,
            skip_thumbnails=False,
            **{}
        )

        self.mock_resolve_one_strict.assert_called_once_with('Project', 'TestProject')

        # Should use project.shots
        self.assertEqual(self.mock_scan_shot.call_count, 2)  # Two steps for one shot

    def test_run_with_shots_provided(self):
        # When specific shots are provided
        run(
            project='TestProject',
            shots=['q027.0_s001.0'],
            steps=['comp'],
            render_rootdir=None,
            render_dirs=None,
            set_version_status=None,
            set_task_status=None,
            thumbnails_only=False,
            shots_with_versions=False,
            manifest=None,
            skip_thumbnails=False,
            **{}
        )

        self.mock_resolve_entities.assert_called_once_with(
            'Shot',
            ['q027.0_s001.0'],
            project=self.mock_project,
            joinedload=['versions', 'sequence']
        )
        self.assertEqual(self.mock_scan_shot.call_count, 1)

    def test_run_with_shots_with_versions(self):
        # When shots_with_versions is True
        mock_version = MagicMock()
        mock_shot = self.mock_shot

        mock_query = MagicMock()
        self.mock_Version.query.return_value = mock_query
        mock_query.join.return_value = mock_query
        mock_query.filter.return_value = mock_query
        mock_query.group_by.return_value = mock_query
        mock_query.all.return_value = [(mock_version, mock_shot)]

        run(
            project='TestProject',
            shots=None,
            steps=['comp'],
            render_rootdir=None,
            render_dirs=None,
            set_version_status=None,
            set_task_status=None,
            thumbnails_only=False,
            shots_with_versions=True,
            manifest=None,
            skip_thumbnails=False,
            **{}
        )

        self.assertEqual(self.mock_scan_shot.call_count, 1)

##    def test_run_handles_scan_errors(self):
##        from qshot.apps.scan_versions.__main__ import qshot
##        self.mock_scan_shot.side_effect = qshot.exc.NothingFoundError('No versions found')
##
##        with self.assertRaises(RuntimeError) as context:
##            run(
##                project='TestProject',
##                shots=['q027.0_s001.0'],
##                steps=['comp'],
##                render_rootdir=None,
##                render_dirs=None,
##                set_version_status=None,
##                set_task_status=None,
##                thumbnails_only=False,
##                shots_with_versions=False,
##                manifest=None,
##                skip_thumbnails=False,
##                **{}
##            )
##
##        self.assertIn('Finished scanning, but some errors occurrred', str(context.exception))

    def test_run_with_render_rootdir(self):
        # Test that render_rootdir is processed correctly
        with patch('qshot.apps.scan_versions.__main__.paths.driveletter') as mock_driveletter:
            mock_driveletter.side_effect = lambda x: x.replace('//storage.qvisten.no', 'S:')
            run(
                project='TestProject',
                shots=['q027.0_s001.0'],
                steps=['comp'],
                render_rootdir='//storage.qvisten.no/film/project',
                render_dirs=None,
                set_version_status=None,
                set_task_status=None,
                thumbnails_only=False,
                shots_with_versions=False,
                manifest=None,
                skip_thumbnails=False,
                **{}
            )
            mock_driveletter.assert_called_with('//storage.qvisten.no/film/project')
            self.assertEqual(self.mock_scan_shot.call_count, 1)

##    def test_run_handles_extract_aov_error(self):
##        from qshot.apps.scan_versions.helpers import ExtractAovError
##        self.mock_scan_shot.side_effect = ExtractAovError('Error extracting AOV')
##
##        with self.assertRaises(RuntimeError) as context:
##            run(
##                project='TestProject',
##                shots=['q027.0_s001.0'],
##                steps=['comp'],
##                render_rootdir=None,
##                render_dirs=None,
##                set_version_status=None,
##                set_task_status=None,
##                thumbnails_only=False,
##                shots_with_versions=False,
##                manifest=None,
##                skip_thumbnails=False,
##                **{}
##            )
##
##        self.assertIn('Finished scanning, but some errors occurrred', str(context.exception))

    def test_run_with_multiple_shots_and_steps(self):
        # Test with multiple shots and steps
        shot2 = MagicMock()
        shot2.id = 45183
        shot2.code = 'q027.0_s002.0'
        shot2.retired = False
        self.mock_project.shots.append(shot2)
        self.mock_resolve_entities.return_value = [self.mock_shot, shot2]

        run(
            project='TestProject',
            shots=['q027.0_s001.0', 'q027.0_s002.0'],
            steps=['comp', 'fx'],
            render_rootdir=None,
            render_dirs=None,
            set_version_status=None,
            set_task_status=None,
            thumbnails_only=False,
            shots_with_versions=False,
            manifest=None,
            skip_thumbnails=False,
            **{}
        )

        self.assertEqual(self.mock_scan_shot.call_count, 4)  # 2 shots * 2 steps
##
##    def test_run_skips_retired_shots(self):
##        # Test that retired shots are skipped
##        self.mock_shot.retired = True
##
##        run(
##            project='TestProject',
##            shots=None,
##            steps=['comp'],
##            render_rootdir=None,
##            render_dirs=None,
##            set_version_status=None,
##            set_task_status=None,
##            thumbnails_only=False,
##            shots_with_versions=False,
##            manifest=None,
##            skip_thumbnails=False,
##            **{}
##        )
##
##        self.assertEqual(self.mock_scan_shot.call_count, 0)

    def test_run_thumbnails_only(self):
        # Test with thumbnails_only=True
        run(
            project='TestProject',
            shots=['q027.0_s001.0'],
            steps=['comp'],
            thumbnails_only=True,
            **{}
        )

        self.mock_scan_shot.assert_called_once()
        called_args = self.mock_scan_shot.call_args[1]
        self.assertTrue(called_args['thumbnails_only'])

    def test_run_skip_thumbnails(self):
        # Test with skip_thumbnails=True
        run(
            project='TestProject',
            shots=['q027.0_s001.0'],
            steps=['comp'],
            skip_thumbnails=True,
            **{}
        )

        self.mock_scan_shot.assert_called_once()
        called_args = self.mock_scan_shot.call_args[1]
        self.assertTrue(called_args['skip_thumbnails'])


if __name__ == '__main__':
    unittest.main()


if __name__ == '__main__':
    unittest.main()