from __future__ import division, print_function as _print_function # has division

import logging
import qshot
import qshot.constants as c
from qpath import Path
import qshot.api as api
import qshot.api as api
import qshot.sql.model as m

import qload
from qload import publish_scratch
from qload import requests

LOG = logging.getLogger(__name__)


class DefaultFile(qshot.sdict):
	def __init__(self, *args, **kwargs):
		super(DefaultFile, self).__init__(*args, **kwargs)
		self.is_public = None
		self.is_master = None
		self.is_file = True
		self.is_dir = False

def get_projectfiles2(entities, filters):
	""" Get all database records for projectfiles linked to given assets.

	`filters`: Dict with options for *exists*, *published* *step*
	"""
	# called by:
	import qload.load; qload.load.load_filelist

	filters = filters or {}
	entities_by_id = dict((int(x['id']),x) for x in entities)
	ProjFile = m.ProjectFile

	LOG.debug('get_projectfiles from db for %i entities (%i filters)'
			  % (len(entities), len([x for x in filters.values() if x])))

	query = (ProjFile.query(ProjFile,
	                     m.Asset.code.label('asset_path_root'),
	                     m.Asset.code.label('asset_path_base'),
	                     m.Asset.code.label('assetname'),
	                     m.Asset.id.label('asset_id'))
	                .join((m.Asset, ProjFile.assets))
	                .filter(ProjFile.assets.any(id=entities_by_id.keys())))

	# filter hack @9e4901
	if 'step' in filters:
		if isinstance(filters['step'], basestring):
			qshot.RAISE_HELL('step argument should be list')
			query = query.filter(ProjFile.step==filters['step'])
		else:
			query = query.filter(ProjFile.step.in_(filters['step']))
	querystr = api.format_query(query)
	querystr = querystr.replace('`Asset`.id = [','`Asset`.id IN (')\
		                 .replace(']))',')))')
	all_files = requests.execute_query(querystr)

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
			# FUCK this incompetent shit code!
			#import qshot.projectpaths.assetpath_old as asspth
			#entity_paths = asspth.get_all(entity['project'], entity, steps=steps,
			#                              flatten=True, qshot_gui_hack=True)
			# Just use new qtemplate and hope for the best!
			import qtemplates.asset as asp
			entity_paths = asp.default_files(entity, flatten=True)

			# from 3.0 beta - probably deleted - list of files should be dict, not AssetPath instances
			for f in entity_paths:
				# Construct dicts containing same data as ProjectFile entries
				##f_exists = f.exists()
				##if f_exists:
				##	f_date = f.modified().str
				##else:
				##	f_date = ''
				if not getattr(f, 'step', None):
					#print 'STEP MISSING', f.__class__.__name__, f
					continue

				# Ugly backwards compat hacking while switching to qtemplates
				is_file = getattr(f, '_is_file', getattr(f, 'is_file', True))
				is_dir  = getattr(f, '_is_dir', getattr(f, 'isdir', True))
				entry = {
				    'thumbnail': publish_scratch._DEFAULT_THUMBNAIL,
				    'entity_type': 'ProjectFile',
				    'code':        f.str,
				    'name':        f.stem,
				    'id':          None,
				    c.qload.pf_step: getattr(f, 'step', '<step>'),
				    'master':      '.ma' in f, # hacketi
				    'public':      '.mb' in f, # hop
				    'category':    'Master' if f.is_master else ('Public' if f.is_public else ''),
				    'type':        'File'   if is_file else ('Folder' if is_dir else ''),
				    'path':         f,
				    'hello':        'sodio9wsdo9',
					'_DEFAULT_PLACEHOLDER': True,
				    'obj':          f}

				##if 1:# f.isfile - it ALWAYS is now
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