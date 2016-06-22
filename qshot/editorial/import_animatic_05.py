# ------------------------------------------------------------------------------
# set sys.path
import os,sys,imp
import datetime as dt
from random import randint
import pprint

x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
startup = imp.load_module('startup', *imp.find_module('startup', [x]))
startup.startup()
del(imp, startup)
# ------------------------------------------------------------------------------

import qshot
from qshot import Path, sdict
import qshot.api as api
import qshot._ipython
import qshot.thumbnail_party
import qshot.lib.edl.EDL as edl
reload(edl)
reload(qshot._ipython)
from qshot.sql.helpers import execute
from qshot.sql.model import Project, Sequence, Shot, Version, Activity

IMPORT_ANIMATIC_VERSION = int(Path(__file__).stem.split('_')[-1])
USE_MOVIE = True
OVERWRITE_MOV = True
#DRY_RUN = True
PROJECT_ROOT_HACKBANG = {
    'solan2': 'C:/QVISTEN/solan2',
    'hakkebakke': 'N:/hakkebakke',
    'olsenbanden_2016': 'P:/olsenbanden_2016',
    'elias': 'N:/elias'
}
PRINT_CREATE_VERSION = True
PRINT_PATHS = False
PATH_VERSION = 2

class ImportSequence(object):
	"""
	**`project`**:             The project's name. This must match the `Project.code` property on an existing Qshot project.
	**`sequence`**:            Either the name of an existing sequence, or the new sequence that we want to create.
	**`animatic_version`**:    By default *animatic1*
	**`edit_version`**:        The version number used by the edl and corresponding movie
	**`custom_edit_name`**:    Specify the edit's version name, if it's not simply ``[sequence]_animatic[n]_v00[n]``
	"""
	_repr_html_ = qshot._ipython.import_animatic__ImportSequence

	def __init__(self, project='', sequence='',
	             animatic_version = 1,
	             edit_version = 1,
	             custom_edit_name = False,
	             cut_range = None,
	             #dry_run = False,
	             **swallow):
		for k in ('projectname','seqname'):
			if k in swallow:
				raise qshot.ArgumentError(k)
		self.__dict__ = locals().copy()
		for k in ('self', 'project', 'sequence'):
			del(self.__dict__[k])

		self._projectname = project
		self._seqname = sequence
		self.new_shots = []
		self.all_shots = []
		self.new_versions = []
		self.all_versions = []
		self.changes = []
		self.messages = {}
		self.dry_run = False
		self.project = None
		self.sequence = None
		self.shots = []

		self.paths = EditPaths(project, sequence,
		                       animatic_version, edit_version,
		                       custom_edit_name=custom_edit_name)


		self.cuts = edl.EditList(self.paths['edl'])




	def execute(self,
	            overwrite_data = True,
	            auto_name_shots = False,
	            dry_run = None,
	            create_thumbnails = True,
	            ):
		self.dry_run = dry_run
		if self.dry_run:
			Project.session.DONT_EVEN_THINK_ABOUT_IT = True

		self.project, self.sequence, self.shots = self.get_database_records()

		_pickle_shots_before = _extract_shots(self.shots)

		if auto_name_shots:
			# Auto rename shots in cutlist according to Qvisten standard - {seqname}_s001.0 etc
			self._set_shotnames(self.cuts, self.shots) # todo: set cut.ORPHAN
		else:
			self._match_cuts_to_shots()

		for i, cut in enumerate(self.cuts):
			# Create shots in db if they dont exist; update existing ones with data from edl
			shot = self._create_or_update_shot(cut, overwrite_data)
			version = create_version(shot, cut, self.paths, self.dry_run)
			if not version.id: self.new_versions.append(version)
		#picklefile.write(pickledata, pickle=True)

		#print '\n'.join(sorted(self.messages.values()))
		if not dry_run:
			Project.commit()
			if create_thumbnails:
				self.create_thumbnails()
		else:
			print 'dry_run is True. Nothing changed'

		_pickle_shots_after = _extract_shots(self.shots)
		self.pickle_result = _pickle_shots(self._seqname,
		                                   shots_before = _pickle_shots_before,
		                                   shots_after  = _pickle_shots_after,
		                                   changes = self.changes,
		                                   messages = self.messages,
		                                   #args = self.args,
		                                   cutlist = self.cuts)



	def analyze(self):
		"""Pretty print a html list of changes that will be made"""
		project, sequence, shots = self.get_database_records()
		return _PreviewChanges(self, project, sequence, shots)


	def get_database_records(self, auto_create=False):
		if self.project:
			return self.project, self.sequence, self.shots
		project = Project.find_one(Project.code==self._projectname)
		#if sequence_db:
		#	sequence = sequence_db
		#else:

		sequences = Sequence.find(Sequence.project==project,
	                              Sequence.code==self._seqname)
		if sequences:
			sequence = sequences[0]
			shots = Shot.find(Shot.sequence==sequence)
			shots = dict((s.code,s) for s in shots)

		else:
			shots = {}
			if auto_create:
				sequence = Sequence(code=sequence, project=project)
				sequence.add_to_session()
				print 'Create new sequence: %s' % sequence
			else:
				sequence = None

		return project, sequence, shots


	def _set_shotnames(self, cuts, seqname):
		"""Auto rename shots in cut list according to Qvisten standard - {seqname}_s001.0 etc"""
		# TODO: Check if names are correct already
		names = []
		for i, cut in enumerate(cuts):
			num = i + 1
			cut.CODE = '{seqname}_s{num:03d}.0'.format(**locals())
			names.append(cut.CODE)
		return names


	def _match_cuts_to_shots(self):
		cuts_by_name = dict((x.clip_name[:13],x) for x in self.cuts)
		if len(cuts_by_name) != len(self.cuts):
			raise Exception('duplicate names in edl')
		orphans = []
		for name, cut in cuts_by_name.items():
			if name in self.shots.keys():
				cut.CODE = name
				self.shots[name].CUT = cut # not needed
				cut.NEW = False
			else:
				orphans.append(cut)
				cut.CODE = name
				cut.NEW = True

		for s in self.shots.values():
			if not hasattr(s, 'CUT') and s.status != 'omt':
				s.status = 'omt'
				msg = ('<font color=red>  Remove <b>%s</b><br>' % (s.code))
				self.messages[s.code] = msg
		return orphans


	def _create_or_update_shot(self, cut, overwrite_data):
		"""Create shots in db if they dont exist; update existing ones with data from edl"""
		code = cut.CODE#clip_name[:13]
##		print code, cut.edit_in.frame, cut.edit_out.frame

		SHOT = self.shots.get(code)
		if SHOT:
			if overwrite_data:
				changes = apply_cutdata_to_shot(SHOT, cut,
				                                self.paths['audio'], self.dry_run)
				if changes:
					self.changes.append(changes)
			self.all_shots.append(SHOT)
		else:
			SHOT = create_shot(self, self.project, self.sequence, cut,
			                   self.paths['audio'], self.dry_run)
			self.new_shots.append(SHOT)
			self.all_shots.append(SHOT)
			#msg = ('<font color=blue>  Create <b>%s</b> (%s frames)</font><br>' % (SHOT.code, SHOT.cut_duration))
			print 'Create %s' % SHOT
			#self.messages[SHOT.code] = msg
		return SHOT


	def create_thumbnails(self):
		#if USE_MOVIE:
		#	raise Exception('using movie, bitch')
		import qshot.thumbnail_party as filmstrip
		for s in self.all_shots:
			for v in s.versions:
				if not v._thumbnail:
					qshot.thumbnail_party.create_filmstrip(v)



def create_shot(SELF, project, sequence, cut, audio_path, dry_run):
	shot = Shot(code=cut.CODE, status='rdy')
	if not dry_run:
		shot.project = project
		shot.sequence = sequence
		shot.add_to_session()
	changed = apply_cutdata_to_shot(shot, cut, audio_path, dry_run)
	return shot


def apply_cutdata_to_shot(shot, cut, audio_path, dry_run):
	# not sure if cut_in/out should be same
	change_values = {
	    'cut_in':   cut.edit_in.frame,
	    'cut_out':  cut.edit_out.frame-1,
	    'edit_in':  cut.edit_in.frame,
	    'edit_out': cut.edit_out.frame-1,
	}
	changed = {'shotname': shot.code,
	           'length': [shot.cut_duration]}
	for k, new_value in change_values.items():
		old_value = getattr(shot, k)
		if old_value != new_value:
			changed[k] = [old_value, new_value]
			if not dry_run or shot.id is None:
				setattr(shot, k, new_value)

	if len(changed) == 2:
		changed = None
	else:
		changed['length'].append(shot.cut_out-shot.cut_in+1)
##		if shot.id and changed['new_length'] != changed['old_length']:
##			msg = '<font color=green>  Change <b>%s</b> length from %s to %s</font><br>' \
##			    % (changed['shotname'],
##			       changed['old_length'],
##			       changed['new_length'])
##			#SELF.messages[shot.code] = msg

####	shot.audio =    audio_path
####	shot.audio_offset = cut.edit_in.frame
##	#if changed and (shot.cut_duration != cut.edit_length):
##	print (('%s/%s source in/out: %s/%s, edit in/out: %s/%s - '
##           'length: %s > %s') % (shot.code, cut.clip_name,
##	                             cut.source_in.frame, cut.source_out.frame,
##	                             cut.edit_in.frame, cut.edit_out.frame,
##	                             shot.cut_duration, cut.edit_length))
	return changed



def create_version(shot, cut, paths, dry_run):
	# todo: Check if version exists
	movie = Path(paths['movie_seq'])
	movie_date = movie.modified().datetime
	version_code = '%s_%s' % (shot['code'], movie.stem[7:]) # goddamn hack whore
	version = None
	if shot.versions:
		for shot_version in shot.versions:
			if version_code == shot_version.code:
				version = shot_version
				break

	if not version:
		version = Version(version_code,
		                  project = shot.project,
		                  sequence = shot.sequence,
		                  shot = shot,
		                  layer = 'main',
		                  oldest = movie_date, # cheap whore
		                  newest = movie_date, # cheap whore
		                  master = True)
		if PRINT_CREATE_VERSION:
			print 'Create', version
	else:
		version

	version_args = dict(code          = version_code,
	                    name          = movie.stem[7:],
	                    source_in     = cut.edit_in.frame,
	                    source_out    = cut.edit_out.frame-1,
	                    length        = cut.edit_length,
	                    _filetypes    = 'mov',
	                    path_root     = paths['root'],
	                    path_base     = (paths['movie_seq']).replace(paths['root']+'/', '').replace('.mov', '.%s'),
	                    size          = movie.size_bytes(),
	                    step          = 'animatic',
	                    _metadata = str({'import_animatic': IMPORT_ANIMATIC_VERSION,
	                                     'user': qshot.LoggedInUser.name,
	                                     'qshot_version': qshot.__detailed_version__})
	                    )
	for k, v in version_args.items():
		if getattr(version, k) != v:
			setattr(version, k, v)

	if not dry_run and not version.id:
		version.add_to_session()
	return version

# ------------------------------------------------------------------------------

def expand_paths(paths1):
	paths = paths1.copy()
	i = 0
	while any(['{' in p for p in paths.values() if isinstance(p, basestring)]):
		for k,v in paths.items():
			if isinstance(v, basestring):
				paths[k] = v.format(**paths)
		i += 1
		if i > 1000:
			raise StopIteration('GODDAMNIT')
	return paths

if PATH_VERSION==1:
	class __EditPaths(sdict):
		_repr_html_ = qshot._ipython.import_animatic__EditPath

		def __init__(self, projectname,
			         seqname,
			         animatic_version = 1,
			         edit_version = 1,
			         get_template = False,
			         custom_edit_name=False):
			self._args = locals().copy()
			self._args.pop('self')

			paths = {}
			paths['seqname'] = seqname
			paths['edit_version'] = edit_version
			if custom_edit_name:
				paths['edit_version_name'] = edit_version
			else:
				paths['edit_version_name'] = 'v{0:03d}'.format(edit_version)
			paths['animatic_name'] = 'animatic%i_%s' % (animatic_version, paths['edit_version_name'])
			paths['root']      = PROJECT_ROOT_HACKBANG[projectname]
			paths['seq']       = '{root}/editorial/sequences/{seqname}'

			paths['edl']       = "{root}/editorial/publish/edl/{seqname}_{animatic_name}.edl"
			paths['audio']     = "{seq}/audio/{seqname}_{edit_version_name}.wav"
			#paths['audio']     = "{seq}/audio/{seqname}_{animatic_name}.wav"
			paths['movie_seq'] = "{seq}/animatic/{seqname}_{animatic_name}.mov"
			paths['movie_shot']= "{seq}/animatic/shots/SHOT_animatic.mov"

			if not USE_MOVIE:
				paths['animatic_imseq_dir']= '{root}/editorial/animatic/{seqname}'
				paths['imseq_path']= '{animatic_imseq_dir}/{seqname}_%04d.%s'

				imq = ("{seq}/animatic/SHOT/{edit_version_name}/SHOT_{animatic_name}.%05d.%s")

			path_template = paths
			paths = expand_paths(paths)

			paths['movie_seq'] =_find_movie(paths['movie_seq'])
			if not paths['movie_seq']:
				raise OSError('Could not find sequence movie in %s/animatic' % paths['seq'])

			#if PRINT_PATHS:
			self._data = []

			for k in sorted(paths.keys()):
				if k == 'imseq_dest':
					self._data.append([k, '', paths[k]])
				else:
					v = paths[k]
					if k in ('edit_version', 'seqname', 'edit_version_name'):
						self._data.append([k, '', paths[k]])
					else:
						path = Path(v.format(**paths))
						exists = (path.exists() if k in ('root','edl','audio')\
							      else path.parent.exists())
						self._data.append([k, exists, path])

						if PRINT_PATHS:
							print '{key}{path} - (exists: {exists})'.format(key=k.ljust(20,'.'),
								                                             path=path,
								                                             exists=exists)
			#if get_template:
			#	return path_template
			#return paths
			self.__dict__.update(paths)
			self._path_template = path_template
else:
	class EditPaths(sdict):
		_repr_html_ = qshot._ipython.import_animatic__EditPath

		def __init__(self, projectname,
			         seqname,
			         animatic_version = 1,
			         edit_version = 1,
			         get_template = False,
			         custom_edit_name=False):
			self._args = locals().copy()
			self._args.pop('self')

			paths = {}
			paths['seqname'] = seqname
			paths['edit_version'] = edit_version
			if custom_edit_name:
				paths['edit_version_name'] = edit_version
			else:
				paths['edit_version_name'] = 'v{0:03d}'.format(edit_version)
			paths['animatic_name'] = 'animatic%i_%s' % (animatic_version, paths['edit_version_name'])
			paths['root']      = PROJECT_ROOT_HACKBANG[projectname]
			paths['seq']       = '{root}/editorial/sequences/{seqname}'

			paths['edl']       = "{root}/editorial/publish/edl/{seqname}_{animatic_name}.edl"
			paths['audio']     = "{seq}/audio/{seqname}_{edit_version_name}.wav"
			#paths['audio']     = "{seq}/audio/{seqname}_{animatic_name}.wav"
			paths['movie_seq'] = "{seq}/animatic/{seqname}_{animatic_name}.mov"
			paths['movie_shot']= "{seq}/animatic/shots/SHOT_animatic.mov"

			if not USE_MOVIE:
				paths['animatic_imseq_dir']= '{root}/editorial/animatic/{seqname}'
				paths['imseq_path']= '{animatic_imseq_dir}/{seqname}_%04d.%s'

				imq = ("{seq}/animatic/SHOT/{edit_version_name}/SHOT_{animatic_name}.%05d.%s")

			path_template = paths
			paths = expand_paths(paths)

			paths['movie_seq'] =_find_movie(paths['movie_seq'])
			if not paths['movie_seq']:
				raise OSError('Could not find sequence movie in %s/animatic' % paths['seq'])

			#if PRINT_PATHS:
			self._data = []

			for k in sorted(paths.keys()):
				if k == 'imseq_dest':
					self._data.append([k, '', paths[k]])
				else:
					v = paths[k]
					if k in ('edit_version', 'seqname', 'edit_version_name'):
						self._data.append([k, '', paths[k]])
					else:
						path = Path(v.format(**paths))
						exists = (path.exists() if k in ('root','edl','audio')\
							      else path.parent.exists())
						self._data.append([k, exists, path])

						if PRINT_PATHS:
							print '{key}{path} - (exists: {exists})'.format(key=k.ljust(20,'.'),
								                                             path=path,
								                                             exists=exists)
			#if get_template:
			#	return path_template
			#return paths
			self.__dict__.update(paths)
			self._path_template = path_template


def _find_movie(moviepath):
	#if retry > 10:
	#	raise Exception('goddamn')
	moviepath = Path(moviepath)
	name = moviepath.stem
	movies = Path(moviepath).parent.movies()
	for f in movies:
		if f.stem.startswith(name):
			return f
	#return _find_movie(moviepath.replace('animatic1','amimatic'), retry+1)

def check_cut_duration():
	shots = m.Shot.find(m.Shot.projectname=='hakkebakke')
	for s in shots:
		if s.cut_duration != s.cut_out - s.cut_in + 1\
		   and (s.cut_out, s.cut_in) != (0,0):
			raise Exception('cut_duration')




def _pickle_shots(seqname, **data): # args
	f = Path(r'C:\qvisten_pipeline\qshot-dev\qshot\editorial\%s_{0}.pcl'
	         % (seqname)).append_date(now=True)
	pickle_cutlist, pickle_data = None, None
	try:
		picklefile_cutlist = Path(f.format('cutlist'))
		picklefile_cutlist.write(data.pop('cutlist'), pickle=True)
		pickle_cutlist = picklefile_cutlist.read(pickle=True)
	except Exception as err1:
		print 'pickle error', repr(err1), picklefile_cutlist

	try:
		picklefile_data = Path(f.format('data'))
		picklefile_data.write(data, pickle=True)
		pickle_data = picklefile_data.read(pickle=True)
	except Exception as err2:
		print 'pickle error', repr(err2), picklefile_cutlist

	text = 'import datetime\nfrom qshot import Path\n\n'+pprint.pformat(data)
	prettyprinted = Path(f.replace('.pcl','.py').replace('_{0}','')).write(text)

	del(f, seqname, data)

	return locals()


def _extract_shots(shots, strip_thumbnails=False):
	pickleshots = {}
	for k,s in shots.items():
		s = s.extract()
		#s['CUT'] = s['CUT'].__dict__
		s.pop('CUT', None)
		s.pop('thumbnail', None)
		s['sequence'] = s.get('sequence',{}).get('ID')
		s['project'] = s['project']['ID']
		s['versions'] = [v['id'] for v in s.get('versions', {})]
		pickleshots[s['code']] = s
	return pickleshots


class _PreviewChanges(sdict):
	_repr_html_ = qshot._ipython.import_animatic__ImportSequence

	def __init__(self, importer, project, sequence, shots):
		imp = importer
		cuts = edl.EditList(imp.paths['edl'])
		#if self.cut_range:
		#	cuts = cuts[self.cut_range[0]:self.cut_range[1]]

		self.path_edl = imp.paths['edl']
		self.path_movie=imp.paths['movie_seq']
		self.path_audio=imp.paths['audio']

		if not shots:
			self.existing_shots = []
			self.create_shots_count = len(cuts)
		else:
			self.existing_shots = shots.values()
			self.create_shots_count = len(cuts) - len(shots)
		self.existing_sequence = sequence
		self.create_sequence = imp._seqname if sequence is None else False

		imp._set_shotnames(cuts, imp._seqname)
		create_shots = []
		for c in cuts:
			if c.CODE not in shots:
				#create_shots.append('%s - <tt>%s - %s</tt> (%i frames)' % (c.CODE, c.edit_in, c.edit_out, c.edit_length))
				create_shots.append(c)
		self.create_shots = edl.EditList(create_shots)._repr_html_()

		self.edit_changes(shots, cuts)

	def edit_changes(self, shots, cuts):
		changes = {}
		for c in cuts:
			if c.CODE in shots:
				s = sdict(shots[c.CODE].extract())
				x =  apply_cutdata_to_shot(s, c,
				                           importer.paths['audio'], dry_run=True)
				if x:
					changes[c.CODE] = x
		if changes:
			self.edit_changes = self.make_table(changes)
		else:
			self.edit_changes = None

	def make_table(self, changes):
		change_table = []
		columns = ['shot','edit_in','edit_out','cut_in','cut_out','length']
		for shotname, change in changes.items():
			entry = [shotname]
			for key in columns[1:]:
				if key not in change:
					entry.append('')
				elif change[key][0] != change[key][1]:
##					entry.append(('<font color=grey>old:</font> %i<br>'
##					              '<font color=grey>new:</font> %i'
##					            % (change[key][0], change[key][1])))
					#entry.append(('%i <span class="glyphicon glyphicon-arrow-right"></span> %i' % (change[key][0], change[key][1])))
					entry.append(('%i > %i' % (change[key][0], change[key][1])))
				else:
					entry.append('<font color=grey>unchanged: %s</font>'% change[key][0])
			change_table.append(entry)

		import jinja2
		html = jinja2.Environment().from_string(qshot._ipython.LIST_TABLE_TEMPLATE)
		html = html.render(headers=columns, rows=change_table)
		return html


##		create_shots = [x for x in shotnames if x not in shots]
##		if not shots:
##			create_shots_txt = '%s <i>to</i> %s' % (create_shots[0], create_shots[-1])
####			', '.join(create_shots[:5])
####			create_shots_txt += '<br><i>[trunctated %i shots]</i><br>' % (len(cuts)-10)
####			create_shots_txt += ', '.join(create_shots[-5:])
##			self.create_shots = create_shots_txt
##		else:
##			self.create_shots = ', '.join(create_shots)


def batch_import(projectname, entries, prompt=False, shotnames=None, auto_name_shots=False):
	result = {}
	#project = Project.find_one(Project.code==projectname)
	for seqname, edit_version in entries:
		importer = ImportSequence(projectname, seqname,
		                          edit_version = edit_version)
		importer.main(move_to_shotfolders = False,
		              auto_name_shots = auto_name_shots,
		              overwrite_data = True,
		              shotnames = shotnames)
		result[seqname] = importer

	print '<body style="font-family:courier">'
	for seq in sorted(result.keys()):
		importer = result[seq]
		print '<h3>%s</h3>' % seq
		for shot in sorted(importer.messages.keys()):
			print importer.messages[shot]
		print '<hr>'
	return result

if __name__=='__main__':
	importer = ImportSequence('hakkebakke', 'q020.0', edit_version = 2)
	importer.analyze()
	importer.execute(dry_run=False)