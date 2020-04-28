"""
Publish shot lists from Maya to Qshot, based on data in the Camera Sequencer.
We normally run this by calling ``MayaShotList()`` which handles the whole process.

The ``MayaShotList()`` class saves shot data from Maya to a cache file.

The shotlist is submitted to the database by ``ShotPublisher()``. This can also be
called commandline with the path to an existing shotlist file.

This system is currently separate from ``qpublish`` and does not use ``Pyblish``.
This will be changed in Qshot 3.0.
"""
from __future__ import print_function as _print_function

import os, sys, imp
MAYA = 'maya' in sys.executable.lower()
QSHOT3 = True

import datetime as dt
import logging
LOG = logging.getLogger(__name__)

if MAYA:
	import pymel.all as p
	import qshot.programs.maya.commands as commands
	DEBUG = {}
else:
	import _publish_shots_mock as mock
	p = mock._MockPyMel()
	commands = mock
	DEBUG = mock.DEBUG

import qshot
from qshot import Path, sdict, odict
import qshot.programs.maya.scene as scene
import qshot.projectpaths.resolve_path as resolve_path
from qshot.projectpaths.resolve_path import ResolvePathError
import qshot.sql.helpers as sqh
import qshot.sql.model as m
from qshot.sql.model import Project, Sequence, Scene, Shot

SHOW_EDIT_CHANGES = False

class PublishShotsError(Exception):
	pass


class MayaShotList(object):
	"""
	Extracts info about all shots in current Maya scene.
    Guesses seq based on filename, and shot names using the shotName attribute on cut nodes. ::

    {'sceneName': u'q666.1',
     'scenePath': Path(u'N:/knutsen2/footage/q666.0/anim/q666.1_anim.ma'),
     'seqName': u'q666.1',
     'shots': [_CUT(**{'aspect_ratio': 2.386951332714494,
                       'audio': u'N:/knutsen2/footage/q058.0/audio/q058.0_s001.0_v001.wav',
                       'audio_offset': -1,
                       'camera': 's001_0_cam',
                       'code': u'q666.1_s001.0',
                       'cut_in': 1001.0,
                       'cut_out': 1012.0,
                       'edit_in': 0.0,
                       'edit_out': 11.0,
                       'height': 778,
                       'published': '2020-03-12 12.10.36',
                       'qshotVersion': '3.0-beta55-dev3',
                       'ratio': 2.386951332714494,
                       'sceneName': u'q666.1',
                       'shotName': u'q666.1_s001.0'},
                ...]
            }
	"""
	_log = logging.getLogger(__name__+'.MayaShotList')

	def __init__(self,
	             seqName='',
	             sceneName='',
	             scenePath='',
	             print_=True,
	             lazy=False):
		### Tell logview to clear its contents
		##self._log.info("MayaShotList('%s', '%s', replaceCache=%s, writeCache=%s"\
		##      % (seqName, sceneName, replaceCache, writeCache))

		if not p.sceneName():
			raise Exception('Current file must be saved first')
		# Figure out seq and scene from filename. Note that we *only* look at the filename,
		# so a seq in a incorrect folder will still be registered.
		self.scenePath = scenePath or Path(p.sceneName())
		self.sceneName = sceneName or resolve_path.scene(self.scenePath)
		self.seqName = seqName or self.sceneName.split('_')[0]
		self._log.debug('sceneName: '+self.sceneName)
		self._log.debug('seqName: '+self.seqName)

		if not lazy:
			self.main()

	def main(self):
		"""
		Get list of shots in current scene and merge with cached list, so that
		Maya shots replace cache shots.

		For shots that have been deleted or exist in other scenes, we are currently
		using the cached shot entries. This is being deprecated BIGTIME!
		"""
		# TODO 2015-08-13: DONT use deleted shots from cache!
		self._log.debug('MayaShotList.getShots()')

		# Get shots in current maya scene - list of dicts with all attr values on all shotNodes
		shots_in_scene = commands.getAllShotData(skipMuted=True)
		shotNames = [s['shotName'] for s in shots_in_scene]

		shots_in_scene = sdict(dict([(s['shotName'], s) for s in shots_in_scene]))

		# Add more data, stringify PyMel entries
		for s in shots_in_scene.values():
			self.update_shot(s)

		self._mayaShotData = shots_in_scene
		self.shots = self.to_qshot(shots_in_scene.values())

	def update_shot(self, s):
		""" Updates the shot data entries that are currently used for caching. Gets values from Maya scene"""
		#self._log.debug('update_shot '+s['shotName'])
		for k in ('clip', 'currentCamera', 'message', 'shotNode'):
			s[k] = str(s[k])
		## should include shotNode
		##shotNode = p.PyNode(s['shotNode'])
		##cam = p.PyNode(shotNode.getCurrentCamera())

		s['sceneName'] = resolve_path.scene(p.sceneName())
		s['scenePath'] = p.sceneName() # fix that
		##s['scene_path'] = self.sceneName
		##s['aspectRatio'] = cam.horizontalFilmAperture.get()
		s['published']     = dt.datetime.now().strftime('%Y-%m-%d %H.%M.%S')
		s['qshotVersion'] = qshot.__detailed_version__

		cam = s['currentCamera']
		if cam not in (None, 'None'):
			s['ratio'] = (p.getAttr(cam + '.horizontalFilmAperture') /
				          p.getAttr(cam + '.verticalFilmAperture'))
		else:
			s['ratio'] = -1

		# 2015-12-18 - rewrite audio functionality. Get it per shot, not just first sequencer audio
		##audioNodes = p.sequenceManager(listSequencerAudio=True)
		##if audioNodes:
		##	s['audio_path'] = audioNodes[0].filename.get()
		##	s['qshot_audio_offset'] = s['sequenceStartFrame']

	def to_qshot(self, mayashots):
		keys = ('audio', 'published', 'qshotVersion', 'ratio')

		map_keys = [
	        ('_deleted','retired'),
	        ('sequenceStartFrame', 'edit_in'),
	        ('sequenceEndFrame',   'edit_out'),
	        ('currentCamera','camera'),
	        ('startFrame',   'cut_in'),
	        ('endFrame',     'cut_out'),
	        ('ratio',        'aspect_ratio'),
	        ('shotName',     'shotName'),
	        ('sceneName',    'sceneName'),
	        ('hResolution',  'height'),
	        ('shotName',     'code'),
	        ('svnRevision',  'animfile_svn_revision'),
	        ('audio_path',    'audio'), # deprecate audioPath
	        ('qshot_audio_offset', 'audio_offset') # audio_start
	    ]
		qshot_shotlist = []
		for s in mayashots:
			data = {}
			for k in keys:
				data[k] = s.get(k, -1)
			for maya_key, qshot_key in map_keys:
				data[qshot_key] = s.get(maya_key, -1)
			cut = _Cut(data)
			qshot_shotlist.append(cut)
		print('Found %i shots in published shotlist' % len(mayashots))
		return qshot_shotlist

	def prnt(self):
		for s in sorted(self._mayaShotData.keys()):
			print(('{shotName} - scene: {sceneName:<10} -'
			       ' {startFrame}, {endFrame}').format(**self._mayaShotData[s]))


class _Cut(sdict):
	def __init__(self, data):
		self.__dict__ = data.copy()

	def __repr__(self):
		return "_Cut('%s', %s, %s)" % (self.shotName, self.cut_in, self.cut_out)

class _PlaceHolder(sdict):
	def __repr__(self):
		if self.entity_type=='Shot':
			d = self.__dict__
			return "_PlaceHolder('Shot', '%s', %s, %s)" % (self.code, d.get('cut_in'), d.get('cut_out'))
		else:
			return "_PlaceHolder('%s', '%s')" % (self.entity_type, self.code)


class QshotShotList(object):
	_log = logging.getLogger(__name__+'.QshotShotList')

	def __init__(self, project, sequence, mayashots):
		self.missing = {
		    'sequence': None,
		    'scene': None,
		    'shots': []
		}
		self.project  = self._get_db_project(project)
		self.sequence = self._get_db_sequence(self.project, sequence)
		self.scene   = self._get_db_scenes(self.project, self.sequence, mayashots)
		self.shots, self.orphan_db_shots = self._get_db_shots(self.project, self.sequence, mayashots)

	def find(self, table, *filters, **kwargs):
		'''Find entities matching filters.
		If any matching record is retired, unretire it.'''
		self._log.debug('')
		if QSHOT3:
			query = table.query(precommit=False, **kwargs).filter(*filters)
		else:
			query = table.query_include_retired(precommit=False, **kwargs).filter(*filters)
		result = query.all()
		return result # import qshot.sql.helpers as sqh; sqh.print_query(query)

	def _get_db_project(self, project):
		LOG.info(project)
		from qshot.sql.model import Project
		if isinstance(project, basestring):
			try:
				project = Project.find_one(Project.code==project, precommit=False)
			except:
				# Fucking SQL reset
				project = Project.find_one(Project.code==project)
			self._log.debug('    Found project: %s' % project)
		return project

	def _get_db_sequence(self, project, sequence):
		if isinstance(sequence, basestring):
			seqname = sequence
			sequence = self.find(Sequence, Sequence.code==seqname,
			                     Sequence.project==project)
			if not sequence:
				self.missing['sequence'] = seqname
				sequence = _PlaceHolder(entity_type='Sequence', code=seqname)
			else:
				sequence = sequence[0]
				self._log.debug('Found sequence: %s' % sequence)
		return sequence

	def _get_db_scenes(self, project, sequence, mayashots):
		self._log.debug('')
		mayascenes = sorted(set([cut.sceneName for cut in mayashots]))
		if len(mayascenes)>1:
			raise RuntimeError('More than one scene in list of Maya shots')
		mayascene = mayascenes[0]
		db_scenes = self.find(Scene, Scene.project==project,
		                      Scene.code==mayascene,
		                      joinedload = ['sequence'])

		if db_scenes:
			return db_scenes[0]
		else:
			self.missing['scene'] = mayascene
			return _PlaceHolder(entity_type='Scene',
								code=mayascene)

	def _get_db_shots(self, project, sequence, mayashots):
		self._log.debug('')
		cut, shot = None, None
		shotnames = [cut.shotName for cut in mayashots]
		db_shots = self.find(Shot, Shot.project==project,
		                     Shot.code.in_(shotnames),
		                     joinedload = ['sequence','scene'])
		db_shots = dict((shot.code, shot) for shot in db_shots)
		del(cut, shot, shotnames)

		shots = odict() # todo: check for dupe shot names
		found = []
		for cut in mayashots:
			shotname = cut.code
			# See if shot exists in db already
			dbshot = db_shots.get(shotname)
			if not dbshot:
				# It didn't - create a placeholder, which will be turned into an actual
				# Shot record a bit later. We do it like this so that we can preview
				# changes without dirtying the session with shot objects that the user
				# chooses to *not* commit
				self.missing['shots'].append(shotname)
				dbshot = _PlaceHolder(entity_type='Shot', code=shotname)
			else:
				found.append(dbshot.code)
			shots[shotname] = (cut, dbshot)
		print('    Found shots:   %s' % ','.join(found))

		# Look for dbshots registered to current dbscene that can NOT be found
		# among cuts in Maya scene. We'll show a gui warning to the user about these
		shots_misssing = []
		if not isinstance(self.scene, _PlaceHolder):
			for s in self.scene.shots:
				if s.scene == self.scene and s.code not in shots:
					shots_misssing.append(s)
		return shots, shots_misssing


class ShotPublisher(object):
	_log = logging.getLogger(__name__+'.ShotPublisher')

	def __init__(self, project, sequence, mayashots, mock=False):
		self._log.info('')
		self._mock = mock
		self._mayashots  = mayashots
		self.changes  = {}
		self.messages = {}

		self._qshot_data = QshotShotList(project, sequence, mayashots)
		self.project   = self._qshot_data.project
		self.sequence  = self._qshot_data.sequence
		self.scene     = self._qshot_data.scene
		self.shots     = self._qshot_data.shots
		self.missing   = self._qshot_data.missing
		self.count_changed_shots = []
		self.CH_CH_CH_CHANGES = 0
		self.orphan_db_shots = self._qshot_data.orphan_db_shots

		self.create_new = any([isinstance(x, _PlaceHolder) for x in (self.sequence, self.scene)])
		#if not self.create_new and any([isinstance(x[1], _PlaceHolder) for x in self.shots.values()])

		self.update_shots()

		# Some final cleanup after getting updates
		self.count_changed_shots = len(set(self.count_changed_shots))
		self.messages = dict((shotname, entries)
		                     for shotname, entries in self.messages.items() if entries)

	def update_shots(self):
		self._log.debug('')
		print('\nUpdate shots...')
		attrs = ('cut_in', 'cut_out', 'edit_in', 'edit_out') #, 'aspect_ratio', 'published')
		for mayashot, dbshot in self.shots.values():
			if isinstance(dbshot, _PlaceHolder):
				# Add the usual values - cut in/out etc to the placeholder
				##print(dbshot)
				##dbshot.update(dict((k, mayashot[k]) for k in attrs))
				self.create_new = True
				for attr in ('cut_in', 'cut_out', 'edit_in', 'edit_out', 'audio', 'audio_offset'):
					dbshot[attr] = getattr(mayashot, attr)
			else:
				for attr in attrs:
					old_value, new_value = getattr(dbshot, attr, None), int(getattr(mayashot, attr))
					if old_value != new_value:
						self._add_change_entry('change', mayashot, dbshot,
						                       attr, old_value, new_value)

				if dbshot.sequence.code != self.sequence.code:
					# seriously, we dont actually want to change the seq, do we?
					# should only allow when initially publishing the scene
					self._add_change_entry('relink', mayashot, dbshot,
					                       'sequence', dbshot.sequence, self.sequence)

				if dbshot.scene != self.scene:
					self._add_change_entry('link', mayashot, dbshot,
					                       'scene', dbshot.scene, self.scene)
				#	self._add_change_entry('unlink', mayashot, dbshot,
				#	                       'scene', db_scene, dbshot.scene)
				#elif dbshot.scene != db_scene:
				#	self._add_change_entry('link', mayashot, dbshot,
				#	                       'scene', db_scene, dbshot.scene)
               #
		if self.changes:
			changecount = sum([len(x) for x in self.changes.values()])
			self._result_text = ('Found {0} change{1} on {2} shot{3}'
			                     .format(changecount, 's' if changecount>1 else '',
			                             len(self.changes), 's' if len(self.changes)>1 else ''))
		else:
			self._result_text = 'No changes'
		self._log.info(self._result_text); print(self._result_text)

	def _add_change_entry(self, operation, maya_shot, dbshot, attr, old_value, new_value):
		self.changes.setdefault(dbshot.code, [])
		self.messages.setdefault(dbshot.code, [])

		self.changes[dbshot.code].append(locals().copy())
		self.changes[dbshot.code][-1].pop('self')

		old_value_str = "''" if old_value=='' else old_value
		new_value_str = "''" if new_value=='' else new_value
		if operation=='link':
			if old_value:
				msg = 'Relink {attr} from {old_value[code]} to {new_value[code]}'.format(**locals())
			else:
				msg = 'Link {attr} to {new_value[code]}'.format(**locals())
			self.CH_CH_CH_CHANGES += 1
			self.count_changed_shots.append(dbshot.code)
		else:
			msg = ('{Operation} {attr} from {old_value_str} to {new_value_str}'
				   .format(Operation=operation.capitalize(), **locals()))
		if SHOW_EDIT_CHANGES or attr not in ('edit_in', 'edit_out'):
			self.messages[dbshot.code].append(msg)
			self.CH_CH_CH_CHANGES += 1
			self.count_changed_shots.append(dbshot.code)
		self._log._log(logging.INFO, msg, ())
		return msg

	def update_db(self):
		if isinstance(self.sequence, _PlaceHolder):
			self.sequence = Sequence(self.sequence.code, project=self.project)
		if isinstance(self.scene, _PlaceHolder):
			self.scene = Scene(self.scene.code, project=self.project, sequence=self.sequence)

		for shotname, (mayashot, dbshot) in self.shots.items():
			if isinstance(dbshot, _PlaceHolder):
				# Any shots found in scene with no match in Qshot, have been added as a _PlaceHolder instance
				# Turn these into real shots
				new_shot = Shot(shotname)
				if not self._mock:
					new_shot.add_to_session()
					new_shot.project  = self.project
					new_shot.sequence = self.sequence
					new_shot.scene    = self.scene

				for attr in ('cut_in', 'cut_out', 'edit_in', 'edit_out'):#:, 'audio', 'audio_offset'):
					new_shot[attr] = getattr(mayashot, attr)
				self.shots[shotname]  = (mayashot, new_shot)

		for shotchanges in self.changes.values():
			for entry in shotchanges:
				dbshot, attr, value = (entry['dbshot'], entry['attr'], entry['new_value'])
				if attr=='sequence':
					value = self.sequence # in case stored value is a placeholder
				elif attr=='scene':
					value = self.scene # in case stored value is a placeholder
				dbshot[attr] = value
				print('%s.%s = %s' % (dbshot, attr, value))
		if not self._mock:
			Project.commit()
			print('Saved changes to database')

	def report(self, html=False):
		import report
		reload(report)

		self.reporter = report.Report(self)
		if html:
			return self.reporter.html()
		else:
			return self.reporter.text


def resolve_projectname(path, error_handling='strict'):
	path = Path(str(path).replace('\\','/'))
	try:
		projectname = resolve_path.project(path, assert_match_envvar=True)
	except ResolvePathError as err:
		msg = unicode(err)
		if msg.startswith('Assumed project folder'):
			showError('Environment error',
			          (msg+'\n\nPlease make sure that you started Maya with the correct project'))
		else:
			showError(err.__class__.__name__, unicode(err))
		if error_handling=='strict':
			raise type(err), err, sys.exc_info()[2]
	return projectname


def mayaPublish(mock=False, commit=True):
	"""
	Helper function that handles the whole publishing process."""
	LOG.info('MayaShotList')
	if not qshot.DEBUGMODE:
		sqh.replace_sessions(caller=__name__+'.mayaPublish') # Reconnect before publishing shots
	import qshot.programs.maya.publish_shots.report as report
	reload(report)

	# Write the cache file
	mayashots = MayaShotList()
	mayashots.prnt()
	LOG.debug('Finished getting Maya shots; now submit to Qshot')

	## figure out which project this is based on scene file path, and check against PROJECTNAME env var
	#if os.getenv('RUNNING_UNITTEST')=='True':
	#	projectname = os.getenv('PROJECTNAME')
	#else:
	#	projectname = resolve_path.project(mayashots.scenePath.lower(),
	#									   assert_match_envvar=True)

	if mayashots.shots:
		seqName = mayashots.seqName
		publisher = ShotPublisher(os.getenv('PROJECTNAME'), mayashots.seqName,
	                             mayashots.shots, mock=mock)

		if commit and (publisher.messages or publisher.create_new or publisher.orphan_db_shots):
			if MAYA:
				from qshot.qt import mayaWindow
				import weakref
				dialog = report.MayaMessage(mayaWindow(), publisher)
				mayaWindow()._qshotPublishSHots = weakref.proxy(dialog)
				dialog.show()
			else:
				print('\n'.join(publisher.report()))
				publisher.update_db()

	return publisher