import os, sys, time
import datetime as dt
import qshot
import qshot.api as api
from qshot import constants as c
from qpath import Path
from qshot.qt import QtGui, QtCore, Qt
import qshot.icons2 as qicons
from qshot.config.tasks.step import STEPS3
import qshot.apps.published as qload
import qshot.apps.published.lib as lib
import qshot.apps.published.paths as paths
import qshot.apps.published.requests as requests
import qshot.sql.model as m
import __init__ as qload
from publish_scratch import MISSING_FILES_THUMBNAIL, _DEFAULT_THUMBNAIL

import qshot.loggers2 as _loggers
LOG = _loggers.getLogger('qload.load')

def load_filelist(self, entities, loadWhat, filters):
	"""Goddamn hack"""
	LOG.debug("%i entities, loadWhat='%s'" % (len(entities), loadWhat))
	filters = filters or {}
	db_files = paths.get_projectfiles2(entities, loadWhat, filters, multi_select=True)
	db_files_by_entity = {}
	for f in db_files:
		db_files_by_entity.setdefault(f['asset_id'], {})
		path_root = f['entity']['project'].path_root
		path_base = lib.clean_path(f['path_base'], path_root)
		db_files_by_entity[f['asset_id']][path_base] = f

	dict((f['path_base'],f) for f in db_files)

	# Can't use context.get_default_paths(), since we may have multiple
	# entities selected
	files2 = db_files[:]
	default_paths = paths.get_default_paths(entities)
	for f in default_paths:
		if 'step' in filters and f['step'] != filters['step']:
			continue
		path_root = f['entity']['project'].path_root
		base_path = lib.clean_path(f['code'], path_root)
		if base_path not in db_files_by_entity.get(f['entity']['id'], {}):
			f['link_code'] = f['entity']['code']
			f['assetname'] = f['entity']['code']
			if qload.SHOW_SHOTS:
				qshot.config.beta.qload_show_shots
				f['link_type'] = f['entity']['entity_type']
			else:
				f['link_type'] = 'Asset'
			f['placeholder'] = True
			files2.append(f)
		else:
			f['placeholder'] = False

	"""HACKY CODE ALERT 1"""
	# Add entity to each file instance
	# Gonna do some fancy context stuff with this
	# This is just soooo hacky
	files3 = []
	for f in files2:
		only_pub_exists = not f['dev']['exists'] and f['pub']['exists']
		is_maya_file = f.get('file_ext','ma') in ('ma','mb')

		if filters.get('published'):
			if not f['pub']['exists']:
				continue
		if filters.get('exists'):
			if not f['dev']['exists'] and not f['pub']['exists']:
				continue

		_thumbnail_hack(f, is_maya_file, only_pub_exists)

		# goddamn hacking:
		if 'file_ext' not in f:
			if only_pub_exists:
				f['name'] += '.' + Path(f['pub']['path']).ext2
			else:
				f['name'] += '.' + Path(f['dev']['path']).ext2
		else:
			f['name'] += '.'+f['file_ext']

		entity = f['entity']
		STEP = c.qload.pf_step
		if qshot.config.beta.qload_show_shots:
			f[STEP] = STEPS3[entity['entity_type']][f[STEP]]
		else:
			f[STEP] = STEPS3['Asset'][f[STEP]]

		#tasks_w_step = [t for t in entity['tasks'] if t['step']==f['step']]
		f['project'] =  entity['project']
		f['full_path'] = f['code']
		if f['project']['path_root'].replace('\\','/') not in f['full_path'].replace('\\','/'):
			# todo normpath
			f['full_path'] = f['project']['path_root'] + '/' + f['full_path']

		f['context_data'] = {
		    'filepath': f['code'],
		    'entity': entity,
		    STEP: {'code': f[STEP], 'name': f['step'].capitalize()},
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
			if k in f['entity']:
				f['asset_'+k] = f['entity'][k]

	return files

def load_custom_filelist(window):
	LOG.info('')
	import qshot.api.cache as cache
	prj = cache.ProjectCache.get('qshot_test_project')
	entities = [
	    {'code': u'arild',      'step':'model', 'entity_type': 'Asset', 'path_root': None, 'project': prj, 'type': u'Char', 'id': 6658L, 'path_ref': None},
	    {'code': u'dog',        'step':'rig',   'entity_type': 'Asset', 'path_root': None, 'project': prj, 'type': u'Animal', 'id': 7048L, 'path_ref': u'fitta'},
	    {'code': u'bartek',     'step':'look',  'entity_type': 'Asset', 'path_root': None, 'project': prj, 'type': u'Char', 'id': 6659L, 'path_ref': None},
	    {'code': u'billy',      'step':'look',  'entity_type': 'Asset', 'path_root': None, 'project': prj, 'type': u'Char', 'id': 6666L, 'path_ref': None},
	    {'code': u'bob',        'step':'model', 'entity_type': 'Asset', 'path_root': None, 'project': prj, 'type': u'Char', 'id': 6665L, 'path_ref': None},
	    {'code': u'jaran',      'step':'rig',   'entity_type': 'Asset', 'path_root': None, 'project': prj, 'type': u'Char', 'id': 6657L, 'path_ref': None},
	    {'code': u'leif',       'step':'rig',   'entity_type': 'Asset', 'path_root': None, 'project': prj, 'type': u'Char', 'id': 6594L, 'path_ref': u'leif.mb'}
	]
	entities_by_step = {}
	for ent in entities:
		entities_by_step.setdefault(ent['step'],[])
		entities_by_step[ent['step']].append(ent)

	files = []
	for step, entities in entities_by_step.items():
		step_records = load_filelist(window, entities, None,
		                             {'step': u'model'})
		files.extend(step_records)

	selectFirstRow = True
	window.fileList.pageGrid.LOADER.fillGrid(files,
	                                     emit_selection_changed = not selectFirstRow,
	                                     caller = 'load_custom_filelist')


	# Select first, unless a previously saved selection has already been applied
	if selectFirstRow and not window.fileList.pageGrid.selectedItems():
		v = window.fileList.pageGrid.view3()
		v.selectRows(0)


def _thumbnail_hack(f, is_maya_file, only_pub_exists):
	if f.get('thumbnail'):
		current_thumbnail = Path(f['thumbnail']['thumbnail_path'])
		default_thumbnail = current_thumbnail.name in (Path(_DEFAULT_THUMBNAIL['thumbnail_path']).name,
		                                               Path(MISSING_FILES_THUMBNAIL['thumbnail_path']).name)
	else:
		current_thumbnail, default_thumbnail = None, True

	if is_maya_file:
		if only_pub_exists and default_thumbnail:
			f['thumbnail'] = _DEFAULT_THUMBNAIL
		elif not f['dev']['exists']:
			f['thumbnail'] = MISSING_FILES_THUMBNAIL


if 1:
	import actions
	def _onFileListClicked(self, view, selectedRowsData):
		LOG.debug('')
		publishPage, panel = None, None

		if self.panelVisible('publishEvents'):
			panel = self.getTab('publishEvents')
			publishPage = panel.content
			panel.clear()

			if not selectedRowsData:
				panel.clear()

		if not selectedRowsData:
			self.appx.clear_context()
			for widget in self._toolBar._actions.values():
				widget.setEnabled(False)
			return

		sourceData = selectedRowsData[0]
		self.appx.set_context(secret_argument=666, **sourceData['context_data'])

		actions._set_actions_enable(self, sourceData)

		# what kind of AMAZING mess is this. Passing the main page to
		# `loadSnapshotList` and then loading it from THERE
	 	loadSnapshotList(self, sourceData, publishPage,
		                 fuckingHackOhMyGod=sourceData['id'])


	def loadSnapshotList(self, sourceData, publishPage, just_the_path=False,
	                     fuckingHackOhMyGod=None):
		publishevents1 = []
		dirpath_relative = None
		path_full = None

		if isinstance(sourceData, basestring):
			path_full = sourceData
		else:
			path_full = sourceData['full_path']

		path_full = Path(path_full).fslash
		if path_full.isfile():
			path_full = path_full.parent
		LOG.info('loadSnapshotList - path_full: "%s"' % path_full)

		#publishevents2 = m.PublishEvent.find(
	    #    m.PublishEvent.path_full.like('%s%%' % path_full))
		publishevents = requests.publishevents_by_path(path_full)

		# infinite recurse on extract() - fuck it
		if publishevents and isinstance(publishevents[0], m.PublishEvent):
			publishevents = [x.__dict__.copy() for x in publishevents]
		else:
			publishevents = [x.DATA for x in publishevents]

		for x in publishevents:
			x['entity_type'] = 'PublishEvent'
			x['PROJECTFILE_WHORE_HACK'] = sourceData
			x['fuckingHackOhMyGod'] = fuckingHackOhMyGod
		#-----------------------------------------------------------------------
		""" HACKY CODE ALERT - PublishEvents sorting"""
		# `code` column is replaced with a number counting from newest record and down
		# worst hack of the week, to get sorting to work
		shatapp = dict((x['sourcefile_date'], x) for x in publishevents)
		#-----------------------------------------------------------------------

		import fnmatch
		if (isinstance(sourceData, basestring)
		    and fnmatch.fnmatch(sourceData, '*sabeltann*footage*')):
			_sabelSnapshotFailureFix(sourceData, shatapp)
		#dates.reverse()

		dates = sorted(shatapp.keys())
		files2 = []
		for i, d in enumerate(dates):
			x = shatapp[d]
			#x['SORT_FIELD'] = str(d)
			x['_CODE'] = x['code']
			x['code'] = '%05d' % i
			files2.append(x)
		files2.reverse()
		#publishevents =


		if publishPage:
			# What the FUCK is this for?
			publishPage.pageGrid.LOADER.fillGrid(files2,
			                                     emit_selection_changed=True,
			                                     caller='loadSnapshotList')
		return files2

	def _sabelSnapshotFailureFix(sourceData, shatapp):
		# From September to December on Sabel, publishevents weren't registered
		# on shots, so need to look for them in the actual snapshot folder
		snapshots_on_disk = {}
		tm = time.time()
		from qshot.lib.qpath.fastwalk import fastwalk
		for root, dirs, files in fastwalk(sourceData+'/_snapshots'):
			if any([x[0].endswith('.ma') for x in files]):
				snapdir = Path(root)
				mayafile = snapdir / [x[0] for x in files if x[0].endswith('.ma')][0]
				date = mayafile.modified().datetime# dt.datetime.strptime(mayafile, '%Y-%m-%d_%H.%M.%S')
				if date < dt.datetime(2018, 9, 14):
					continue

				thumbnail = {
			        'thumbnail_date': '2018-08-28 09:35:14',
			        'thumbnail_fit': '',
			        'thumbnail_origin': root + '/screengrab.png',
			        'thumbnail_path': root + '/screengrab.png',
			        'thumbnail_sizes': [(320, 180)],
			        'thumbnail_source': root + '/screengrab.png',
			        'thumbnail_source_date': str(date),
			        'thumbnail_source_dimensions': (999, 562),
			        'thumbnail_source_filesize': 64.24
			    }

				snapshots_on_disk[date] = {#.strftime('%Y-%m-%d_%H.%M.%S')] = {
			        'code': '{0}/{1}'.format(*snapdir.splitall()[-2:]),
			        'created_at': date,
			        'snapshot': True,
			        'publish': False,
			        'created_by_str': '',
			        'message': '',
			        'id': -1,
			        'link_type': 'Sequence',
			        'tagstr': '',
			        'link_name': mayafile.name.split('_')[0],
			        '_thumbnail': str(thumbnail)
			    }
		print('Lord jesus, {0:.2f}'.format(time.time()-tm))
		for on_disk, entry in snapshots_on_disk.items():
			if on_disk not in shatapp:
				shatapp[on_disk] = entry


	def load_assetlist(self, projectname):
		LOG.info("AssetTocWidget.load('%s')" % projectname)

		# hackety hock - we set task/asset id on each item, then we'll use
		# these two dicts to get hold of actual entity data
		self.lazyAssModelHack = {}

		self.projectname = projectname
		widget = self
		widget.clear()
		assets_sorted = fetch_assets_tasks(projectname)
		if not assets_sorted:
			return []

		if qshot.config.beta.qload_show_shots and qshot.USERNAME in ('jo','joju'): # qload.SHOW_SHOTS
			load_seqlist(projectname, widget, self)


		if qshot.USERNAME in ('jo','joju') and qload.SHOW_EXTRA_STUFF:
			for k in ('Favorites', 'Recent', 'References'):
				assetItem = QtGui.QTreeWidgetItem(widget)
				assetItem.setIcon(0, {'Favorites': qicons.icons.heart.QIcon,
				                      'Recent': qicons.icons.history.QIcon,
				                      'References': qicons.qshot.maya3_reference.QIcon}[k])
				widget.setFirstItemColumnSpanned(assetItem, True)
				assetItem.setData(0, Qt.DisplayRole, k)
				assetItem.setData(1, Qt.DisplayRole, k)
##				#self.lazyAssModelHack[('Asset','HACK',k)] = k

		for asstype in sorted(assets_sorted.keys()):
			assets = assets_sorted[asstype]
			typeItem = QtGui.QTreeWidgetItem(widget, [asstype])
			widget.setFirstItemColumnSpanned(typeItem, True)

			for ass in assets:
				stupidHack = ('Asset',ass['id'],ass['code'])
				assetItem = QtGui.QTreeWidgetItem(typeItem)
##				assetItem.setData(0, Qt.DisplayRole, "Qt.DisplayRole")
##				assetItem.setData(0, Qt.EditRole,    "Qt.EditRole")
				assetItem.setData(1, Qt.DisplayRole, ass['code'])
				assetItem.setData(1, Qt.EditRole, stupidHack)
				self.lazyAssModelHack[stupidHack] = ass

		widget.expandToDepth(0)
		return assets

def load_seqlist(projectname, widget, self):
	LOG.info('')
	shots = requests.load_seqlist_shots(projectname)

	seqs = {}
	for s in shots:
		seq_entry = {'id': s['sequence_id'], 'code': s['seqname']}
		seqs.setdefault(s['seqname'], {'shots':[], 'seq': seq_entry})
		seqs[s['seqname']]['shots'].append(s)

	seqFolderItem = QtGui.QTreeWidgetItem(widget)
	seqFolderItem.setIcon(0, qicons.actions.nounproject_folder_open.QIcon)
	#seqFolderItem.setData(0, Qt.DisplayRole, 'Sequences')
	seqFolderItem.setData(1, Qt.DisplayRole, 'Shots')

	allShotsItem = QtGui.QTreeWidgetItem(seqFolderItem)
	allShotsItem.setIcon(0, qicons.actions.nounproject_folder_open.QIcon)
	allShotsItem.setData(1, Qt.DisplayRole, 'All Shots')

	for seqname in sorted(seqs.keys()):
		data = seqs[seqname]
		stupidHack = ('Sequence', data['seq']['id'],data['seq']['code'])
		seqItem = QtGui.QTreeWidgetItem(seqFolderItem)
		seqItem.setIcon(1, qicons.shotgun.MocapTake.QIcon)
		seqItem.setData(1, Qt.DisplayRole, seqname)
		seqItem.setData(1, Qt.EditRole, stupidHack)
		self.lazyAssModelHack[stupidHack] = data['seq']

		for s in data['shots']:
			stupidHack = ('Shot',s['id'],s['code'])
			shotItem = QtGui.QTreeWidgetItem(seqItem)
			shotItem.setData(1, Qt.DisplayRole, s['code'])
			shotItem.setData(1, Qt.EditRole, stupidHack)
			self.lazyAssModelHack[stupidHack] = s

			shotItem2 = QtGui.QTreeWidgetItem(allShotsItem)
			shotItem2.setData(1, Qt.DisplayRole, s['code'])
			shotItem2.setData(1, Qt.EditRole, stupidHack)

USE_CACHE = None
def fetch_assets_tasks(projectname):
	LOG.info('')
	# caching assets, used when developing gui
	if USE_CACHE:
		cache = Path(r'C:\qvisten_pipeline\qshot-dev\qshot\qt\projexui\assets_pickle_%s.pcl' % projectname)
		try:
			assets_sorted = cache.read(pickle=True)
			return assets_sorted
		except:
			pass

	assets = requests.fetch_assets_tasks(projectname)

	assets_sorted = dict((x['type'], []) for x in assets)
	for x in assets:
		assets_sorted[x['type']].append(x)

	if USE_CACHE is not False:
		cache = Path(r'C:\qvisten_pipeline\qshot-dev\qshot\qt\projexui\assets_pickle_%s.pcl' % projectname)
		cache.write(assets_sorted, pickle=True)
	return assets_sorted
