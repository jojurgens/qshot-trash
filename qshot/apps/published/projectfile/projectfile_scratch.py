import sys
import qshot
from qshot.sql.model import Asset, ProjectFile
import qshot.icons2 as qicons
import qshot.ui.icons.qrc
import qshot.ui.icons_gui.gui_qrc
from qshot import Path
import qshot.api as api
from qshot._config.step import STEPS3
from qshot.sql.model import ProjectFile as Prf
from qshot.apps.published.published_window_scratch \
     import is_loaded_in_hostapp, is_referenced_in_hostapp, reference_is_loaded

import qshot.loggers as _loggers
_LOGNAME = _loggers.get_logname(__file__)
LOG = _loggers.register_logger(_LOGNAME)


def _clean_path(path, path_root):
	path_root = path_root.replace('\\','/')
	path = path.replace('\\','/')
	path = path.replace(path_root, '')
	if path.startswith('/'):
		return path[1:]
	return path

def load(self, entities, loadWhat, filters):
	filters = filters or {}
	db_files = _get_projectfiles2(entities, loadWhat, filters, multi_select=True)
	db_files_by_entity = {}
	for f in db_files:
		db_files_by_entity.setdefault(f['asset_id'], {})
		path_root = f['entity'].project.path_root
		path_base = _clean_path(f['path_base'], path_root)
		db_files_by_entity[f['asset_id']][path_base] = f
	files = db_files

	dict((f['path_base'],f) for f in db_files)

	# Can't use context.get_default_paths(), since we may have multiple
	# entities selected
	files2 = files[:]
	del(files)
	default_paths = get_default_paths(entities)
	#default_paths2 = self.APP.context.get_default_paths()

	for f in default_paths:
		if 'step' in filters and f['step'] != filters['step']:
			continue
		path_root = f['entity'].project.path_root
		base_path = _clean_path(f['code'], path_root)
		if base_path not in db_files_by_entity.get(f['entity']['id'], {}):
			#f['id'] = f['code']
			f['link_code'] = f['entity']['code']
			f['assetname'] = f['entity']['code']
			f['link_type'] = 'Asset'
			files2.append(f)


	"""HACKY CODE ALERT 1"""
	# Add entity to each file instance
	# Gonna do some fancy context stuff with this
	# This is just soooo hacky
	files3 = []
	for f in files2:
		if filters.get('published'):
			if not f['pub']['exists']:
				continue
		if filters.get('exists'):
			if not f['dev']['exists'] and not f['pub']['exists']:
				continue

		entity = f['entity']
		f['step'] = STEPS3['Asset'][f['step']]
		#tasks_w_step = [t for t in entity['tasks'] if t['step']==f['step']]
		f['project'] =  entity['project']
		f['full_path'] = f['code']
		if f['project']['path_root'].replace('\\','/') not in f['full_path'].replace('\\','/'):
			# todo normpath
			f['full_path'] = f['project']['path_root'] + '/' + f['full_path']

		f['context_data'] = {
		    'filepath': f['code'],
		    'entity': entity,
		    'step': {'code': f['step'], 'name': f['step'].capitalize()},
		    'project': entity['project']
		}
		files3.append(f)
	del(files2)
	files = files3
	del(files3)

	"""HACKY CODE ALERT 2"""

	# TODO: Check file exists/date in thread if not filtering by file exists/published

	for f in files:
		f['code'] = '%s/%04d' % (f['entity']['code'].lower(),
		                       f['step'].weight)
	files = sorted(files,key=lambda x: x['code'])

	for f in files:
		for k,v in f['dev'].items():
			f['dev_'+k] = v
		for k,v in f['pub'].items():
			f['pub_'+k] = v
		for k in ('type','path_root','path_ref'):
			f['asset_'+k] = f['entity'][k]

	return files


def _get_projectfiles2(entities, loadWhat, filters, multi_select):
	""" Get all database records for projectfiles linked to given assets"""
	filters = filters or {}
	entities_by_id = dict((int(x.id),x) for x in entities)
	query = Prf.query(Prf,
	                  Asset.code.label('asset_path_root'),
	                  Asset.code.label('asset_path_base'),
	                  Asset.code.label('assetname'),
	                  Asset.id.label('asset_id'))\
	    .join((Asset, Prf.assets))\
	    .filter(Prf.assets.any(id=entities_by_id.keys()))

	# filter hack @9e4901
	if 'step' in filters:
		query = query.filter(Prf.step==filters['step'])
	querystr = api.format_query(query)
	querystr = querystr.replace('`Asset`.id = [','`Asset`.id IN (')\
	    .replace(']))',')))')
	#.join((Department, Group.departments)).filter(Department.name == 'R&D')

	# execute the query
	all_files = api.db.execute(querystr)
	print 'Result: %i files\n' % len(all_files)
	entities = dict((x.id,x) for x in entities)
	for f in all_files:
		f['HORE'] = 'siduejhde39'
		f['entity'] = entities[f['asset_id']]
		f['entity_type'] = 'ProjectFile'

		# fuck me, what a hack - faen3812
		# set file_exists, file_created, etc for dev file
		f['dev'] = qshot.api.publish.get_fucking_filedata(f['code'])

		# same for published file
		mb = f['code'].replace('/dev/','/').replace('.ma','.mb')
		f['pub'] = qshot.api.publish.get_fucking_filedata(mb)

		# HACK HACK HACK @faen3812
		# This shit is done on default (none existing) paths as well
	return all_files


def get_default_paths(entities):
	"""Same as ``Context.get_default_paths()``"""
	from qshot.core import get_steps
	#steps = get_steps(entities[0]['entity_type'], entities[0]['projectname'])
	paths = []
	for entity in entities:
		if entity.entity_type=='Asset':
			import qshot.projectpaths.assetpath as asspth
			entity_paths = asspth.get_all(entity.project, entity,
			                              flatten=True, qshot_gui_hack=True)
			for f in entity_paths:
				f_exists = f.exists()
				if f_exists:
					f_date = f.modified().str
				else:
					f_date = ''
				entry ={
				    'entity_type': 'ProjectFile',
				    'code':        f.str,
				    'name':        f.stem,
				    'id':          None,
				    'step':        f.step,
				    'master':      '.ma' in f, # hacketi
				    'public':      '.mb' in f, # hop
				    'category':    'Master' if f.is_master else ('Public' if f.is_public else ''),
				    'type':        'File'   if f.isfile    else ('Folder' if f.isdir else ''),
				    'path':         f,
				    'obj':          f}

				if f.isfile:
					# fuck me, what a hack - faen3812
					# set file_exists, file_created, etc for dev file
					#data[-1]['file_type'] = f.ext[1:]
					entry['dev'] = qshot.api.publish.get_fucking_filedata(f)

					# same for published file
					f = f.replace('/dev/','/').replace('.ma','.mb')
					entry['pub'] = qshot.api.publish.get_fucking_filedata(f)

				if entry['master']:
					entry['entity'] = entity
					paths.append(entry)
		else:
			raise NotImplementedError(entity.entity_type)
	return paths


def _get_latest_files(files):
	filedict = {}
	for f in files:
		key = f['name'].split('-v')[0]
		filedict.setdefault(key, [])
		filedict[key].append(f)
	ffiles = [f[-1] for f in filedict.values()]
	return ffiles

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


def size_pretty(path, size=None):
	'''Returns file size formatted as ``14kb``, ``2mb``, etc.'''
	size = size and size or os_path.getsize(path)
	suffixes = [("bytes",2**10), ("kb",2**20), ("mb",2**30), ("gb",2**40), ("tb",2**50)]
	for suf, lim in suffixes:
		if size > lim:
			continue
		else:
			value = round(size/float(lim/2**10),1)
			if suf in ('bytes','kb') or value > 100:
				value = int(value)
			return '%s %s' % (value, suf)


import qshot.lib.helpers as h
def summaryCell_setCelldata(self):
	data = self._rowSourceData.copy()
	data, filedata = _get_display_data(data)
	self.value = data
	self.value_display = _html(data, filedata, False)
	return self.value_display


def _html(data, filedata, card):
	data['card'] = '<br>' if card else ''
##	data['full_path'] = data['full_path'].replace('/','\\')
	if card and data['warnings']:
		data['warnings'] = '<br>' + data['warnings'].replace(' - Dev','Dev')\
		                                            .replace(' - Pub','Pub')
	if filedata['exists']:
		text = (u'{step_icon} <font color={name_color}><b>{name}</b></font>{warnings}'
		        u' {version}{icon_ip}{file_loaded}'
		        u'<br><b>{artist}</b>{file_size_pretty} - {faen3812[modified_str]} {card}({faen3812[age]})<br>'
		        u'<!--{file_icon}--> <font color=#B4B4B4>{full_path}</font><br>').format(**data)
	else:
		text = (u'{step_icon} <font color=grey><b>{name}</b></font>'
		        u' {version} - {icon_ip}'
		        u'<font color=grey><br>No file exists<br>'
		        u'<!--{file_icon}--> {code}</font><br>').format(**data)
	return text


def _get_display_data(data):
	data['code'] = data['code'].replace('\\','/')
	data['step_icon'] = (qicons.getStepIcon(data['step'], html=False)\
	                     if data['step'] else '')
	filedata = {}
	if data['dev']['exists']:
		filedata = data['dev'] # qconfig
	else:
		filedata = data['pub'] # qconfig
	data['faen3812'] = filedata

	data['icon_ip'] = ''#qicons.getStatusIcon('ip')
	data['artist'] = ''
	data['modified_str'] = filedata['modified_str']

	data['file_icon'] = _getFileIcon(data)

	if is_loaded_in_hostapp(data['full_path']):
		data['name_color'] = 'yellow'
		data['file_loaded'] = '<font color=grey> (Loaded)</font>'
	elif is_referenced_in_hostapp(data['full_path']):
		if reference_is_loaded(data['full_path']):
			data['name_color'] = '#FFF5A0'
			data['file_loaded'] = '<font color=grey> (Referenced)</font>'
		else:
			data['name_color'] = '#E1C36E'
			data['file_loaded'] = '<font color=grey> (Unloaded reference)</font>'
	else:
		data['name_color'] = 'lightblue'
		data['file_loaded'] = ''

	if data.get('version'):
		data['version'] = '<font color=#B4B4B4> v%03d </font>' % data['version']
	else:
		data['version'] = ''

	# '<!--<img src=":/icons/transparent" width=1000 height=5>'

	data['warnings'] = data['file_size_pretty'] = ''
	if filedata['exists']:
		if not data['dev']['exists']:
			data['warnings'] += '<font color=grey> - Published only, no ma file</font>'
		if not data['pub']['exists']:
			data['warnings'] += '<font color=grey> - Dev only, no mb file</font>'
		if not data['id']:
			data['warnings'] += '<font color=grey> - Not registered</font>'

		if data['faen3812']['size_bytes']:
			import qshot.lib.qpath.pathstr as pathstr
			data['file_size_pretty'] = size_pretty('', data['faen3812']['size_bytes'])
		else:
			data['file_size_pretty'] = ''

	return data, filedata


def _get_card_html(data):
	data, filedata = _get_display_data(data)
##	if 'step' in data:
##		data['step_icon'] = qicons.getStepIcon(data['step'], html=False)
##	else:
##		data['step_icon'] = ''
##	data['icon_ip'] = qicons.getStatusIcon('ip')

	#data['file_icon']= '<img src=":/filetypes/document">'
	#for ext in ('mb','ma','abc',('yaml','txt'),('xgen','xml')):
	#	if isinstance(ext, str):
	#		if data['code'].lower().endswith(ext):
	#			data['file_icon']= '<img src=":/filetypes/%s">' % ext
	#	elif data['code'].lower().endswith(ext[0]):
	#		data['file_icon']= '<img src=":/filetypes/%s">' % ext[1]

##	if data.get('version'):
##		data['version'] = '<font color=#B4B4B4> v%03d </font>' % data['version']
##	else:
##		data['version'] = ''
##
##	text = '{step_icon} <font color=lightblue><b>{name}</b></font> {version} - {icon_ip}'.format(**data)
##
####			text += ('<br>'
##			         '<b>Raymond</b>'
##			         '<br>'
##			         'Saved 2016-02-01 17:46:28<br>(2 days ago)'
##			         '<br><br>'
##			         'Published').format(**data)
####		             '<img src=":/icons/transparent" width=10 height=5>'
####		             '{file_icon} <font color=#B4B4B4>{code}</font><br>').format(**data)
	text = _html(data, filedata, True)
	return text, data
##	text = (u'{step_icon} <font color={name_color}><b>{name}</b></font>{warnings}'
##	        u' {version}{icon_ip}{file_loaded}'
##	        u'<br><b>{artist}</b>{file_size_pretty} - {faen3812[modified_str]} ({faen3812[age]})<br>'
##	        u'<!--{file_icon}--> <font color=#B4B4B4>{code}</font><br>').format(**data)
##
##	return text, data

def _getFileIcon(data):
	file_icon= '<img src=":/filetypes/document">'
	for ext in ('mb','ma','abc',('yaml','txt'),('xgen','xml')):
		if isinstance(ext, str):
			if data['code'].lower().endswith(ext):
				file_icon= '<img src=":/filetypes/%s">' % ext
		elif data['code'].lower().endswith(ext[0]):
			file_icon= '<img src=":/filetypes/%s">' % ext[1]
	return file_icon