"""
Publish shot lists from Maya to Qshot, based on data in the Camera Sequencer.
We normally run this by calling ``mayaPublish()`` which handles the whole process.

The ``MayaPublish()`` class saves shot data from Maya to a cache file.

The shotlist is submitted to the database by ``Cutlist_to_Qshot()``. This can also be
called commandline with the path to an existing shotlist file.

This system is currently separate from ``qpublish`` and does not use ``Pyblish``.
This will be changed in Qshot 3.0.
"""
from __future__ import print_function
from __future__ import division
from qshot.qsix import basestring
from qshot.qsix import unicode
from qshot.qsix import map2
from qshot.qsix import raw_input
__all__  = ['CachedShots', 'Cutlist_to_Qshot', 'MayaPublish', 'get_db_project',
            'get_logname', 'mayaPublish', 'seq_from_path',
            'validateShotNames', 'validateUniqueNames', 'publishCommand']

import os, sys, imp
import six
# ------------------------------------------------------------------------------
# set sys.path
if 'maya' not in sys.executable.lower():
	x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot':
		x = os.path.dirname(x)
	startup = imp.load_module('startup', *imp.find_module('startup', [x]))
	startup.startup()
	del(startup)
# ------------------------------------------------------------------------------
import datetime as dt
from pprint import pformat
from socket import gethostname
import qshot._config as CONFIG
from qshot._config import FEATURE, COMMERCIAL

_FORCE_CACHE_INDEX = None # for debugging - always use the same cache

try:
	import pymel.all as p
	import qshot.programs.maya.commands as commands
except:
	pass

import qscripts
import qshot
from qshot import Path
from qshot.lib.error_reporting import CatchErrorContext
from qshot.lib.dicts import odict, sdict, DictMixin
import qshot.programs.maya.scene as scene
import qshot.projectpaths.resolve_path as resolve_path
from qshot.projectpaths.resolve_path import ResolvePathError
from qshot.sql.model import Project, Sequence, Scene, Shot

from qshot import loggers
LOG = loggers.getLogger(__name__)
import logging
logging.getLogger('').level = 10 # hahaha

EXCLUDE = []


class CachedShots(object):
	_log = loggers.getLogger(__name__+'.CachedShots')

	def __init__(self, seqName):
		self._log.debug(str(seqName))
		sequence = seq_from_path(p.sceneName()) # shoould combine with ContextEntity
		self.cacheDir = sequence.path + '/.config'
		self.cacheDir.mkdir()

		# Find the newest cache file # todo: separate cache files for light and anim?
		self._log.debug('cacheDir: ' + self.cacheDir)
		cacheFiles = Path(sequence.path, '.config').files('*.py')
		if cacheFiles:
			if _FORCE_CACHE_INDEX not in (None, False):
				# _FORCE_CACHE_INDEX is for debugging - always use the same cache
				self.previousCache = cacheFiles[_FORCE_CACHE_INDEX]
			else:
				self.previousCache = cacheFiles[-1]
		else:
			self.previousCache = ''

		self.path = Path(sequence.path, '.config', 'maya_shotlist.py').append_date(now=True)


	def read(self):
		"""Read the newest cachefile"""
		self._log.debug('')
		if not self.previousCache:
			self._log.debug('No previous cache found in %s' % self.cacheDir)
			self.shots = sdict()
		else:
			try:
				# Reading failed, maybe saving it failed. Just remove it and use the previous one
				self._log.debug('Read previous shot cache: ' + self.previousCache)
				cached_shots = imp.load_source('shots', self.previousCache)
				self.shots = sdict(dict([(s['shotName'],s) \
			                             for s in cached_shots.SHOTS]))
				self._log.debug('Cache has %i shots' % len(self.shots))
			except Exception as err:
				print(err.__class__.__name__, err)
				print('ERROR: Something wrong with the cache file. Creating a new one')
				self.path.remove()
				self.path.replace('.py','.pyc').remove()
				self.shots = sdict()

		# Backwards compatibilty, sceneName (2016)
		for s in self.shots.values():
			if 'sceneName' in s:
				# no idea when this is from
				if s['sceneName']:
					if s['sceneName'] == '.':
						s['sceneName'] = None
					elif '/' in s['sceneName']:
						raise Exception('sceneName is path')
					##s['scenePath'] =s['scenePath']
					##s['sceneName'] = resolve_path.scene(s['scenePath'])
			else:
				s['scenePath'] = s.pop('scene')
				s['sceneName'] = resolve_path.scene(s['scenePath'])
		return self.shots


	def write(self, data):
		self._log.debug('')
		writedata = {}
		for code, shot in data.items():
			shot = shot.copy()
			for k, v in shot.items():
				if isinstance(v, Path):
					shot[k] = str(v)
			if shot.get('audioNode'):
				# hmm, yap bug on knerten4
				if isinstance(shot['audioNode'], p.PyNode):
					shot['audioNode'] = shot['audioNode'].name()
			writedata[code] = shot

		self.path.write('from qshot import Path\nSHOTS = %s' 
						% pformat(list(writedata.values())))
		print(self.path.normpath().str.replace('/','\\'))

		refNodes = p.ls(typ="reference")
		references = []
		for ref in refNodes:
			try:
				references.append(p.referenceQuery(ref, filename=True))
			except:
				pass
		asset_cache = Path(self.cacheDir, 'references.txt').append_date()
		asset_cache.write('\n'.join(references))

		return True



class MayaPublish(object):
	"""
	Saves shot data from Maya to a cache file. This file can then be submitted to
	the database by ``Cutlist_to_Qshot()``. We do it this way, rather than
	submitting directly from Maya to the database, in case MySQLdb doesnt work
	inside Maya (which 	may not be a problem, but it used to back in the day).
	"""
	_log = loggers.getLogger(__name__+'.MayaPublish')

	def __init__(self,
	             seqName='',
	             sceneName='',
	             scenePath='',
	             replaceCache=False,
	             writeCache=True,
	             print_=True,
	             lazy=False):
		# Tell logview to clear its contents
		self._log.info("MayaPublish('%s', '%s', replaceCache=%s, writeCache=%s"\
		      % (seqName, sceneName, replaceCache, writeCache))

		if not p.sceneName():
			raise Exception('Current file must be saved first')

		self.cutChanges = []
		self.sceneChangeMessage = []
		self.deleted = []
		self.reject = False
		self.step = 'anim'
		self.published = False

		self.config = {
		    'replaceCache': replaceCache,
		    'writeCache': writeCache,
		    'print_': print_
		}

		self.scenePath = scenePath or Path(p.sceneName())
		self.sceneName = sceneName or resolve_path.scene(self.scenePath)
##		for step in ('layout','block','anim','light','render'):
##			self.sceneName = self.sceneName.replace('_'+step, '')
##		print 'self.sceneName',self.sceneName
		self.seqName = seqName or self.sceneName.split('_')[0]

		self.cache = CachedShots(self.seqName)
		self.cachefile = self.cache.path

		self._log.debug('sceneName: '+self.sceneName)
		self._log.debug('seqName: '+self.seqName)
		self._log.debug('cache: '+self.cache.path)

		if not lazy:
			self.main()
		pass


	def main(self):
		self._log.debug('MayaPublish.main()')
		self.shots, self.cached_shots, self.shots_in_scene = self.getShots()

		self._findCutChanges()
		self._findSceneChanges()

		if self.sceneChangeMessage or self.cutChanges:
			if self.sceneChangeMessage:
				self.showMessage(self.sceneChangeMessage[0])

			if self.reject:
				print('Cancelled by user')
				return

			if self.cutChanges:
				# If any shot has changed since the last publish, show message asking
				# for confirmation before writing. If OK, self.writeCacheFile is called
				# from window's Ok button.
				self.showMessage(
					('ShotList has changed since it was last published:\n\n' + \
				     '\n'.join(self.cutChanges) +\
					 '\n\nIf any of this is wrong, press cancel and fix it before publishing'))

			if self.reject:
				print('Cancelled by user')
				return

		self._log.debug('MayaPublish.main() - go baby')

		if not self.reject and self.config['writeCache']:
			path = self.cache.write(self.shots)
			self.published = True
			return path


	def getShots(self, prnt=True):
		"""
		Get list of shots in current scene and merge with cached list, so that
		Maya shots replace cache shots.

		For shots that have been deleted or exist in other scenes, we are currently
		using the cached shot entries. This is being deprecated BIGTIME!
		"""
		# TODO 2015-08-13: DONT use deleted shots from cache!
		self._log.debug('MayaPublish.getShots()')
		if self.config['replaceCache']:
			cached_shots = sdict()
		else:
			cached_shots = self.cache.read()

		# get shots in current maya scene
		shots_in_scene = commands.getAllShotData(skipMuted=True)
		shotNames = [s['shotName'] for s in shots_in_scene]

		validateUniqueNames(shotNames)
		validateShotNames(shotNames)

		shots_in_scene = sdict(dict([(s['shotName'],s) for s in shots_in_scene]))

		# add more data, stringify PyMel entries
		for s in shots_in_scene.values():
			self.updateShot(s)

		for s in cached_shots.values():
			s['_dataSource'] = 'cache'
			s['_changed'] = 'n/a'

		for s in shots_in_scene.values():
			s['_dataSource'] = 'mayaScene'
			s['_changed'] = False

		# merge cached shots and shots_in_scene
		SHOTS = cached_shots.copy()
		SHOTS.update(shots_in_scene)
		for s in SHOTS.values():
			s.setdefault('_deleted', None)

		return SHOTS, cached_shots, shots_in_scene


	def _findCutChanges(self): # extract this > compare Maya cutlist against Qshot to find time changes
		self._log.debug('')
		cutChanges = []
		for name, s in self.shots_in_scene.items():
			c = self.cached_shots.get(name)
			if not c:
				continue
			for type, attrs in (('Shot',     (('startFrame','TimeLine start'),
			                                  ('endFrame','TimeLine end')) ),
			                    ('Sequence', (('sequenceStartFrame', 'Sequencer start'),
			                                  ('sequenceEndFrame', 'Sequencer end')))):
				for attr, attrPretty in attrs:
					if c[attr]!=s[attr]:
						s['_changed'] = True
						oldValue, newValue = map2(int, (c[attr], s[attr]))
						cutChanges.append(
						    '{name} - {attrPretty:<15} changed from {oldValue} to {newValue}'.format(**locals()))
						self._log.nag(cutChanges[-1])
		if cutChanges:
			self._log.debug('Found %i cut changes' % len(cutChanges))
		return cutChanges

	def _findSceneChanges(self):
		self._log.debug('MayaPublish._findSceneChanges()')
		"""Look for...

		 Shots in cache with current scenePath, that were NOT found in currently
		 open scene. This usually means they have been deleted or moved. In eithr
		 case, the shot is retired. If it has been moved to a different scene, it
		 needs to be published from that one.

		 New shots, or shots that existed in different scenes previously.
		 """

		# the cache (or database) contains ALL shots belonging to this seq.
		# One seq may have shots split into multiple scenes, so separate them by scene
		cached_shots_by_scene = {}
		for c in self.cached_shots.values():
			cached_shots_by_scene.setdefault(c['sceneName'], {})
			cached_shots_by_scene[c['sceneName']][c['shotName']] = c

		# Look for shots that belong to this scene according to the cache, but
		# that don't exist in the scene now.
		if self.sceneName in cached_shots_by_scene:
			for code, cached_shot in cached_shots_by_scene[self.sceneName].items():
				if code not in self.shots_in_scene:
					self.deleted.append(code)
					cached_shot['_deleted'] = True
					cached_shot['sceneName'] = None

			if self.deleted:
				self.deleted.sort()

				self.sceneChangeMessage.append(
					("{shots}\n\ncould not be found in the current Maya scene and will be "
				    "hidden in qShot.\n"
				     "\n"
				     "If {it_they} {has_have} been moved to a different Maya scene, please publish "
				     "that scene's shotlist immediately.\n"
				     "\n"
				     "If {it_they} {has_have} been deleted, you must remove {it_them} from qShot imediately.")\
				    .format(
					     it_they = ['it','they'][len(self.deleted)>1],
					     it_them = ['it','them'][len(self.deleted)>1],
					     has_have = ['has','have'][len(self.deleted)>1],
					     s = ['','s'][len(self.deleted)>1],
					     shots = '\n'.join(self.deleted)))

		print('\nNAME          SOURCE     CHANGED    DELETED')
		for s in self.shots.values():
			print('{shotName:<11} {_dataSource:<10} {_changed:<10} {_deleted:<10}'.format(**s))

		# TODO: Look for and warn about shots that used to exist in different scenes

		return self.deleted


	def updateShot(self, s):
		#self._log.debug('updateShot '+s['shotName'])
		for k in ('clip', 'currentCamera', 'message', 'shotNode'):
			s[k] = str(s[k])
		# should include shotNode
		#shotNode = p.PyNode(s['shotNode'])
		#cam = p.PyNode(shotNode.getCurrentCamera())

		s[self.step + '_scene'] = p.sceneName()
		s['sceneName'] = resolve_path.scene(p.sceneName())
		s['scenePath'] = p.sceneName() # fix that
		#s['scene_path'] = self.sceneName
		#s['aspectRatio'] = cam.horizontalFilmAperture.get()
		s['published']     = dt.datetime.now().strftime('%Y-%m-%d %H.%M.%S')
		s['svnRevision']  = scene.get_svn_revision()
		s['qshotVersion'] = qshot.__detailed_version__

		cam = s['currentCamera']
		if cam not in (None, 'None'):
			s['ratio'] = (p.getAttr(cam + '.horizontalFilmAperture') //
				          p.getAttr(cam + '.verticalFilmAperture'))
		else:
			s['ratio'] = -1

# 2015-12-18 - rewrite audio functionality. Get it per shot, not just first sequencer audio
##		audioNodes = p.sequenceManager(listSequencerAudio=True)
##		if audioNodes:
##			s['audio_path'] = audioNodes[0].filename.get()
##			s['qshot_audio_offset'] = s['sequenceStartFrame']



	def prnt(self, shots):
		print('\n'.join([ '%s %s - %i, %i (r%s, %s)' \
	                      % (s['shotName'], ('(%s'%s.get('sceneName','')+'.ma)').ljust(20),
	                         s['startFrame'],s['endFrame'],
	                         s.get('svnRevision'), s.get('published')) for s in shots.values()]))


	def showMessage(self, message):
		self._log.debug('MayaPublish.showMessage()')
		def gui():
			form = p.formLayout(w=500)
			scroll = p.scrollField(text=message, wordWrap=True, h=450)
			#if self.config['writeCache']:
			with p.horizontalLayout() as buttons:
				butt1 = str(p.button('Cancel', c=self.onCancel, h=30).name())
				butt2 = str(p.button('Continue', c=self.onContinue, h=30).name())
			p.mel.eval('''
			button -e -h 30 %(butt1)s;
			button -e -h 30 %(butt2)s;
		       formLayout -e
		          -af %(scroll)s  top    5 -af %(scroll)s  left 5 -af %(scroll)s  right 5
		          -af %(buttons)s bottom 5 -af %(buttons)s left 5 -af %(buttons)s right 5
		          -ac %(scroll)s bottom 5 %(buttons)s
		          %(form)s''' % locals())

		def onDismiss(*x):
			print(x)

		self.window = p.layoutDialog(ui=gui)

	def onCancel(self, *x):
		self._log.debug('MayaPublish.onCancel()')
		self.reject = True
		p.layoutDialog(dismiss=True)

	def onContinue(self, *x):
		self._log.debug('MayaPublish.onContinue()')
		p.layoutDialog(dismiss=True)


def validateUniqueNames(shotNames):
	"""
	Assert that given list of shot names has no duplicates.
	Show ``confirmDialog`` if it does."""
	LOG.debug('')
	dupes = set([x for x in shotNames if shotNames.count(x) > 1])
	if dupes:
		#s = ['','s'][len(dupes)>1]
		p.confirmDialog(t='Error',
		                m=("Multiple shots named %s exist in the scene. "
		                   "Can't continue.\nPlease change the shotName "
		                   "attribute in the Attribute Editor") % ', '.join(dupes))
		p.waitCursor(state=False)
		raise Exception('Duplicate shot names')


def validateShotNames(shotNames):
	LOG.debug('')
	from qshot.config.naming import is_shotname
	wrong  = [s for s in shotNames if not is_shotname(s)]
	if wrong:
		ask = p.confirmDialog(
		    t = 'Naming Error',
		    m = ('Some shots do not follow the Qvisten naming convention:\n' +\
		         ', '.join(wrong) +\
		          '\nPlease fix this in the Attribute Editor.\n'),
		    b = ['Ok', 'I don\'t care'],
		    defaultButton = 'Ok',
		    cancelButton = 'Cancel',
		    dismissString = 'Cancel'
		)
		if ask == 'Ok':
			p.waitCursor(state=False)
			raise Exception('Wrong shot names')
		else:
			ask = p.confirmDialog(
		    t = 'Naming Error',
		    m = 'Are you really sure you want to submit incorrectly named shots to qShot?',
		    b = ['Yes, damnit', 'Cancel'],
		    defaultButton = 'Ok',
		    cancelButton = 'Ok')
			if ask == 'Cancel':
				raise Exception('Wrong shot names')

##	def qshot_cockSuck(self):
##		p.confirmDialog(t='Go team, go',
##		                b='Yes Sir',
##		                m=("The shotlist will now be synced with qShot. "
##		                   "A command window will pop up. If it says 'Published shotlist' "
##		                   "at the end, just close it and keep on truckin'. "
##		                   "If it closes before that 'Publish failed' or tries to excuse itself with some bizarre "
##		                   "Python error message, run screaming down the stairs and tell Jo."))



class _Cut(object):
	def __init__(self, data):
		self.__dict__ = data.copy()

	def __repr__(self):
		try:
			return "_Cut('%s', %s, %s)" % (self.shotName, self.cut_in, self.cut_out)
		except:
			return super(_Cut, self).__repr__()

from UserList import UserList
class _CutList(UserList):
	pass

def _maya_cache_to_cutlist(cachefile):
	LOG.info('')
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

	if not Path(cachefile).exists():
		raise OSError(cachefile + 'doesn\'t exist')
	cached_shots = imp.load_source('shots', cachefile).SHOTS
	cached_shots = sdict(dict([(s['shotName'],s) for s in cached_shots]))

	cutlist = _CutList()
	for s in cached_shots.values():
		data = {}
		for k in keys:
			data[k] = s.get(k, -1)
		for maya_key, qshot_key in map_keys:
			data[qshot_key] = s.get(maya_key, -1)
		cut = _Cut(data)
		cutlist.append(cut)
	print('Found %i shots in published shotlist' % len(cutlist))
	return cutlist


class Cutlist_to_Qshot(object):
	_log = loggers.getLogger(__name__+'.Cutlist_to_Qshot')

	def __init__(self, project, sequence, cutlist, commit=False):
		self._log.info('')
		self.new = []
		self._args = (project, sequence)
		self.cutlist  = cutlist
		self.project  = get_db_project(project)
		self.sequence = self._get_db_sequence(self.project, sequence)
		self.scenes   = self._get_db_scenes(self.project, self.sequence, cutlist)
		self.shots    = self._get_db_shots(self.project, self.sequence, cutlist)
		self.changed  = []

		self.update_shots()

		if commit:
			self.commit()

	def find(self, table, *filters, **kwargs):
		'''Find entities matching filters.
		If any matching record is retired, unretire it.'''
		self._log.debug('')
		query = table.query_include_retired(precommit=False, **kwargs).filter(*filters)
		result = query.all()
		return result


	def commit(self):
		self._log.info('')
		#raise Exception('dont commit yet')
		for entity in self.new:
			entity.add_to_session()
		Project.commit() # commit even if not self.changed, just to be on the safe side
		if self.changed:
			print('Comitted changes to database')
		return True


	def _get_db_sequence(self, project, sequence):
		self._log.debug('')
		if isinstance(sequence, basestring):
			seqName = sequence
			sequence = self.find(Sequence, Sequence.code==seqName,
			                     Sequence.project==project)
			if not sequence:
				sequence = Sequence(code=seqName, project=project)
				print('CREATE SEQUENCE:', sequence)
				self.new.append(sequence) # dont add to session until we commit whole thing
			else:
				sequence = sequence[0]
				print('    Found sequence:', sequence)
		return sequence


	def _get_db_scenes(self, project, sequence, cutlist):
		self._log.debug('')
		maya_sceneNames = sorted(set([cut.sceneName for cut in cutlist]))
		#maya_sceneNames = map(resolve_path.scene, maya_sceneNames)
		#db_scenes = self.find(Scene, Scene.project==project, joined_load=['shots','sequence'])
		db_scenes = self.find(Scene, Scene.project==project,
		                      Scene.code.in_(maya_sceneNames),
		                      joinedload = ['sequence'])
		db_scenes = dict((scene.code, scene) for scene in db_scenes)

		scenes = {}
		#scenes_retired = {}
		for sceneName in maya_sceneNames:
			if sceneName in (None,'','.'):
				continue
			if sceneName in db_scenes:
				scenes[sceneName] = db_scenes[sceneName]
				print('    Found scene:   ', db_scenes[sceneName])
			else:
				scenes[sceneName] = Scene(code=sceneName,
				                          project=project,
				                          sequence=sequence)
				print('CREATE SCENE:', scenes[sceneName])

				self.new.append(scenes[sceneName]) # dont add to session until we commit whole thing
		return scenes


	def _get_db_shots(self, project, sequence, cutlist):
		self._log.debug('')
		cut, shot = None, None
		shotnames = [cut.shotName for cut in cutlist]
		db_shots = self.find(Shot, Shot.project==project,
		                     Shot.code.in_(shotnames),
		                     joinedload = ['sequence','scene'])
		db_shots = dict((shot.code, shot) for shot in db_shots)
		del(cut, shot, shotnames)

		shots = odict() # todo: check for dupe shot names
		found = []
		for cut in cutlist:
			db_shot = db_shots.get(cut.code)
			if not db_shot:
				db_shot = Shot(
					code = cut.code,
					project = project,
					sequence = sequence
				)
				self.new.append(db_shot) # dont add to session until we commit whole thing
				print('CREATE SHOT:', db_shot)
			else:
				#print '    Found shots:', db_shot
				found.append(db_shot.code)
			shots[cut.code] = (cut, db_shot)
		print('    Found shots:   ',','.join(found))
		return shots

	def update_shots(self):
		self._log.debug('')
		print('\nUpdate shots...')
		for cut, shot in self.shots.values():
			# TODO: event fails when setting shot.scene to None, w uncommitted shot/scene
			# update editorial data, etc
			for key in ('cut_in', 'cut_out', 'edit_in', 'edit_out'): # , 'published'
				old_value, new_value = getattr(shot, key), int(getattr(cut, key))
				if getattr(shot, key) != getattr(cut, key):
					setattr(shot, key, new_value)
					msg = 'CHANGE Shot.%s from %s to %s' % (key, old_value, new_value)
					print(msg)
					self._log.info(msg)
					self.changed.append([shot.code, key, getattr(cut, key)])

# DEPRECATED 2015: retirement is set by the MayaPublisher. Any previously registered
# shot with no scene is automatically retired
##			if cut.retired is None:
##				cut.retired = False
##			if cut.retired != shot.retired:
##				print 'CHANGE %s.retired to %s' % (shot, cut.retired)
##				shot.retired = cut.retired
##				self.changed.append([shot.code, 'retired', True])
# DEPRECATED 2015 - audio publish functionality
##			if cut.audio:
##				shot.audio = cut.audio
##				shot.audio_offset = cut.audio_offset

			shot.aspect_ratio = cut.aspect_ratio

			if shot.sequence.code != self.sequence.code:
				# seriously, we dont actually want to change the seq, do we?
				# should only allow when initially publishing the scene
				print('CHANGE %s.sequence from %s %s' % (shot, shot.sequence, self.sequence))
				shot.sequence = self.sequence
				self.changed.append([shot.code, 'sequence', (self.sequence.id, self.sequence.code)])

			shot.path_root = None

			db_scene = self.scenes.get(cut.sceneName)
			if not db_scene and shot.scene:
				print('UNLINK %s from %s (no scene)' % (db_scene, shot)) # breakpoint 2015-12-21
				shot.scene = None
				#self.commit()
				self.changed.append([shot.code, 'sceneName', None])
			elif shot.scene != db_scene:
				print('CHANGE LINK Shot.scene from %s to %s' % (shot.scene, db_scene))
				shot.scene = db_scene
				#shot.scenename = db_scene.code
				#self.commit()
				self.changed.append([shot.code, 'sceneName', (db_scene.id, db_scene.code)])

		print('Made %i changes' % len(self.changed))
		self
"""
##			path_root = Path(cut.sceneName).parent
##			if shot.path_root != path_root:
##				shot.path_root = path_root
##				self.changed.append([shot.code, 'path_root', path_root])


			# belt and suspenders
			#if shot.scene
##				if cut.retired:
##					if shot.scene:
##						print 'UNLINK %s from %s' % (db_scene, shot)
##						shot.scene = None
##						self.changed.append([shot.code, 'sceneName', shot.scene])
##					elif not shot.retired:
##						print 'RETIRE %s' % shot
##						shot.retired = True # showl have been set by deleted
##						self.changed.append([shot.code, 'retired', True])
##				else:
##					print 'CHANGE Shot.scene from %s to %s' % (shot.scene, db_scene)
##					shot.scene = db_scene
##					if db_scene:
##						self.changed.append([shot.code, 'sceneName', (db_scene.id, db_scene.code)])
##					else:
##						self.changed.append([shot.code, 'sceneName', None])
##					if shot.retired:
##						shot.retired = False
##						print 'UNRETIRE %s' % shot
##						self.changed.append([shot.code, 'retired', False])
				#self.changed.append([shot.code, 'sceneName', (db_scene.id, db_scene.code)])
"""


class _ContextEntity(object): # just trying stuff out here
	'''Just trying out some stuff here. Used by ``project_from_path``, ``seq_from_path``'''
	def __init__(self, **kwargs):
		self.__dict__ = kwargs
		self._db_entity = None

	def __repr__(self):
		return str({'code': self.code, 'path': self.path})

	@property
	def db(self):
		from qshot.sql.model import TABLES
		if not self._db_entity:
			if self.entity_type=='Project':
				from qshot.sql.model import Project
				self._db_entity = TABLES['Project'].find_one(Project.code==self.code)
			else:
				from qshot.sql.model import TABLES
				table = TABLES[self.entity_type]
				self._db_entity = table.find_one(table.code==self.code,
				                                 table.project==self.project.db)
		return self._db_entity

def get_db_project(project):
	LOG.info(project)
	from qshot.sql.model import Project
	if isinstance(project, basestring):
		project = Project.find_one(Project.code==project)
		print('    Found project: ', project)
	return project

##	path = path or p.sceneName()
##	if not path:
##		raise Exception('No scene loaded, or current scene not saved')
##
##	path = Path(str(path).replace('\\','/'))
##	if path.lower().startswith(FEATURE.lower()):
##		splat = path.splitall()
##		entity = _ContextEntity(entity_type = 'Project',
##		                       code = splat[1],
##		                       path = Path(splat[0], splat[1]))
##		return entity

def showError(title, message, exception=None):
	from qshot.qt import getWindowParent, QtGui
	QtGui.QMessageBox.critical(getWindowParent(), title, message,
	                           QtGui.QMessageBox.Ok)
	if exception:
		raise qshot.HandledError(repr(exception))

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
			six.reraise(*sys.exc_info())
	return projectname


def seq_from_path(path=''):
	LOG.debug(path)
	path = path or p.sceneName()
	if not path:
		showError('Scene error', 'No scene loaded, or current scene not saved', ResolvePathError)

	path = Path(str(path).replace('\\','/'))
	projectname = resolve_projectname(path)

	if path.parent.stem in ('light','anim'):
		return _ContextEntity(entity_type = 'Sequence',
		                      code = path.parent.parent.name,
		                      path = path.parent.parent,
		                      project = projectname)
	else:
		showError('Path error', "Current file is not saved in a folder named 'anim' or 'light'.",
		          ResolvePathError)


##def batch_publish():
##	def cachefile(seqname):
##		files = Path(r"N:/knutsen/footage/%s/.config"%seqname).files('*.py')
##		assert files == sorted(files)
##		return files[-1]
##
##	# 'q001.0', 'q002.5',
##	for seq in ('q005.0',):# 'q007.0', 'q010.0', 'q006.0', 'q015.5', 'q016.0', 'q016.5','q086.0'):
##		cache = cachefile(seq)
##		cutlist = _maya_cache_to_cutlist(cache)
##		print '\n'.join(['%s - %s'%(cut.code, cut.sceneName) for cut in cutlist])
##		cutlist2qshot = Cutlist_to_Qshot('knutsen', seq, cutlist, commit=True)
##
##		#for seq in ('q007.0', 'q010.0'):
##		shots = cutlist2qshot.shots
##		for name, (cut, shot) in shots.items():
##			start, end = shot.cut_in, shot.cut_out
##			seq = shot.seqname
##			code = shot.code
##			print
##			for i in range(shot.edit_in, shot.edit_out+1):
##				path = Path(r"N:\knutsen\editorial\animatic\{seq}\{seq}_{i:04d}.jpg".format(**locals()))
##				dest = Path(r"N:\knutsen\footage\{seq}\shots\{code}\output_anim\v000\{code}_animatic.{i:05d}.jpg".format(**locals()))
##				print name, path.exists(), path
##				print name, dest, '\n'
##				path.copy(dest)

def mayaPublish():
	"""
	Helper function that handles the whole publishing process.

	It first calls ``MayaPublish()``, which saves shot data from Maya to a cache
	file.

	The shotlist is then submitted to the database by ``Cutlist_to_Qshot()``.
	We call this directly from here, but if the MySql connection fails (sometimes
	MySQLdb isn't working, or the SqlAlchemy session is locked), we try again by
	calling this file command line.
	"""
	LOG.info('mayaPublish')

	# Write the cache file
	publish = MayaPublish()
	LOG.debug('Finished writing cache file; now submit to Qshot')
	# figure out which project this is based on scene file path
	scenePath = publish.scenePath.lower()
	project = resolve_path.project(scenePath)

	if publish.published:
		cachefile = publish.cachefile
		seqName = publish.seqName
		if os.getenv('USERNAME') == 'jo':
			cutlist = _maya_cache_to_cutlist(cachefile)
			Cutlist_to_Qshot(project, seqName, cutlist, commit=True)
		else:
			try:
				cutlist = _maya_cache_to_cutlist(cachefile)
				Cutlist_to_Qshot(project, seqName, cutlist, commit=True)
			except Exception as err:
				# maybe failed because of disconnected db connection. Do it command line
				pyfile = __file__.replace('.pyc','.py')
				cmd = (qshot.PYTHON + r' "{pyfile}" {project} {seqName} "{cachefile}"'\
				       .format(**locals()))

				bat = Path().tempfile(suffix='.bat').write(cmd)
				MESSAGE = ('Qshot database connection failed, or something.'
				           '\nWrote command to %s') % bat
				print(MESSAGE)

				bat.startfile()
				import qscripts
				qscripts.REPORTER.report_eception()
	else:
		print('Publish cancelled by user')



def publishCommand(): # not in use
	"""
	Use this when calling mayaPublish from Maya guis. Shows a confirmDialog first,
	and sets the waitCursor"""
	from qshot.lib.error_reporting import CatchErrorContext
	LOG.debug('publishCommand')
	confirm = p.confirmDialog(m='Are you sure you want to publish?',
                              button=['Ok','Cancel'],
                              defaultButton="OK",
                              cancelButton="Cancel",
                              dismissString="Cancel")
	if confirm == 'Ok':
		p.waitCursor(state=True)
		with CatchErrorContext(dialog=True):
			mayaPublish()
	p.waitCursor(state=False)


if __name__=='__main__':
	from qshot.lib.error_handling import ERROR
	DEBUG = False
	if DEBUG:
		project, seqname = 'knutsen', 'q002.5'
		cachefile = r"N:\knutsen\footage\q002.5\.config\maya_shotlist_2014-03-28_02.54.23.py"
		#cutlist = _maya_cache_to_cutlist(cachefile)
		#cutlist2qshot = Cutlist_to_Qshot('knutsen', 'q002.5', cutlist, commit=True)
	else:
		project, seqname, cachefile = sys.argv[1:]

	print(project, seqname, cachefile)
	try:
		print(1)
		cutlist = _maya_cache_to_cutlist(cachefile)
		print(2)
		cutlist2qshot = Cutlist_to_Qshot(project, seqname, cutlist, commit=True)
	except Exception as err:
		ERROR(err, 'warn', mail=True, title='PublishShots error', message='%s, %s\n%s' % (project, seqname, cachefile))
		print('\n', '#'*80, '\n\nERROR\n')
		raw_input('An error has ocurred.\nqShot has not been updated.\n'
		          'Please tell Jo immediately.\n'
		          'You can close this window now.\n\n')