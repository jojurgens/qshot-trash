import sys
import qshot
from qshot.sql.model import Asset, ProjectFile
import qshot.icons2 as qicons
import qshot.ui.icons.qrc
import qshot.ui.icons_gui.gui_qrc
from qshot import Path
import qshot.api as api
from qshot.sql.model import ProjectFile as Prf
import qshot.loggers as _loggers
_LOGNAME = _loggers.get_logname(__file__)
LOG = _loggers.register_logger(_LOGNAME)



def load(self, entity, context, loadWhat='latest_workFiles', steps=None):
	if isinstance(entity, basestring):
		return [] # should return files for all assets of type
	if not entity:
		return []
	path_root = entity['project']['path_root'].replace('\\', '/')+'/'

	# get all projectfiles linked to given asset
	query = Prf.query()\
	    .filter(Prf.assets.any(id=entity['id']))

	# The default query gives us all the projectfiles on given asset - filter by
	# workfile, release or public
	if 'workfiles' in loadWhat:
		query = query.filter(Prf.category=='workfile')
	elif loadWhat=='public':
		query = query.filter(Prf.category=='public')

	# execute the query
	all_files = api.ConnectionWrapper().execute(query)
	[f.__setitem__('entity_type', 'ProjectFile') for f in all_files]

	def get_latest_files(files):
		filedict = {}
		for f in files:
			key = f['name'].split('-v')[0]
			filedict.setdefault(key, [])
			filedict[key].append(f)
		ffiles = [f[-1] for f in filedict.values()]
		return ffiles

	# order files into dict by category (workfile, release, public). We will be
	# displaying only some of these categories, depending on ``loadWhat``
	files_by_category = {'workfile':[],'release':[],'public':[]}
	for f in all_files:
		files_by_category.setdefault(f['category'], [])
		files_by_category[f['category']].append(f)

	if loadWhat ==  'all_workFiles':
		files = [f for f in files_by_category['workfile']]
	elif loadWhat == 'latest_workfiles':
		files = get_latest_files(files_by_category['workfile'])
	else:
		files = all_files
	del(all_files, loadWhat)

	db_files_by_relpath = dict((f['path_base'],f) for f in files)

	"""HACKY CODE ALERT"""
	# Now we have all the files that have been registered/published.
	# Get the default paths for files that DONT exist.
	# This uses the projectpaths.assetpath module, which is kind of weak
	# and will be refactored a lot at some point
	import qshot.projectpaths.assetpath as asspth
	#asspaths = asspth.assetdir(entity['project'], entity)

	default_paths = [f for f in asspth.get_all(entity['project'], entity,
	                                           flatten=True, qshot_gui_hack=True)
	                 if f['master']]

	for f in default_paths:
		base_path = f['code'].replace('\\', '/').replace(path_root, '')
		if base_path not in db_files_by_relpath:
			#f['id'] = f['code']
			files.append(f)


	"""HACKY CODE ALERT 2"""
	# Add entity to each file instance
	# Gonna do some fancy context stuff with this
	# This is just soooo hacky
	for f in files:
		tasks_w_step = [t for t in entity['tasks'] if t['step']==f['step']]
		f['project'] =  entity['project']
		f['full_path'] = f['code']
		if f['project']['path_root'] not in f['full_path']:
			f['full_path'] = f['project']['path_root'] + '/' + f['full_path']

##		if not f['file_exists']:
##			print 'update_filedata', f['full_path']
##			api.publish.update_filedata(f, f['full_path'])
##			if f['file_exists']:
##				print 'Found unregistered file', f['full_path']


		f['context_data'] = {
		   'filepath': f['code'],
		   'entity': entity,
		   'step': {'code': f['step'], 'name': f['step'].capitalize()},
		   'project': entity['project'],
		   'task': tasks_w_step[0] if tasks_w_step else None
		}

	# Check file exists/date in thread
	## scan_files(self.widget, context, files[:])#[f['full_path'] for f in files])
	return files


# Check file exists/date in thread
"""
from qshot.qt import QtGui,QtCore,Qt,NoCrashThread
class _ScanFilesThread(NoCrashThread):
	scannedFiles = QtCore.Signal(list)

	def __init__(self, parent, files):
		super(_ScanFilesThread, self).__init__(parent)
		self._files = files

	def run(self):
		result = []
		for f in self._files:
			result.append((f, Path(f['full_path']).exists()))
		self.scannedFiles.emit(result)
		del(self._files)



def scan_files(widget, context, filepaths):
	def found_files_callback(files):
		changes = []
		for f, exists in files:
			if f['file_exists'] != exists:
				widget

	scanner = _ScanFilesThread(widget, filepaths)
	scanner.scannedFiles.connect(found_files_callback)
	scanner.start(secretArgument=939202)
	"""

import qshot.lib.helpers as h
def summaryCell_setCelldata(self):
	data = self._rowSourceData.copy()
	data['code'] = data['code'].replace('\\','/')
	data['step_icon'] = (qicons.getStepIcon(data['step'], html=False)\
	                     if data['step'] else '')
	if data['file_exists']:
		try:
			data['file_modified'] = Path(data['code']).modified().datetime
		except:
			pass
		data['file_age'] = h.time_ago(data['file_modified'])

	data['icon_ip'] = ''#qicons.getStatusIcon('ip')
	data['artist'] = ''
	if data['file_exists']:
		data['file_modified_str'] = data['file_modified'].strftime('%Y-%m-%d, %H:%M')

	data = _getFileIcon(data)

	data['name_color'] = 'lightblue'
	data['file_loaded'] = ''
	if 'maya' in sys.executable:
		import pymel.core as pc
		if pc.sceneName() == data['code']:
			data['name_color'] = 'yellow'
			data['file_loaded'] = '<font color=grey> (Loaded)</font>'

	try:
		if data.get('version'):
			data['version'] = '<font color=#B4B4B4> v%03d </font>' % data['version']
		else:
			data['version'] = ''

		# '<!--<img src=":/icons/transparent" width=1000 height=5>'

		if data['file_exists']:
			text = ('{step_icon} <font color={name_color}><b>{name}</b></font>'
			       ' {version}{icon_ip}{file_loaded}'
			       '<br><b>{artist}</b>{file_modified_str} ({file_age})<br>'
			       '<!--{file_icon}--> <font color=#B4B4B4>{code}</font><br>').format(**data)
		else:
			text = ('{step_icon} <font color=grey><b>{name}</b></font>'
			       ' {version} - {icon_ip}'
			       '<font color=grey><br>No file exists<br>'
			       '<!--{file_icon}--> {code}</font><br>').format(**data)
		self.value = self.value_display = text
	except Exception as err:
		self.value = self.value_display = repr(err)
	return self.value_display

def _getFileIcon(data):
	data['file_icon']= '<img src=":/filetypes/document">'
	for ext in ('mb','ma','abc',('yaml','txt'),('xgen','xml')):
		if isinstance(ext, str):
			if data['code'].lower().endswith(ext):
				data['file_icon']= '<img src=":/filetypes/%s">' % ext
		elif data['code'].lower().endswith(ext[0]):
			data['file_icon']= '<img src=":/filetypes/%s">' % ext[1]

	return data


def register_new_workfile(filepath, context, operation, message=''):
	LOG.debug("register_new_workfile: '%s' '%s'" % (filepath, context))
	import qshot.api.publish as publish
	if operation=='register_default_file':
		message = 'Default file created by Qshot Loader'
	elif operation=='register_existing_file':
		message = 'Registered already existing file'
	elif operation=='SaveShitBang':
		pass
	else:
		raise qshot.ArgumentError('Unknown operation: %s' % operation)


	wf_record = publish.register_workfile(context.entity_type, context.project, context.entity,
	                                      'workfile', context.step, filepath)
	pub_record = publish.register_publish(wf_record,
	                                      release_files = None,
	                                      public_files = None,
	                                      #name = '{step}-{i:>03d}'.format(code=code, step=step,i=i+1),
	                                      message = message,
	                                      thumbnail = '')
	LOG.debug("register_new_workfile done: workfile: %s, publish=%s" % (wf_record, pub_record))
	#self.loadFileList([self.currentEntity]) # reload
	return wf_record, pub_record, context