from __future__ import print_function, absolute_import

from __future__ import division
import qshot
from qshot import sdict, Path
import qshot.lib.ipython_helpers as ipy
from qshot import loggers
LOG = loggers.getLogger(__name__)


PROJECT_ROOT_HACKBANG = {
    'solan2': 'C:/QVISTEN/solan2',
    'hakkebakke': 'N:/hakkebakke',
    'kutoppen': 'N:/kutoppen',
    'olsenbanden_2016': 'P:/olsenbanden_2016',
    'elias': 'N:/elias',
    'solan3': 'G:/solan3',
    'knerten4': 'N:/knerten4',
    'nsb_app_2017': 'P:/nsb_app_2017'
}

class EditPaths(sdict):
	"""
	ChatGPT: Represents paths for various assets related to a project sequence edit.

	The `EditPaths` class is responsible for creating, managing, and
	organizing file paths for various types of media (e.g., EDL, XML,
	audio, video) associated with an edit of a sequence within a project.
	Paths are often auto-generated based on project names, sequence names,
	and other parameters. Custom path overrides can be applied to alter
	default behavior.

	Example paths stored in the `EditPaths` object might include EDL
	files, XML files, audio tracks, video files, and more, for a given
	project and sequence::

		{
			'audio': '',
			'audio_output': 'N:/knerten4/FooTagE/000_movie/audio/SHOTNAME_v001.wav',
			'date_edl': datetime.datetime(2016, 11, 1, 14, 44, 33, 1),
			'movie_date': datetime.datetime(2016, 11, 1, 14, 44, 33, 1),
			'date_wav': None,
			'date_xml': datetime.datetime(2016, 11, 1, 14, 44, 33, 1),
			'edit_version': 'v001',
			'edl': u'N:/knerten4/editorial/qshot_import/q000.0_movie/KNERTEN_09_20161027_TC_spor1.edl',
			'import_dir': u'N:/knerten4/editorial/qshot_import/q000.0_movie',
			'movie': u'N:/knerten4/editorial/qshot_import/q000.0_movie/KNERTEN_09_20161027_TC_spor1.mp4',
			'premiere': '',
			'projectname': 'knerten4',
			'root': 'N:/knerten4',
			'seq_dir': 'N:/knerten4/editorial/sequences/000_movie',
			'seqname': '000_movie',
			'shot_output': 'N:/knerten4/editorial/sequences/000_movie/animatic/SHOTNAME_v001.mov',
			'wav': '',
			'xml': u'N:/knerten4/editorial/qshot_import/q000.0_movie/KNERTEN_09_20161027_TC_spor1.xml'
		}

	Attributes:
		_repr_html_ (method): HTML representation of the `EditPaths` object for IPython.
		_path_overrides (dict): Overrides for default path locations.
		_args (dict): Local copy of initialization parameters.
	"""
	_repr_html_ = ipy.import_animatic__ImportSequence

	def __init__(self, projectname, seqname, projectdir, import_dir,
		         edit_name = '',
		         path_overrides = None,
		         version_number = None,
	             lazy = False,
		         **swallow):
		"""
		Creates the base structure of paths and sets defaults. If ``lazy``
		is False, paths are immediately processed and determined.

		Args:
			projectname (str): Name of the project.
			seqname (str): Name of the sequence within the project.
			projectdir (str): Directory of the project root.
			import_dir (str): Directory where files related to the edit are imported from.
			edit_name (str, optional): Name for the edit (e.g., "v001"). Defaults to ''.
			path_overrides (dict, optional): Dictionary to override default paths. Defaults to None.
			version_number (int, optional): Version number of the edit. Defaults to None.
			lazy (bool, optional): If True, path processing is deferred. Defaults to False.
			swallow (dict): Additional arguments passed but not used.
		"""
		#if edit_name and version:
		#	raise qshot.exc.ArgumentError('Cannot pass both `edit_name` and `version`')
		LOG.debug('')
		self._path_overrides = path_overrides = (path_overrides or {})
		self._args = locals().copy()
		del(self._args['self'], self._args['swallow'], self._args['path_overrides'])

		# Initialize path-related attributes to None
		for k in (
			'root', 'import_dir', 'edl', 'xml', 'audio', 'movie', 'premiere',
			'edl_date', 'xml_date', 'audio_date', 'movie_date', 'premiere_date'
		):
			self.__dict__[k] = None

		if not lazy:
			self.main(import_dir)

	def main(self, import_dir):
		"""
		Main processing function for setting paths based on import directory.

		The function sets up paths for various media types (EDL, XML,
		audio, video) based on the `import_dir` and any path overrides. It
		also handles formatting of the import directory if necessary.

		Args:
			import_dir (str): Directory from which files are imported.
		"""
		import_dir = Path(self._args['import_dir']).fslash
		path_overrides = self._path_overrides

		# Format the import directory string if it contains placeholders
		if '{' in import_dir:
			format_args = self._args.copy()
			for k, v in format_args.items():
				format_args[k.upper()] = v
			import_dir = import_dir.format(**format_args)
		#elif not import_dir.parent.endswith('editorial/qshot_import'):
		#	raise Exception('import_dir is not located in editorial/qshot_import')
		LOG.debug('import_dir=%s' % import_dir)

		# Collect paths based on existing import directory
		paths = {
		    #'root':        PROJECT_ROOT_HACKBANG.get(self._args['projectname'],
		    #                                         'N:/%s' % self._args['projectname']),\
		    #'projectname': project['code'],
		    #'seqname':     seqname,
		    #'vers'
		    'import_dir':  ''
		}
		if import_dir:
			files_by_type = self.find_files(import_dir, path_overrides)
			paths.update({
				'projectdir':  self._args['projectdir'],
				'import_dir':  import_dir,
			    'edl':         files_by_type.get('edl',''),
			    'xml':         files_by_type.get('xml',''),
			    'audio':       files_by_type.get('wav',''),
			    'movie':       files_by_type.get('mov','') or files_by_type.get('mp4',''),
			    'premiere':    files_by_type.get('prproj', '')})
				
			# Override paths based on user-defined settings
			for k, v in path_overrides.items():
				if v:
					if '/' not in v and '\\' not in v:
						paths[k] =  Path(import_dir, v)
					elif v:
						paths[k] =  v
					LOG.nag('Set path override: {} = {}'.format(k, paths[k]))

##			for ext in ('xml','wav'):
##				if files_by_type.ext]:
##					paths.update({ext: files_by_type[ext].str,
##					              'date_'+ext: files_by_type[ext].modified().datetime})
##				else:
##					paths.update({ext: '', 'date_'+ext: None})
		else:
			LOG.warn('import_dir not specified - only using paths passed to App')
			paths.update(path_overrides)

##		paths['audio'] = paths['wav']
		# set dates for media files
		for k in ('movie', 'audio', 'edl', 'xml'):
			if k in paths:
				if paths[k]:
					paths[k+'_date'] = Path(paths[k]).modified().datetime
				else:
					paths[k+'_date'] = ''

		# try to figure out version number from path. Deprecated - too much magic
		##self._set_edit_version(paths, edit_name, version, import_dir)
		args = paths.copy()
		args.update(dict((k,self._args[k]) for k in ('projectname','seqname',
		                                             'version_number','edit_name')))

		paths['seq_dir']    = '{projectdir}/editorial/sequences/{seqname}'.format(**args)

		# audio_output path for stop motion projects is completely different and will be set elsewhere
		#args.update({'projectname': project['code'], 'seqname':seqname, )
		from qshot.filesys import PROJECTPATHS_NEEDFIX
		paths['audio_output']  = '{projectdir}/footage/{seqname}/audio/SHOTNAME_v{version_number:03d}.wav'.format(**args)
		paths['shot_output']   = '{seq_dir}/{edit_name}/SHOTNAME_v{version_number:03d}.mov'.format(seq_dir=paths['seq_dir'], **args)

		# Normalize paths and set any None values to empty strings
		for k, v in paths.items():
			if v is None:
				paths[k] = ''
			elif '/' in str(v) or '\\' in str(v):
				paths[k] = Path(v).normpath()
		self.__dict__.update(paths)

	def find_files(self, import_dir, path_overrides):
		"""
		Find files in the import directory based on type and path overrides.

		The method searches the `import_dir` for files matching expected
		media types (e.g., EDL, XML, audio, video) and applies any
		overrides specified in `path_overrides`.

		Args:
			import_dir (str): Directory to search for files.
			path_overrides (dict): Dictionary of path overrides for specific media types.

		Returns:
			dict: A dict mapping file types to found files.
		"""
		# This method is a bit confusing in how finding files on disk work when
		# alternatives are specified in path_overrides
		files_by_type = import_dir.files()
		files_by_type = {'edl':[], 'xml':[], 'mov':[], 'mp4':[], 'wav':[], 'prproj':[]}
		if 'movie' in path_overrides:
			del files_by_type['mov'], files_by_type['mp4']
		if 'audio' in path_overrides:
			del files_by_type['wav']
		if 'edl' in path_overrides:
			del files_by_type['edl']

		for f in Path(import_dir).files():
			ext = f.ext2
			if ext in files_by_type:
				files_by_type[ext].append(f)
##		if files_by_type['mp4'] and not files_by_type['mov']:
##			files_by_type['mov'] = files_by_type.pop('mp4')
##		else:
##			files_by_type.pop('mp4')

		for ext, files in files_by_type.items():
			if path_overrides.get(ext):
				if '/' in path_overrides[ext] or '\\' in path_overrides[ext]:
					files_by_type[ext] = path_overrides[ext]
				else:
					files_by_type[ext] = import_dir / path_overrides[ext]

			elif ext not in ('prproj','xml','wav') and not files:
				raise OSError('Cannot find %s' % ext)

			elif ext == 'wav':
				files_by_type['wav'] = self._check_files_wav(files)

			elif ext == 'mov' and len(files) > 1:
				print("ERROR\nToo many mov files in %s.\n"
			          "Please specify `path_movie` when calling `Importer`.\n"
			          "For example `Importer(path_movie='my_snazzy.movie')\n"+('-'*80)) % import_dir
				raise Exception('Too many mov files in folder %s`' % import_dir)

			elif ext != 'prproj' and len(files) > 1:
				raise Exception('Too many %s files' % ext)

			elif files:
				files_by_type[ext] = files[-1]

			else:
				files_by_type[ext] = None

##		for ext, files in files_by_type.items():
##			##if ext in ('mov','mp4') and 'movie' in path_overrides:
##			##	continue
##			##if ext in ('wav','aiff') and 'audio' in path_overrides:
##			##	continue
##
####			if path_overrides.get(ext):
####				if '/' in path_overrides[ext] or '\\' in path_overrides[ext]:
####					files_by_type[ext] = path_overrides[ext]
####				else:
####					files_by_type[ext] = import_dir / path_overrides[ext]
##
##			if ext not in ('prproj','xml','wav') and not files:
##				raise OSError('Cannot find %s' % ext)
##
##			elif ext == 'wav' and 'audio' not in path_overrides:
##				files_by_type['wav'] = self._check_files_wav(files)
##
##			elif ext == 'mov' and len(files) > 1 and 'movie' not in path_overrides:
##				print("ERROR\nToo many mov files in %s.\n"
##			          "Please specify `path_movie` when calling `Importer`.\n"
##			          "For example `Importer(path_movie='my_snazzy.movie')\n"+('-'*80)) % import_dir
##				raise Exception('Too many mov files in folder %s`' % import_dir)
##
##			elif ext not in ('mov','mp4','prproj','wav') and len(files) > 1:
##				raise Exception('Too many %s files' % ext)
##
##			elif files:
##				files_by_type[ext] = files[-1]
##
##			else:
##				files_by_type[ext] = None

		del(files,ext,)
		return files_by_type

	# Too much magic
	##def _set_edit_version(self, paths, custom_edit_name, version, import_dir):
	##	"""Not totally sure what this is for, or if it's needed	"""
	##	if custom_edit_name:
	##		paths['edit_version'] = custom_edit_name
	##	elif isinstance(version, basestring):
	##		paths['edit_version'] = version
	##	elif isinstance(version, (int,long)):
	##		paths['edit_version'] = 'v%03d' % version
	##	else:
	##		edit_version = import_dir.split('_')[-1]
	##		if edit_version.startswith('v') \
	##		   and all([x.isdigit() for x in edit_version[1:]]):
	##			paths['edit_version'] = 'v{0:03d}'.format(int(edit_version[1:]))
	##		else:
	##			raise Exception('Folder name doesn\'t end with v00x')

	def serialize(self):
		data = {}
		for k,v in self.items():
			data[k] = str(v)
		return data

	def _check_files_wav(self, files):
		if len(files) > 1:
			# If this is a stop motion project, we may have multiple audio files
			wavs = [x for x in files if 'vomufx' in x.lower()]
			if len(wavs) == 1:
				return wavs[0]
			raise Exception('Too many wav files')
		return files[0]

	def print_(self):
		longest = max([len(k) for k in self.keys()]) + 2
		for k in sorted([k for k in self.keys() if not k.startswith('_')]):
			print(('{0:.<%i}{1}' % longest).format(k, self[k]))

