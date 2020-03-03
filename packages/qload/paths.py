from __future__ import division, print_function as _print_function # has division

import logging
import qshot
from qshot import constants as c
from qpath import Path
import qshot.api as api
import qshot.api as api
import qshot35.api as api3
import qshot.sql.model as m2
import qshot35.sql.model as m3
#from qshot.sql.model import ProjectFile as Prf
#from qshot.sql.model import Asset
import publish_scratch
import qload

LOG = logging.getLogger('qload.paths')


class DefaultFile(qshot.sdict):
	def __init__(self, *args, **kwargs):
		super(DefaultFile, self).__init__(*args, **kwargs)
		self.is_public = None
		self.is_master = None
		self.is_file = True
		self.is_dir = False

def get_projectfiles2(entities, loadWhat, filters, multi_select):
	""" Get all database records for projectfiles linked to given assets"""
	LOG.debug('get_projectfiles2')
	filters = filters or {}
	entities_by_id = dict((int(x['id']),x) for x in entities)

	query2 = (m2.ProjectFile.query(m2.ProjectFile,
								   m2.Asset.code.label('asset_path_root'),
								   m2.Asset.code.label('asset_path_base'),
								   m2.Asset.code.label('assetname'),
								   m2.Asset.id.label('asset_id'))
			                .join((m2.Asset, m2.ProjectFile.assets))
							.filter(m2.ProjectFile.assets.any(id=entities_by_id.keys())))

	# filter hack @9e4901
	if 'step' in filters:
		query2 = query2.filter(Prf.step==filters['step'])
	querystr2 = api.format_query(query2)
	querystr2 = querystr2.replace('`Asset`.id = [','`Asset`.id IN (')\
		                 .replace(']))',')))')



	query3 = (m3.ProjectFile.query(m3.ProjectFile,
								   m3.Asset.code.label('asset_path_root'),
								   m3.Asset.code.label('asset_path_base'),
								   m3.Asset.code.label('assetname'),
								   m3.Asset.id.label('asset_id'))
			                .join((m3.Asset, m3.ProjectFile.assets))
							.filter(m3.ProjectFile.assets.any(id=entities_by_id.keys())))

	# filter hack @9e4901
	if 'step' in filters:
		query3 = query3.filter(Prf.step==filters['step'])
	querystr3 = api3.format_query(query3)
	querystr3 = querystr3.replace('`Asset`.id = [','`Asset`.id IN (')\
		                 .replace(']))',')))')


	# execute the query
	if qload.API3:
		all_files = api3.execute_query(querystr3)
		if qload.API_ASSERT:
			all_files_api = api.db.execute(querystr2)
			assert sorted([x['id'] for x in all_files]) == sorted([x['id'] for x in all_files_api])
	else:
		all_files = api.db.execute_query(querystr2)

	##print 'Result: %i files\n' % len(all_files)
	entities = dict((x['id'],x) for x in entities)
	for f in all_files:
		f['HORE'] = 'siduejhde39'
		f['entity'] = entities[f['asset_id']]
		f['entity_type'] = 'ProjectFile'

		# fuck me, what a hack - faen3812
		# set file_exists, file_created, etc for dev file
		f['dev'] = api.publish.get_fucking_filedata(f['code'], check_file=qload.CHECK_FILE)

		# Same for published file
		mb = f['code'].replace('/dev/','/').replace('.ma','.mb')
		f['pub'] = api.publish.get_fucking_filedata(mb, check_file=qload.CHECK_FILE)

		# HACK HACK HACK @faen3812
		# This shit is done on default (none existing) paths as well
	return map(qshot.sdict, all_files)



def get_default_paths(entities, steps=None):
	"""Same as ``Context.get_default_paths()``"""
	LOG.debug('get_default_paths')
	paths = []
	for entity in entities:
		if entity['entity_type']=='Asset':
			import qshot.projectpaths.assetpath_old as asspth
			entity_paths = asspth.get_all(entity['project'], entity, steps=steps,
			                              flatten=True, qshot_gui_hack=True)

			# from 3.0 beta - probably deleted - list of files should be dict, not AssetPath instances
			for f in entity_paths:
				f_exists = f.exists()
				if f_exists:
					f_date = f.modified().str
				else:
					f_date = ''
				if not getattr(f, 'step', None):
					#print 'STEP MISSING', f.__class__.__name__, f
					continue
				entry ={
				    'thumbnail': publish_scratch._DEFAULT_THUMBNAIL,
				    'entity_type': 'ProjectFile',
				    'code':        f.str,
				    'name':        f.stem,
				    'id':          None,
				    c.qload.pf_step: getattr(f, 'step', '<step>'),
				    'master':      '.ma' in f, # hacketi
				    'public':      '.mb' in f, # hop
				    'category':    'Master' if f.is_master else ('Public' if f.is_public else ''),
				    'type':        'File'   if f.isfile    else ('Folder' if f.isdir else ''),
				    'path':         f,
				    'hello':        'sodio9wsdo9',
				    'obj':          f}

				if f.isfile:
					# fuck me, what a hack - faen3812
					# set file_exists, file_created, etc for dev file
					#data[-1]['file_type'] = f.ext[1:]
					entry['dev'] = api.publish.get_fucking_filedata(f, check_file=qload.CHECK_FILE)

					# same for published file
					f = f.replace('/dev/','/').replace('.ma','.mb')
					entry['pub'] = api.publish.get_fucking_filedata(f, check_file=qload.CHECK_FILE)

				if entry['master']:
					entry['entity'] = entity
					entry = DefaultFile(entry)
					paths.append(entry)

		elif qshot.QLOAD_SHOTS: # qshot.debug.QLOAD_SHOW_SHOTS
			shot = qshot._entity_dict(entities[0])
			animfile = 'N:/knerten4/footage/{seqname}/shots/{code}/anim/{code}_anim.ma'.format(**shot)
			paths = [{'category': 'Master',
			          'code': animfile,
			          'dev': {'age': None,
			                  'created': None,
			                  'exists': False,
			                  'ext': u'ma',
			                  'last_seen': None,
			                  'modified': None,
			                  'modified_str': None,
			                  'path':  animfile,
			                  'size_bytes': None,
			                  'size_mb': None},
			          'entity': entities[0],
			          'entity_type': 'ProjectFile',
			          'id': None,
			          'master': True,
			          'name': shot['code'],
			          #'obj': MayaScene(u'N:/knerten4/asset/char/baby_knerten/look/dev/baby_knerten_look.ma'),
			          'pub': {'age': None,
			                  'created': None,
			                  'exists': False,
			                  'ext': u'mb',
			                  'last_seen': None,
			                  'modified': None,
			                  'modified_str': None,
			                  'path': animfile,
			                  'size_bytes': None,
			                  'size_mb': None},
			          'public': True,
			          'step': 'anim',
			          'type': 'File'}]
	return paths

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
			value = round(size / (lim / 2**10), 1)
			if suf in ('bytes','kb') or value > 100:
				value = int(value)
			return '%s %s' % (value, suf)

def setExplorerWidgetPath(panel, context, itemData):
	LOG.debug('setExplorerWidgetPath')
	if not itemData:
		panel.hide_widgets()
	else:
		path = Path(context.filepath)
		requested = parent = path.parent
		select_file = path
		warning = ''
		if not parent.exists() and parent.endswith('/dev'):
			parent = parent.parent
			select_file = path.replace('/dev/','/').replace('.ma','.mb')
			if not parent.exists():
				warning = 'Showing nearest existing parent folder'

		panel.do_set_folder_refactoring(parent, select_file,
		                                warning_text=warning)
		panel.show_widgets()