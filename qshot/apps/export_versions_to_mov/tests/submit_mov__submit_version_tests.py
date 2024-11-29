import os
from datetime import datetime
import warnings
import unittest
from unittest.mock import patch, Mock, call

os.environ['MYSQL_UNITTEST'] = '1'
os.environ['RUNNING_UNITTEST'] = '1'

from qshot import Path, sdict
from qshot.apps.export_versions_to_mov import submit_version as sub
from qshot.apps.export_versions_to_mov.deadline_jobtypes import submit_rvio_job


class MockVersion(sdict):
    def __init__(self, **kwargs):
        self.__dict__.update(kwargs)

    def __repr__(self):
        return '<MockVersion %s>' % self.code

class MockProject(sdict):
    def __init__(self, **kwargs):
        self.__dict__.update(kwargs)

    def __repr__(self):
        return '<MockProject %s>' % self.code


class TestGetVersions(unittest.TestCase):

    @patch("qshot.apps.export_versions_to_mov.submit_version.api.find")
    def test_get_versions(self, mock_api_find):
        # Mocked returned versions
        mock_version1 = {"type": "Version", "id": 1, "name": "Sample Version 1"}
        mock_version2 = {"type": "Version", "id": 2, "name": "Sample Version 2"}

        # Setting up mock
        mock_api_find.return_value = [mock_version1, mock_version2]

        # Call the function
        versions = sub.get_versions(
            project=123, shots=[456], seqs=None, versions=None,
            steps=['comp'], exclude_steps=None
        )

        # Assertions
        self.assertEqual(versions, [mock_version1, mock_version2])

        # Ensure api.find was called correctly
        expected_filters = [
            ['project_id', 'is', 123],
            ['shot_id', 'is', [456]],
            ['step', 'is', ['comp']],
            ['project_id', 'is_not', [1007, 1009]]
        ]
        mock_api_find.assert_called_once_with('Version', expected_filters)

    @patch("qshot.apps.export_versions_to_mov.submit_version.LOG")
    def test_filter_versions(self, mock_log):
        # Sample versions for testing with datetime objects for date_dnxhd and newest
        version1 = MockVersion(seqname="some_seq",    projectname="some_project", _filetypes="jpeg", path_base="", length=10, date_dnxhd=None, newest=None, path_movie=None, code="version1")
        version2 = MockVersion(seqname="another_seq", projectname="another_project", _filetypes="jpeg", path_base="path/to/version", length=30, date_dnxhd=None, newest=None, path_movie="", code="version2")
        version3 = MockVersion(seqname="another_seq", projectname="another_project", _filetypes="mov", path_base="path/to/version", length=30, date_dnxhd=None, newest=None, path_movie="maya/path/to/version", code="version3")
        version4 = MockVersion(seqname="third_seq",   projectname="third_project", _filetypes="jpeg", path_base="path/to/version", length=15, date_dnxhd=datetime(2023, 9, 1), newest=datetime(2023, 8, 1), path_movie=None, code="version4")

        # Call filter_versions
        filtered = sub.filter_versions(
            [version1, version2, version3, version4]
        )
        self.assertEqual(filtered, [version2])

        # Check if correct logs were generated
        mock_log.nag.assert_any_call('Skip version with empty path_base: version1')
        mock_log.nag.assert_any_call('Skip version with filetype mov: version3')
        mock_log.nag.assert_any_call('Skip version where movie is newer than image sequence: version4')



class TestRunFunction(unittest.TestCase):

    def setUp(self):
        self.patch_get_versions = patch("qshot.apps.export_versions_to_mov.submit_version.get_versions")
        self.mock_get_versions = self.patch_get_versions.start()

        self.patch_get_active_jobs = patch("qshot.apps.export_versions_to_mov.submit_version._get_active_jobs")
        self.mock_get_active_jobs = self.patch_get_active_jobs.start()

        self.patch_filter_versions = patch("qshot.apps.export_versions_to_mov.submit_version.filter_versions")
        self.mock_filter_versions = self.patch_filter_versions.start()

        self.patch_submit_version_movs = patch("qshot.apps.export_versions_to_mov.submit_version.submit_version_movs")
        self.mock_submit_version_movs = self.patch_submit_version_movs.start()

        self.patch_datetime = patch("qshot.apps.export_versions_to_mov.submit_version.datetime")
        self.mock_datetime = self.patch_datetime.start()

    def tearDown(self):
        self.patch_get_versions.stop()
        self.patch_get_active_jobs.stop()
        self.patch_filter_versions.stop()
        self.patch_submit_version_movs.stop()
        self.patch_datetime.stop()

    def test_run(self):
        # Set mock datetime's now() to always return a fixed date-time
        self.mock_datetime.now.return_value = datetime(2023, 8, 29, 1, 0)
        self.mock_datetime.strftime = datetime.strftime  # Link the strftime method to the real one

        self.mock_get_active_jobs.return_value = []
        versions = [
            MockVersion(code='v1', projectname="some_project"),
            MockVersion(code='v2', projectname="another_project")
        ]
        self.mock_get_versions.return_value = versions

        filtered_versions = [versions[1]]
        self.mock_filter_versions.return_value = filtered_versions

        # Mocking the return of sub.submit_version_movs
        self.mock_submit_version_movs.return_value = ["mocked_job_result"]

        result = sub.run(project="some_project")

        # Verifying that sub.submit_version_movs was called with the right arguments
        self.mock_submit_version_movs.assert_called_once_with(
            filtered_versions[0],
            batchname='another_project: version_mov (Aug 29 01:00)',
            dry_run=False,
            submit_qshot_job=True,
            run_qshot_job=False,
            active_jobs=[],
            run_local=False,
            number=1,
            total_count=1
        )

        # Check if the result of run() is as expected
        self.assertEqual(result, ["mocked_job_result"])

    def test_run_no_versions(self):
        self.mock_get_active_jobs.return_value = []
        self.mock_get_versions.return_value = []

        result = sub.run(project="some_project")
        self.assertIsNone(result)

    def test_run_ignore_filters(self):
        v = MockVersion(code='v1', projectname='foo')
        self.mock_get_versions.return_value = [v]
        self.mock_filter_versions.return_value = [v]

        sub.run(project="some_project", ignore_filters=True)
        self.mock_filter_versions.assert_not_called()
        self.assertEqual(self.mock_submit_version_movs.call_count, 1)

    def test_run_with_force(self):
        v = MockVersion(code='v1', projectname='foo')
        self.mock_get_versions.return_value = [v]
        self.mock_filter_versions.return_value = [v]

        sub.run(project="some_project", force=True)
        self.mock_get_active_jobs.assert_not_called()
        self.assertEqual(self.mock_submit_version_movs.call_count, 1)

    def test_run_dry_run(self):
        v = MockVersion(code='v1', projectname='foo')
        self.mock_get_versions.return_value = [v]
        self.mock_filter_versions.return_value = [v]

        sub.run(project="some_project", dry_run=True)
        self.mock_submit_version_movs.assert_called_once()
        _, kwargs = self.mock_submit_version_movs.call_args
        self.assertTrue(kwargs['dry_run'])



class TestSubmitVersionMovs(unittest.TestCase):

    def setUp(self):
        self.mock_vp = patch('qshot.apps.export_versions_to_mov.submit_version.vp', Mock()).start()
        self.mock_jobtypes = patch('qshot.apps.export_versions_to_mov.submit_version.jobtypes', Mock()).start()
        self.mock_os_path = patch('qshot.apps.export_versions_to_mov.submit_version.os.path', Mock()).start()
        self.mock_os_path_splitext = patch(
            'os.path.splitext',
            Mock(return_value=(['foo', '.jpg']))
            ).start()
        self.mock_api = patch('qshot.apps.export_versions_to_mov.submit_version.api', Mock()).start()
        self.mock_LOG = patch('qshot.apps.export_versions_to_mov.submit_version.LOG', Mock()).start()
        self.mock_Path = patch('qshot.apps.export_versions_to_mov.submit_version.Path', Mock()).start()
        self.mock_Path = patch('qshot.apps.export_versions_to_mov.submit_version.Path', Mock()).start()
        self.mock_get_audio = patch(
            'qshot.apps.export_versions_to_mov.submit_version._get_audio',
            Mock(return_value=('mocked_audio', 'mocked_offset'))
            ).start()

        self.mock_get_extra_info = patch(
            'qshot.apps.export_versions_to_mov.submit_version.jobtypes._get_extra_info',
            Mock(return_value=({}, {}))
            ).start()

    def tearDown(self):
        patch.stopall()

    def _makeVersion(self):
        return MockVersion(
            code = 'v1',
            id = 123,
            projectname = 'foo',
            #seqname = 'seq',
            #shotname = 'shot',
            step = 'comp',
            #shot_id = 123,
            length = 100,
            source_in = 1,
            source_out = 100,
            project = MockProject(path_root = '', fps = 28, code = 'foo'),
            path_movie = '',
            path_base = Path('foo.jpg'),
            path_root  =  '',
            newest = datetime(2023, 9, 1),
            _filetypes = 'jpg',
            audio = '',
            version_number = 1,
            shot = MockVersion(code='SHOT', audio='', audio_offset=0)
        )


    def test_submit_version_movs_1(self):

        self.mock_vp.extract_path.return_value = Path('foo.jpg')
        self.mock_api.resolve.return_value = 'Resolved_Version'

        version = self._makeVersion()
        result = sub.submit_version_movs(version, dry_run=True)

        self.mock_vp.extract_path.assert_called_with(version, fullres=False, movie=False)
        self.mock_get_audio.assert_called_with(version)

        expect = {
            'audio': 'mocked_audio',
            'batchname': None,
            'delete_when_done': True,
            #'dest': <Mock name='mock.normpath()' id='2393394282952'>,
            'dry_run': True,
            'end': 100,
            'fps': 28,
            'jobdata': {},
            'jobname': 'foo: version_mov v1 (100 frames, rvio) - 2023-09-01 00:00:00 '
                       'dnxhd',
            'plugindata': {},
            #'source': <Mock name='mock.normpath()' id='2393394282952'>,
            'start': 1,
            'version_id': 123,
            #'visitor': <Mock name='mock.Visitor()' id='2393394283656'>
        }
        wrong = {}
        for k, v in expect.items():
            if result[k] != v:
                print('%s: Expected %s, got %s' % (k, v, result[k]))
                wrong.append((k,v,result[k]))
        if wrong:
            raise AssertionError('Result not as expected, oh no')

    def test_version_with_maya_in_path_movie(self):
        version = self._makeVersion()
        version.path_movie = 'scene_maya.mov'

        result = sub.submit_version_movs(version, dry_run=True)

        self.mock_vp.extract_path.assert_not_called()
        self.mock_get_audio.assert_not_called()
        self.assertIsNone(result)

    #def test_replace_percent_s_with_file_extension(self):
    #    # Given
    #    version = self._makeVersion()
    #    self.mock_vp.extract_path.return_value = Path('foo/bar.01.%s.jpg')
    #
    #    # When
    #    self.mock_os_path.stop()
    #    sub.submit_version_movs(version, dry_run=True)
    #
    #    # Then
    #    self.mock_os_path.normpath.assert_any_call('foo/bar.01.01.jpg')  # Here we're assuming that the extension following .%s is the version's source_in value
    #
    #def test_replace_percent_with_source_in(self):
    #    # Given
    #    version = self._makeVersion()
    #    self.mock_vp.extract_path.return_value = Path('foo/bar%frame.jpg')
    #
    #    # When
    #    sub.submit_version_movs(version, dry_run=True)
    #
    #    # Then
    #    self.mock_os_path.normpath.assert_any_call('foo/bar1frame.jpg')  # Here we're substituting % with the source_in value


class TestSubmitRvioJob(unittest.TestCase):

    def test_submit_rvio_job(self):

        jobdata, plugindata = submit_rvio_job(
            jobname="TestJob",
            source="c:/movies/test.mp4",
            dest="d:/movies/output.mov",
            start=1,
            end=100,
            dry_run=True
        )
        for k, v in {
            'BatchName': '',
            'FailureDetectionJobErrors': 10,
            'FailureDetectionTaskErrors': 10,
            'Group': 'rvio',
            'LimitGroups': 'rvio',
            'MachineName': 'STASJON109',
            'Name': 'TestJob',
            'OutputDirectory0': 'd:/movies',
            'OutputDirectory1': 'c:/movies',
            'OutputFilename0': 'output.mov',
            'OutputFilename1': 'test.mp4',
            'OverrideJobFailureDetection': True,
            'OverrideTaskFailuredetection': True,
            'Plugin': 'RVIO',
            'Pool': 'win',
            'Priority': 80
            }.items():
            self.assertEqual(jobdata[k], v)

        for k, v in {
            'CommandLine': '-outparams pix_fmt=yuv422p vcc:b=36000000',
            'Layer0AudioFiles': '',
            'Layer0Input1': 'c:/movies/test.mp4',
            'Layer0Input1EndFrame': 100,
            'Layer0Input1StartFrame': 1,
            'Layer0Name': 'main',
            'LayerCount': 1,
            'OutputCodec': 'dnxhd',
            'OutputFPS': 24.0,
            'OutputFile': 'd:/movies/output.mov',
            'OutputOverrideCodec': True,
            'OutputOverrideFPS': False,
            'OutputOverrideResolution': True,
            'OutputResolutionHeight': 1080,
            'OutputResolutionWidth': 1920
            }.items():
            self.assertEqual(plugindata[k], v)


    def test_submit_h264(self):
        jobdata, plugindata = submit_rvio_job(
            jobname="job", source="x.exr", dest="y", start=1, end=2,
            codec='h264', dry_run=True
        )
        assert (
            'vcc:b=2000000acc:b=160000vcc:g=30cc:profile=highvcc:bf=0'
            in plugindata['CommandLine']
        )

    def test_submit_with_exr(self):
        jobdata, plugindata = submit_rvio_job(
            jobname="job", source="x.exr", dest="y", start=1, end=2, dry_run=True
        )
        self.assertTrue(plugindata['OutputConvertSRGB'])

    def test_with_delete_when_done(self):
        jobdata, plugindata = submit_rvio_job(
            jobname="job", source="x.exr", dest="y", start=1, end=2,
            delete_when_done=True, dry_run=True
        )
        self.assertEqual(jobdata['OnJobComplete'], 'Delete')

    def test_submit_with_visitor(self):

        mock_visitor = Mock()
        submit_rvio_job(
            jobname="job", source="x.exr", dest="y", start=1, end=2,
            visitor=mock_visitor, dry_run=True
        )
        mock_visitor.before_submit.assert_called_once()
        mock_visitor.after_submit.assert_not_called() # is dry run, yo

if __name__ == '__main__':
    unittest.main()
