import os, sys
import datetime as dt
from pprint import pformat
from socket import gethostname
import imp
from pprint import pformat

try:
	import pymel.all as p
	import qshot.programs.maya.commands as commands
except:
	pass
import qshot
from qshot import Path
from qshot.lib.dicts import odict, sdict, DictMixin
import qshot.programs.maya.scene as scene

EXCLUDE = []

class ContextEntity(object): # just trying stuff out here
	def __init__(self, **kwargs):
		self.__dict__ = kwargs
		self._db_entity = None

	@property
	def db(self):
		if not self._db_entity:
			if self.entity_type=='Project':
				from qshot.sql.model import Project
				self._db_entity = TABLES['Project'].find_one(Project.code==self.code)
			else:
				from qshot.sql.model import TABLES
				table = TABLES[self.entity_type]
				self._db_entity = table.find_one(table.code==self.code,
				                                 table.projectname==self.project_code)
		return self._db_entity


def project_from_path(path):
	path = Path(str(path).replace('\\','/'))
	if path.lower().startswith('n:/'):
		splat = path.splitall()
		entity = ContextEntity(entity_type = 'Project',
		                     code = splat[1],
		                     path = splat[0] + splat[1])
		return entity


def seq_from_path(path):
	path = Path(str(path).replace('\\','/'))
	projectname = project_from_path(path)
	if path.parent.stem in ('light','anim'):
		return ContextEntity(entity_type = 'Sequence',
		                     code = path.parent.parent.stem,
		                     path = path.parent.parent,
		                     projectname = 'rulletrappen')
	else:
		raise Exception('Cannot extract sequence name from filepath: '+sceneName)

##pth = r"N:\pelle2\footage\q079.0\anim\q079.0_carchase_coastalroad_anim.ma"
##pt_project = project_from_path(pth)
##pt_seq = seq_from_path(pth)

class CachedShots(object):
##	@property3

##	def cachefile(self):
	def __init__(self, seqname):
		sequence = seq_from_path(p.sceneName())
##		#if not self.path:
##		sceneName = str(p.sceneName()).replace('\\','/')
##		sceneName = Path(sceneName)
##		# todo seqname_from_context
##		if '/anim/' not in sceneName and '/light/' not in sceneName:
##			raise Exception('Cannot extract sequence name from filepath: '+sceneName)
		#seqname = sceneName.split('/anim/')[0].split('/light/')[0].split('/')[-1]

		# todo: separate cache files for light and anim?
		self.path = Path(sequence.path, '.config', 'maya_shotlist.py').append_date(now=True)

	def read(self):
		if not self.path.exists():
			self.path.write('')
			self.shots = sdict()
		else:
			try:
				cached_shots = imp.load_source('shots', self.path).entities
				self.shots = sdict(dict([(s['shotName'],s) for s in cached_shots]))
			except Exception as err:
				print err.__class__.__name__, err
				print 'ERROR: Something wrong with the cache file. Creating a new one'
				self.path.remove()
				self.path.replace('.py','.pyc').remove()
				self.shots = sdict()
		return self.shots


	def write(self, data):
		self.path.write('SHOTS = %s' % pformat(data))
		print self.path.normpath().str.replace('/','\\')
		return True


class PublishShots(object):
	'''Saves shot data from Maya to a cache file. This file is then submitted to
	the database through qShot. We do it this way, rather than submitting directly
	from Maya to the database, in case MySQLdb doesnt work inside Maya.
	'''
	def __init__(self, seqname='', scenename='',
	             replace_cache=False, write_cache=True, print_shots=True,
	             lazy=False):
		if not p.sceneName():
			raise Exception('Current file must be saved first')

		self.changes = []
		self.reject = False
		self.step = 'anim'

		self.config = {
		    'replace_cache': replace_cache,
		    'write_cache': write_cache,
		    'print_shots': print_shots
		}
		#if not seqname:
		#	seseqname = Path(p.sceneName).stem.split('_layout')[0].split('_anim')[0].split('_light')[0]

		self.scenename = scenename or str(Path(p.sceneName()).stem)
		self.seqname = seqname or self.scenename.split('_')[0]
		self.cache = CachedShots(self.seqname)

		if not lazy:
			self.main()
		pass


	def main(self):
		self.shots, self.cached_shots, self.shots_in_scene = self.getShots()

		if self.changes:
			# If any shot has changed since the last publish, show message asking
			# for confirmation before writing. If OK, self.writeCacheFile is called
			# from window's Ok button.
			self.showMessage()
		elif self.config['write_cache']:
			return self.cache.write(self.shots)


	def getShots(self, prnt=True):
		if self.config['replace_cache']:
			cached_shots = sdict()
		else:
			cached_shots = self.cache.read()

		# cached_shots may include deleted shots that used to belong to current Maya scene
		# Delete scene entries for all cached shots that belong to this scene; they will be reset soon
		for c in cached_shots.values():
			if c['scene']==self.scenename:
				c['scene'] = None

		#prinxt '-'*80; print 'Cached shots'; prnt(cached_shots)

		# get shots in current maya scene
		maya_shots = commands.getShots()
		maya_shots = sdict(dict([(s['shotName'],s) for s in maya_shots]))

		# add more data, stringify PyMel entries
		for s in maya_shots.values():
			self.updateShot(s)

		#prinxt '-'*80; print 'Maya shots'; prnt(maya_shots)

		self.check_for_changes(maya_shots, cached_shots, prnt)

		# merge cached shots and maya_shots
		SHOTS = cached_shots.copy()
		SHOTS.update(maya_shots)

		if self.config['print_shots']:
			print '-'*80
			print 'Merged shots'
			self.prnt(SHOTS)

		self.cached_shots = cached_shots
		self.shots_in_scene = maya_shots

		return SHOTS, cached_shots, maya_shots


	def check_for_changes(self, maya_shots, cached_shots, prnt):
		#compare shit
		prints = []
		for name, s in maya_shots.items():
			c = cached_shots.get(name)
			#prnt = name
			if not c:
				continue
			for k in ('startFrame', 'endFrame', 'sequenceStartFrame', 'sequenceEndFrame'):
				#prnt += ' - %s: %i/%i' % (k, c[k], s[k])
				if c[k]!=s[k]:
					self.changes.append('%s - %s - %s' % (name, k, '%i/%i' % (c[k], s[k])))
			prints.append(prnt)
		if prnt:
			print '\n'.join(prints)


	def updateShot(self, s):
		for k in ('clip', 'currentCamera', 'message', 'shotNode'):
			s[k] = str(s[k])

		s[self.step + '_scene'] = p.sceneName()
		s['scene'] = p.sceneName() # fix that
		#s['scene_path'] = self.scenename
		s['published']     = dt.datetime.now().strftime('%Y-%m-%d %H.%M.%S')
		s['svn_revision']  = scene.get_svn_revision()
		s['qshot_version'] = '%s%s' % (qshot.__version__, qshot.__version_letter__)

		cam = s['currentCamera']
		s['ratio'] = (p.getAttr(cam + '.horizontalFilmAperture') /
	                  p.getAttr(cam + '.verticalFilmAperture'))

	def prnt(self, shots):
		print '\n'.join([ '%s %s - %i, %i (r%s, %s)' \
	                      % (s['shotName'], ('(%s'%s.get('scene','')+'.ma)').ljust(20),
	                         s['startFrame'],s['endFrame'],
	                         s.get('svn_revision'), s.get('published')) for s in shots.values()])


	def showMessage(self):
		def gui():
			message = 'Edit has changed compared to last published shotlist:\n' + '\n'.join(self.changes)
			print message
			#p.confirmDialog(t='Warning', m=message)
			#raise Exception(message)
			#with p.window(width=500, height=200) as self.window:
			with p.formLayout(w=450, h=300) as form:
				scroll = p.scrollField(text=message)
				if self.config['write_cache']:
					with p.horizontalLayout() as buttons:
						butt1 = str(p.button('Cancel', c=self.onCancel, h=30).name())
						butt2 = str(p.button('Continue', c=self.onContinue, h=30).name())
					p.mel.eval('''
				       formLayout -e
				          -af %(scroll)s  top    5 -af %(scroll)s  left 5 -af %(scroll)s  right 5
				          -af %(buttons)s bottom 5 -af %(buttons)s left 5 -af %(buttons)s right 5
				          -ac %(scroll)s bottom 5 %(buttons)s
				          %(form)s''' % locals())
				else:
					form.redistribute()

		def onDismiss(*x):
			print x

		self.window = p.layoutDialog(ui=gui)

	def onCancel(self, *x):
		print 'onCancel'
		self.reject = True
		#p.deleteUI(self.window)
		p.layoutDialog(dismiss=True)
		return False

	def onContinue(self, *x):
		print 'onContinue'
		# get shots over again, in case user has made changes after being shown the message
		self.shots, self.cached_shots, self.shots_in_scene = self.getShots()
		self.cache.write()
		#p.deleteUI(self.window)
		p.layoutDialog(dismiss=True)



class Cut(object):
	def __init__(self, data):
		self.__dict__ = data.copy()

from UserList import UserList
class CutList(UserList):
	pass

def maya_cache_to_cutlist(cachefile):
	keys = ('audio', 'published', 'qshot_version', 'ratio')

	map_keys = [
        ('currentCamera','camera'),
        ('startFrame',   'cut_in'),
        ('endFrame',     'cut_out'),
        ('sequenceStartFrame', 'edit_in'),
        ('sequenceEndFrame',   'edit_out'),
        ('shotName',     'shotname'),
        ('scene',        'scenename'),
        ('hResolution',  'height'),
        ('shotName',     'code'),
        ('svn_revision', 'animfile_svn_revision')
    ]
	cached_shots = imp.load_source('shots', cachefile).SHOTS
	cached_shots = sdict(dict([(s['shotName'],s) for s in cached_shots]))

	cutlist = CutList()
	for s in cached_shots.values():
		data = {}
		for k in keys:
			data[k] = s.get(k, -1)
		for maya_key, qshot_key in map_keys:
			data[qshot_key] = s.get(maya_key, -1)
		cut = Cut(data)
		cutlist.append(cut)
	return cutlist


class Cutlist_to_qshot(object):
	def __init__(self, project, sequence, cutlist, commit=False):
		self.new = []
		self._args = (project, sequence)
		self.cutlist  = cutlist
		self.project  = self._get_db_project(project)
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
		query = table.query_include_retired(**kwargs).filter(*filters)
		result = query.all()
		for record in result:
			if record.retired:
				record.retired = False
		return result


	def commit(self):
		from qshot.sql.model import Project
		for entity in self.new:
			Project.session.add(entity)
		Project.commit()


	def _get_db_project(self, project):
		from qshot.sql.model import Project
		if isinstance(project, basestring):
			project = Project.find_one(Project.code==project)
		return project


	def _get_db_sequence(self, project, sequence):
		from qshot.sql.model import Sequence
		if isinstance(sequence, basestring):
			seqname = sequence
			sequence = self.find(Sequence, Sequence.code==seqname,
			                     Sequence.project==project)
			if not sequence:
				sequence = Sequence(code=seqname, project=project)
				self.new.append(sequence) # dont add to session until we commit whole thing
			else:
				sequence = sequence[0]
				if sequence.retired:
					sequence.retired = False
		return sequence

	def path_to_scenename(self, path):
		return Path(path).stem.split('_')[0]

	def _get_db_scenes(self, project, sequence, cutlist):
		from qshot.sql.model import Scene
		scenenames = sorted(set([cut.scenename for cut in cutlist]))
		scenenames = map(self.path_to_scenename, scenenames)
		#db_scenes = self.find(Scene, Scene.project==project, joined_load=['shots','sequence'])
		db_scenes = self.find(Scene, Scene.project==project,
		                      Scene.code.in_(scenenames))
		db_scenes = dict((scene.code, scene) for scene in db_scenes)

		scenes = {}
		#scenes_retired = {}
		for scenename in scenenames:
			if scenename in db_scenes:
				scenes[scenename] = db_scenes[scenename]
			else:
				scenes[scenename] = Scene(code=scenename,
				                          project=project,
				                          sequence=sequence)
				self.new.append(scenes[scenename]) # dont add to session until we commit whole thing
		return scenes


	def _get_db_shots(self, project, sequence, cutlist):
		from qshot.sql.model import Shot
		cut, shot = None, None
		shotnames = [cut.shotname for cut in cutlist]
		db_shots = self.find(Shot, Shot.project==project,
		                     Shot.code.in_(shotnames))
		db_shots = dict((shot.code, shot) for shot in db_shots)
		del(cut, shot, shotnames)

		shots = odict() # todo: check for dupe shot names
		for cut in cutlist:
			db_shot = db_shots.get(cut.code)
			if not db_shot:
				db_shot = Shot(
					code = cut.code,
					project = project,
					sequence = sequence
				)
				self.new.append(db_shot) # dont add to session until we commit whole thing
			shots[cut.code] = (cut, db_shot)
		return shots

	def update_shots(self):
		for cut, shot in self.shots.values():
			# TODO: event fails when setting shot.scene to None, w uncommitted shot/scene
			for key in ('cut_in', 'cut_out', 'edit_in', 'edit_out', 'published'):
				if getattr(shot, key) != getattr(cut, key):
					setattr(shot, key, getattr(cut, key))
					self.changed.append([shot.code, key, getattr(cut, key)])
			if shot.seqname != self.sequence.code:
				shot.sequence = self.sequence
				self.changed.append([shot.code, 'sequence', (self.sequence.id, self.sequence.code)])

			shot.path_root = None
##			path_root = Path(cut.scenename).parent
##			if shot.path_root != path_root:
##				shot.path_root = path_root
##				self.changed.append([shot.code, 'path_root', path_root])


			db_scene = self.scenes.get(self.path_to_scenename(cut.scenename))
			if shot.scene != db_scene:
				shot.scene = db_scene
				self.changed.append([shot.code, 'scene', (db_scene.id, db_scene.code)])
		self



if __name__=='__main__':
	#msg = MayaShots_to_Qshot(cachefile='q057.0')
	CUTLISTS = []
	import pprint

	for seqname in ('q001.0','q002.0','q003.0','q004.0','q005.0','q006.0'):
		files = Path(r"N:\rulletrappen\footage\%s\.config"%seqname).files('maya_shotlist_*.py')
##		prinxt files#[-1].str.replace('/','\\')

##		cutlist = cutlist.values()
##		for cut in cutlist:
##			for k, v in cut.items():
##				if isinstance(v, Path):
##					cut[k] = str(v)
##
##		#cachefile = Path(r"N:\rulletrappen\footage\%s\.config"%seqname, 'maya_shotlist.py').append_date()
##		files[-1].write('SHOTS = '+pprint.pformat(cutlist))
##
		cutlist = maya_cache_to_cutlist(files[-1])
		#CUTLISTS.append(cutlist)
		cutlist2qshot = Cutlist_to_qshot('rulletrappen', seqname, cutlist, True)
		CUTLISTS.append([cutlist, cutlist2qshot])


	CUTLISTS