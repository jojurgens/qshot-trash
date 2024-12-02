import unittest
from unittest import mock
from qshot import Path
from qshot.apps.export_versions_to_mov.deadline_jobtypes import submit_rvio_job
_module_name = 'qshot.apps.export_versions_to_mov.deadline_jobtypes'
# Assuming the functions are in a module named 'deadline_jobtypes'
# from deadline_jobtypes import submit_rvio_job, REST

class TestSubmitRvioJob(unittest.TestCase):
	"""Test cases for the submit_rvio_job function."""

	def setUp(self):
		# Mock the REST variable to True
		patcher_rest = mock.patch(_module_name + '.REST', True)
		self.mock_rest = patcher_rest.start()
		self.addCleanup(patcher_rest.stop)

		# Mock requests.post to prevent actual API calls
		patcher_post = mock.patch(_module_name + '.requests.post')
		self.mock_post = patcher_post.start()
		self.addCleanup(patcher_post.stop)

		# Prepare a mock response
		self.mock_response = mock.Mock()
		self.mock_response.status_code = 200
		self.mock_response.json.return_value = {'_id': 'mock_job_id'}
		self.mock_post.return_value = self.mock_response

		# Common test data
		self.jobname = 'TestJob'
		self.source = Path('/path/to/source.exr')
		self.dest = Path('/path/to/dest.mov')
		self.start = 1
		self.end = 10
		self.batchname = 'TestBatch'
		self.codec = 'h264'
		self.width = 1920
		self.height = 1080
		self.fps = 24.0
		self.audio = '/path/to/audio.wav'
		self.audio_offset = 0.0
		self.version_id = None
		self.jobdata = None
		self.plugindata = None
		self.dry_run = False
		self.visitor = None
		self.delete_when_done = False

	def test_submit_rvio_job_success(self):
		"""Test successful job submission via REST API."""

		# Call the function
		result = submit_rvio_job(
			self.jobname, self.source, self.dest, self.start, self.end,
			self.batchname, self.codec, self.width, self.height, self.fps,
			self.audio, self.audio_offset, self.version_id, self.jobdata,
			self.plugindata, self.dry_run, self.visitor, self.delete_when_done
		)

		# Verify that requests.post was called
		self.mock_post.assert_called_once()

		# Verify the result
		self.assertEqual(result, {'_id': 'mock_job_id'})

	def test_submit_rvio_job_dry_run(self):
		"""Test dry run returns jobdata and plugindata without submission."""
		self.dry_run = True

		# Call the function
		jobdata, plugindata = submit_rvio_job(
			self.jobname, self.source, self.dest, self.start, self.end,
			self.batchname, self.codec, self.width, self.height, self.fps,
			self.audio, self.audio_offset, self.version_id, self.jobdata,
			self.plugindata, self.dry_run, self.visitor, self.delete_when_done
		)

		# Verify that requests.post was not called
		self.mock_post.assert_not_called()

		# Verify that jobdata and plugindata are dicts
		self.assertIsInstance(jobdata, dict)
		self.assertIsInstance(plugindata, dict)

	def test_submit_rvio_job_with_visitor(self):
		"""Test visitor's before_submit and after_submit methods are called."""
		# Create a mock visitor
		self.visitor = mock.Mock()

		# Call the function
		submit_rvio_job(
			self.jobname, self.source, self.dest, self.start, self.end,
			self.batchname, self.codec, self.width, self.height, self.fps,
			self.audio, self.audio_offset, self.version_id, self.jobdata,
			self.plugindata, self.dry_run, self.visitor, self.delete_when_done
		)

		# Verify visitor methods were called
		self.visitor.before_submit.assert_called_once()
		self.visitor.after_submit.assert_called_once()

	def test_submit_rvio_job_rest_api_error(self):
		"""Test handling of REST API errors."""
		# Simulate an API error
		self.mock_response.status_code = 500
		self.mock_response.text = 'Internal Server Error'

		# Expect RuntimeError on API error
		with self.assertRaises(RuntimeError) as context:
			submit_rvio_job(
				self.jobname, self.source, self.dest, self.start, self.end,
				self.batchname, self.codec, self.width, self.height, self.fps,
				self.audio, self.audio_offset, self.version_id, self.jobdata,
				self.plugindata, self.dry_run, self.visitor, self.delete_when_done
			)

		# Verify the error message
		self.assertIn('Internal Server Error', str(context.exception))

	def test_submit_rvio_job_invalid_codec(self):
		"""Test submission with an invalid codec."""

		self.codec = 'invalid_codec'

		# Call the function
		result = submit_rvio_job(
			self.jobname, self.source, self.dest, self.start, self.end,
			self.batchname, self.codec, self.width, self.height, self.fps,
			self.audio, self.audio_offset, self.version_id, self.jobdata,
			self.plugindata, self.dry_run, self.visitor, self.delete_when_done
		)

		# Verify that requests.post was called
		self.mock_post.assert_called_once()

		# Verify the result
		self.assertEqual(result, {'_id': 'mock_job_id'})

	def test_submit_rvio_job_delete_when_done(self):
		"""Test job submission with delete_when_done option."""

		self.delete_when_done = True

		# Call the function
		jobdata, plugindata = submit_rvio_job(
			self.jobname, self.source, self.dest, self.start, self.end,
			self.batchname, self.codec, self.width, self.height, self.fps,
			self.audio, self.audio_offset, self.version_id, self.jobdata,
			self.plugindata, True, self.visitor, self.delete_when_done
		)

		# Verify 'OnJobComplete' is set to 'Delete'
		self.assertEqual(jobdata['OnJobComplete'], 'Delete')




class TestSubmitDataOverrides(TestSubmitRvioJob):

	def test_submit_rvio_job_with_jobdata_args(self):
		"""Test submission with specific jobdata provided as arguments."""
		self.jobdata = {
			'Name': 'CustomJob',
			'Priority': 99,
			'Pool': 'custom_pool'
		}

		# Call the function
		jobdata, plugindata = submit_rvio_job(
			self.jobname, self.source, self.dest, self.start, self.end,
			self.batchname, self.codec, self.width, self.height, self.fps,
			self.audio, self.audio_offset, self.version_id, self.jobdata,
			self.plugindata, True, self.visitor, self.delete_when_done
		)

		# Verify the provided values are retained in jobdata
		self.assertEqual(jobdata['Name'], 'CustomJob')
		self.assertEqual(jobdata['Priority'], 99)
		self.assertEqual(jobdata['Pool'], 'custom_pool')

	def test_submit_rvio_job_with_plugindata_args(self):
		"""Test submission with specific plugindata provided as arguments."""
		self.plugindata = {
			'OutputCodec': 'custom_codec',
			'OutputResolutionWidth': 1280,
			'OutputResolutionHeight': 720
		}

		# Call the function
		jobdata, plugindata = submit_rvio_job(
			self.jobname, self.source, self.dest, self.start, self.end,
			self.batchname, self.codec, self.width, self.height, self.fps,
			self.audio, self.audio_offset, self.version_id, self.jobdata,
			self.plugindata, True, self.visitor, self.delete_when_done
		)

		# Verify the provided values are retained in plugindata
		self.assertEqual(plugindata['OutputCodec'], 'custom_codec')
		self.assertEqual(plugindata['OutputResolutionWidth'], 1280)
		self.assertEqual(plugindata['OutputResolutionHeight'], 720)

	def test_submit_rvio_job_with_jobdata_and_plugindata_args(self):
		"""Test submission with both jobdata and plugindata provided as arguments."""
		self.jobdata = {
			'Priority': 70,
			'Group': 'test_group'
		}
		self.plugindata = {
			'Layer0Input1': '/custom/source/file.exr',
			'OutputFPS': 30.0
		}

		# Call the function
		jobdata, plugindata = submit_rvio_job(
			self.jobname, self.source, self.dest, self.start, self.end,
			self.batchname, self.codec, self.width, self.height, self.fps,
			self.audio, self.audio_offset, self.version_id, self.jobdata,
			self.plugindata, True, self.visitor, self.delete_when_done
		)

		# Verify that both overrides are applied correctly
		self.assertEqual(jobdata['Priority'], 70)
		self.assertEqual(jobdata['Group'], 'test_group')
		self.assertEqual(plugindata['Layer0Input1'], '/custom/source/file.exr')
		self.assertEqual(plugindata['OutputFPS'], 30.0)

	def test_submit_rvio_job_with_empty_jobdata_and_plugindata(self):
		"""Test job submission when jobdata and plugindata are explicitly empty."""
		self.jobdata = {}
		self.plugindata = {}

		# Call the function
		jobdata, plugindata = submit_rvio_job(
			self.jobname, self.source, self.dest, self.start, self.end,
			self.batchname, self.codec, self.width, self.height, self.fps,
			self.audio, self.audio_offset, self.version_id, self.jobdata,
			self.plugindata, True, self.visitor, self.delete_when_done
		)

		# Verify defaults are populated correctly
		self.assertIn('Priority', jobdata)
		self.assertIn('OutputCodec', plugindata)

	def test_submit_rvio_job_partial_override(self):
		"""Test partial overrides in jobdata and plugindata."""
		self.jobdata = {'Priority': 100}
		self.plugindata = {'OutputFPS': 60.0}

		# Call the function
		jobdata, plugindata = submit_rvio_job(
			self.jobname, self.source, self.dest, self.start, self.end,
			self.batchname, self.codec, self.width, self.height, self.fps,
			self.audio, self.audio_offset, self.version_id, self.jobdata,
			self.plugindata, True, self.visitor, self.delete_when_done
		)

		# Verify provided overrides are respected
		self.assertEqual(jobdata['Priority'], 100)
		self.assertEqual(plugindata['OutputFPS'], 60.0)

		# Verify default values are still present
		self.assertIn('Plugin', jobdata)
		self.assertIn('Layer0Name', plugindata)

if __name__=='__main__':
	unittest.main()