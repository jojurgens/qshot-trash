import sys
import qshot
from qshot.core import app_2022
from qshot.api import project as api_project
if '-api2' in sys.argv:
	from qshot.api2.project import validate
else:
	from qshot.api.project import validate
from qshot.lib.helpers import str_safe


MAIL = {
	'recipients': ['jo@qvisten.no'],
	'reply_to': ['raymond@qvisten.no', 'jo@qvisten.no'],
	'reply_to_sender': True,
	'subject': 'New project: {name}',
	"body": """{sender_name} has created a new project in Qshot.

	{message}


	Name : {name}
	Code: {code}
	Description: {description}
	Type: {project_type}
	Technique: {technique}

	Path : {path_root}
	UNC Path: {path_unc}
	FPS: {fps}
	Resolution: {resolution}
	Mailgroup : {code}@qvisten.no")
""",
}




class _bckwComptbltHack(object):
	# backwards compatinbility with Qshot gui
	savedQsettings = {'qgrid': {}}
	preferences2018 = None

class ProjectApp(app_2022.CoreApp):
	"""
	Handles the core functionalities for creating a project.
	"""
	def __init__(self, *args, **kwargs):
		super(ProjectApp, self).__init__(*args, **kwargs)
		self.context = Context()

	global_config = _bckwComptbltHack() # backwards compatinbility with Qshot gui
	preferences2018 = None

	def virtual_hanskristian(self):
		print('foo')

	def refresh_context(self, project=None):
		"""Refreshes the context with the given project."""
		self.context.project = project
		self.push_context()

	def validate(self, values, mode, validate_name=None, validate_code=None, assert_unique=None, ):
		"""Returns list of existing projects with similar name or code"""
		values2 = {
			k: v for k, v in values.items() if k in [
				'brand',
				'code',
				'department',
				'fps',
				'name',
				'path_root',
				'path_unc',
				'project_type',
				'resolution',
				'status',
				'technique',
				'year',
				'tb',
				'has_server_folder',
			]}
		validator = validate.ValidateProject(values2, lazy=True)
		validator.validate(
			validate_code  = mode == 'create' if validate_code is None else validate_code,
			validate_name  = mode == 'create' if assert_unique is None else assert_unique,
			assert_unique  = mode == 'create' if validate_name is None else validate_name
		)
		return validator

	def check_similar_names(self, name='', code=''):
		"""Validates the project values using `qshot.api.project.validate`"""
		return validate.check_similar_names(name, code)

	def _get_code(self, name):
		"""Generates a code for the project based on the name."""
		return str_safe(name).lower()

	def _get_projectdir(self, project_type='', brand='', year=None, code='', unc=False, **swallow):
		"""
		Generates the directory path for the project based on various criteria.
		"""
		# Define the directory template based on project type
		if project_type in ('Feature Film', 'Short Film'):
			template = (
			    u'//storage.qvisten.no/film/{code}/feature'
			    if unc
			    else u'N:/{code}/feature'
			)
		else:
			template = (
			    u'//storage.qvisten.no/reklamefilm/{brand}/{year}_{code}'
			    if unc
			    else u'Q:/{brand}/{year}_{code}'
			)

		# Return the formatted directory path
		return template.format(
		    project_type = project_type or '{project_type}',
		    brand = str_safe(brand).lower() if brand else '{brand}',
		    year = year or '{year}',
		    code = code or '{code}',
		)

	def save(self, data):
		"""Creates a new project or updates an existing one."""
		data = data.copy()
		if 'id' in data and data['id'] == 0:
			data.pop('id')
		thumbnail = data.pop('thumbnail_path', '')
		if self.window:
			try:
				project = api_project.create_project(
					assert_unique=False, return_type='dict', **data
				)
			except Exception as err:
				from qshot.lib.qdebug.widgets import showTracebackDialog
				showTracebackDialog(self.window, err, exec_=True)
		else:
			project = api_project.create_project(return_type='dict', **data)
		if thumbnail:
			from qshot.thumbnail.create_thumbnail import create
			create(project, source=thumbnail)

		self.refresh_context(project=project)
		return project

	def update(self, data):
		from qshot.api.update import batch_update
		projectcode = data.pop('code', 'some project')
		batch_update(
			'Project', [data],
			activity={
				'group': 'create_project_app',
				'entity_code': projectcode,
				'projectname': projectcode,
				'text': 'Updated  %s' % ', '.join([
					k for k in data if k not in ('id', 'entity_type')
					]),
				'project_id': data['id'],
			},
			commit_for_real=True,
			recycle=True
		)
		self.context.project.update(data)
		self.refresh_context(project=self.context.project)

	def something_happened(self, action, args):
		if action=='created_taskgroup':
			# Do this better later
			self.window.editTaskGroups.refresh()
		else:
			qshot.RAISE_HELL('something_happened: %s' % action)


class Context(qshot.sdict):
	def __init__(self, *args, **kwargs):
		super(Context, self).__init__(*args, **kwargs)
		self.project = None
