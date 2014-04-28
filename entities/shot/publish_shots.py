import datetime
import imp
from pprint import pformat
from qshot._dependencies.qpath import Path
from qlib.dicts import sdict

try:
	import pymel.all as p
	import qshot.maya.commands as qcm
except:
	pass


def svnRevision():
	#if not hasattr(self, '_svnRevision'):
	scene = p.sceneName()
	revision = p.mel.system("svn info \"%s\"" % scene)
	if 'Not a versioned' in revision:
		return ' - svn: none'

	if 'Revision: ' in revision:
		revision = revision.split('Revision: ')[-1].split('\r')[0]

	if all([x.isdigit() for x in revision]):
		return int(revision)
	return -1


class MayaPublish(object):
	def __init__(self,
	             projectdir='n:/rulletrappen',
	             replace_cache=False,
	             write_cache=True,
	             print_shots=True):
		self.changes = []
		self.reject = False
		self.replace_cache = replace_cache
		self.write_cache = write_cache
		self.print_shots = print_shots

		self.scenename = str(Path(p.sceneName()).stem)
		self.seqname = self.scenename.split('_')[0]

		self.cache = Path(projectdir+'/edit/publish/maya/%s.py' % self.seqname)
		self.main()

	def main(self):
		self.shots, self.cached_shots, self.maya_shots = self.getShots()

		if self.changes:
			# If any shot has changed since the last publish, show message asking
			# for confirmation before writing. If OK, self.writeCaheFile is called
			# from window's Ok button.
			self.showMessage()
		elif self.write_cache:
			return self.writeCacheFile()


	def getShots(self, prnt=True):

		if self.cache.exists() and not self.replace_cache:
			try:
				cached_shots = imp.load_source('shots', self.cache).SHOTS
				cached_shots = sdict(dict([(s['shotName'],s) for s in cached_shots]))
			except:
				print 'ERROR: Something wrong with the cache file. Creating a new one'
				self.cache.remove()
				self.cache.replace('.py','.pyc').remove()
				cached_shots = sdict()
		else:
			cached_shots = sdict()

		# cached_shots may include deleted shots that used to belong to current Maya scene
		# Delete scene entries for all cached shots that belong to this scene
		for c in cached_shots.values():
			if c['scene']==self.scenename:
				c['scene'] = None

		#prinxt '-'*80; print 'Cached shots'; prnt(cached_shots)

		# get shots in current maya scene
		maya_shots = qcm.getShots()
		maya_shots = sdict(dict([(s['shotName'],s) for s in maya_shots]))

		# add more data, stringify PyMel entries
		for s in maya_shots.values():
			for k in ('clip', 'currentCamera', 'message', 'shot'):
				s[k] = str(s[k])
			s['scene'] = self.scenename
			s['published'] = datetime.datetime.now().strftime('%Y-%m-%d %H.%M.%S')
			s['svnRevision'] = svnRevision()

		#prinxt '-'*80; print 'Maya shots'; prnt(maya_shots)

		#compare shit
		prints = []
		for name, s in maya_shots.items():
			c = cached_shots.get(name)

			cam = s['currentCamera']
			s['ratio'] = (p.getAttr(cam + '.horizontalFilmAperture') /
				          p.getAttr(cam + '.verticalFilmAperture'))
			s['ratio_str'] = str(s['ratio'])[:4]
			#if s['ratio_str']=='1.5':
			#	prinxt 'ASPECT RATIO ERROR', s['shotName']
			#	#aspect_fuckers.append(s['shotName'])
		#fuckThisShit = (ratio < 1.77 or ratio > 1.78)

			#prnt = name
			if not c:
				continue
			for k in ('startFrame', 'endFrame', 'sequenceStartFrame', 'sequenceEndFrame'):
				#prnt += ' - %s: %i/%i' % (k, c[k], s[k])
				if c[k]!=s[k]:
					self.changes.append('%s - %s - %s' % (name, k, '%i/%i' % (c[k], s[k])))
			prints.append(prnt)
		#prinxt '\n'.join(prints)

		# merge cached sots and maya_shots
		SHOTS = cached_shots.copy()
		SHOTS.update(maya_shots)

		if self.print_shots:
			print '-'*80
			print 'Merged shots'
			self.prnt(SHOTS)

		self.cached_shots = cached_shots
		self.maya_shots = maya_shots

		return SHOTS, cached_shots, maya_shots


	def prnt(self, shots):
		print '\n'.join([ '%s %s - %i, %i (r%s, %s)' \
	                      % (s['shotName'], ('(%s'%s.get('scene','')+'.ma)').ljust(20),
	                         s['startFrame'],s['endFrame'],
	                         s.get('svnRevision'), s.get('published')) for s in shots.values()])



	def showMessage(self):
		def gui():
			message = 'Edit has changed compared to last published shotlist:\n' + '\n'.join(self.changes)
			print message
			#p.confirmDialog(t='Warning', m=message)
			#raise Exception(message)
			#with p.window(width=500, height=200) as self.window:
			with p.formLayout(w=450, h=300) as form:
				scroll = p.scrollField(text=message)
				if self.write_cache:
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
		self.shots, self.cached_shots, self.maya_shots = self.getShots()
		self.writeCacheFile()
		#p.deleteUI(self.window)
		p.layoutDialog(dismiss=True)

	def writeCacheFile(self, *x):
		self.cache.write('SHOTS = %s' % pformat(self.shots.values()))
		print self.cache.normpath().str.replace('/','\\')
		return True


def publish_maya(prnt=True, write_cache=True, replace_cache=False):
	get_maya_shots(prnt=prnt, write_cache=True, replace_cache=replace_cache)


def get_maya_shots(prnt=True, write_cache=False, replace_cache=False):
	def prnt(shots):
		print '\n'.join([ '%s %s - %i, %i (r%s, %s)' \
			              % (s['shotName'], ('(%s'%s.get('scene','')+'.ma)').ljust(20),
			                 s['startFrame'],s['endFrame'],
		                     s.get('svnRevision'), s.get('published')) for s in shots.values()])

	now = datetime.datetime.now().strftime('%Y-%m-%d %H.%M.%S')
	sceneName = str(Path(p.sceneName()).stem)
	seqname = sceneName.split('_')[0]
	cache = Path('n:/pelle2/edit/publish/maya/%s.py' % seqname)

	if cache.exists() and not replace_cache:
		cached_shots = imp.load_source('shots', cache).SHOTS
		cached_shots = sdict(dict([(s['shotName'],s) for s in cached_shots]))
	else:
		cached_shots = sdict()

	# cached_shots may include deleted shots that used to belong to current Maya scene
	# Delete scene entries for all cached shots that belong to this scene
	for c in cached_shots.values():
		if c['scene']==sceneName:
			c['scene'] = None

	#prinxt '-'*80; print 'Cached shots'; prnt(cached_shots)


	# get shots in current maya scene
	maya_shots = qcm.getShots()
	maya_shots = sdict(dict([(s['shotName'],s) for s in maya_shots]))

	# add more data, stringify PyMel entries
	for s in maya_shots.values():
		for k in ('clip', 'currentCamera', 'message', 'shot'):
			s[k] = str(s[k])
		s['scene'] = sceneName
		s['published'] = now
		s['svnRevision'] = svnRevision()

	#prinxt '-'*80; print 'Maya shots'; prnt(maya_shots)

	#compare shit
	prints, errors = [], []
	aspect_fuckers = []
	for name, s in maya_shots.items():
		c = cached_shots.get(name)

		cam = s['currentCamera']
		s['ratio'] = (p.getAttr(cam + '.horizontalFilmAperture') /
		              p.getAttr(cam + '.verticalFilmAperture'))
		s['ratio_str'] = str(s['ratio'])[:3]
		if s['ratio_str']=='1.5':
			print 'ASPECT RATIO ERROR', s['shotName']
			aspect_fuckers.append(s['shotName'])
		#fuckThisShit = (ratio < 1.77 or ratio > 1.78)

		#prnt = name
		if not c:
			continue
		for k in ('startFrame', 'endFrame', 'sequenceStartFrame', 'sequenceEndFrame'):
			#prnt += ' - %s: %i/%i' % (k, c[k], s[k])
			if c[k]!=s[k]:
				errors.append('%s - %s - %s' % (name, k, '%i/%i' % (c[k], s[k])))
		prints.append(prnt)
	#prinxt '\n'.join(prints)

	# merge cached shots and maya_shots
	SHOTS = cached_shots.copy()
	SHOTS.update(maya_shots)
	prnt(SHOTS)

##	if prnt:
##		prinxt '-'*80
##		prinxt 'Merged shots'
##		prnt(SHOTS)

	if errors:
		message = 'Edit has changed compared to last published shotlist:\n' + '\n'.join(errors)
		print message
		#p.confirmDialog(t='Warning', m=message)
		#raise Exception(message)
		with p.window(width=500, height=200):
			with p.horizontalLayout():
				p.scrollField(text=message)

	print 'Aspect Ratio', aspect_fuckers
	if aspect_fuckers:
		p.confirmDialog(t='Aspect Ratio Errors',
		                m='Aspect Ratio Errors: ' + ', '.join(aspect_fuckers))

	if write_cache:
		cache.write('SHOTS = %s' % pformat(SHOTS.values()))
		print cache.normpath().str.replace('/','\\')
		return cache, SHOTS.values()
	return SHOTS.values()


##class Publish3(object):
##	__shared_state__ =
##	def __init__(self, projectname)


def shotgun_publish_shots(projectname, seqname, shotdata=None,
                          refresh_instances=False):
	import qbrain2

	# get project
	pp = qbrain2.Project.find(projectname)

	# get sequence
	sequence = pp.get_seq(seqname)
	scenes = pp.get_scenes()

	if not sequence:
		# Sequence not found. Create it, set shots to empty
		sequence = qbrain2.Seq(seqname)
		shotlist = {}
	else:
		shotlist = sequence.get_shots(
		              fields=('sg_sequence sg_scene sg_cut_in sg_cut_out '
		                      'sg_edit_in sg_edit_out sg_cut_duration').split(' '))

	# map cutlist/mayacache shotdata to shotgun shotlist
	for data in shotdata:
		## dont do this:
		## shot = sequence.get_shot(data['name'])
		## Makes a full Shotgun query for each missing shot
		if data['name'] in shotlist:
			# Using existing Shot entity (from session)
			shot = shotlist.get(data['name'])
		else:
			# Create new Shot instance
			shot = qbrain2.Shot(data['name'], project=pp)

		# set sequence
		shot.sequence = sequence

		# Set scene  (create it if it doesn't exist)
		scenename = data['scene'].replace('_anim', '').replace('_light', '')# > resolve
		pending_scenes = scenes.get_pending_new()
		if scenename not in scenes.names() and scenename not in pending_scenes.names():
			# Create scene
			shot.scene = qbrain2.Scene(scenename, project=pp)
			# buggy shitfucker! Add name to named
		else:
			try:
				# bugggg - what if pending
				shot.scene = scenes.get(scenename)
			except:
				# this is so bad
				# get pending is just a fokkin mess
				new_scenes = scenes.get_pending_new()
				#qbrain2.SceneList(scenes._shared['pending_new']['Scene'])
				# scenes.get_pending()['new']['Scene']
				shot.scene = new_scenes.get(scenename)

		# set misc fields
		shot.sg_cut_in = data['cut_in']
		shot.sg_cut_out = data['cut_out']
		shot.sg_edit_in  = data['edit_in']
		shot.sg_edit_out = data['edit_out']
		shot.sg_cut_duration = data['edit_out'] - data['edit_in'] + 1

	pp.commit()

	if refresh_instances:
		raise NotImplemented('refresh_instances')
		# Make sure all entity objects have the latest data from Shotgun
		sequence.shots # sync, fetch? test this
		shot.scene.shots # sync, fetch? test this

	return shotlist

def shotgun_publish(projectname, seqname, refresh_instances=False):
	import reader
	import projectpaths
	ppaths = projectpaths.ImageSequence(projectname)

	cachefile = ppaths.GET('maya_cache_file', seqname=seqname)
	shots = reader.MayaReader(cachefile).shots

	#pikk = publish_maya()
	shotgun_publish_shots(projectname, seqname, shots, refresh_instances)

''' test first last sorted

	s1_code = shots.first()
	s1_id = shots.first('id')
	s1_id = shots.first('cut_in')
	so_des = shots.sorted('description')
	shitfuckers = [e.description for e in so_des]
	s1_code = shots.last()
	s1_id = shots.last('id')
	s1_id = shots.last('cut_out')
'''
if __name__=='__main__':
	prjname = 'pelle2'
	seqname = 'q014.0'
	shotgun_publish(prjname, seqname)

##	import qbrain2
##	pp = qbrain2.Project.find('big_buck_bunny')
##	shots = pp.get_shots(fields=('custom_data', 'camera'))
##
##	for s in shots:
##		if s.camera and not s.custom_data:
##			s.sg_custom_data = str({'camera': s.camera})
##	pp.commit()