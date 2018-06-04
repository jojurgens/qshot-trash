import qshot
from qshot import sdict, Path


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
	""" par example: ::

	  {'audio': '',
	  'audio_output': 'N:/knerten4/footage/000_movie/audio/SHOTNAME_v001.wav',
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
	  'xml': u'N:/knerten4/editorial/qshot_import/q000.0_movie/KNERTEN_09_20161027_TC_spor1.xml'}
	"""
	_repr_html_ = qshot._ipython.import_animatic__ImportSequence

	def __init__(self, project, seqname, import_dir,
		         custom_edit_name = False,
		         path_overrides = None,
		         version = 1,
		         **swallow):
		if custom_edit_name and version:
			raise qshot.ArgumentError('Cannot pass both `custom_edit_name` and `version`')
		self.path_overrides = path_overrides = (path_overrides or {})
		self.version = version

		self._args = locals().copy()
		del(self._args['self'], self._args['app'], self._args['swallow'])

		import_dir = Path(import_dir).fslash
		if '{' in import_dir:
			import_dir = import_dir.format(**self._args)
		#elif not import_dir.parent.endswith('editorial/qshot_import'):
		#	raise Exception('import_dir is not located in editorial/qshot_import')
		paths = {
		    'root':        PROJECT_ROOT_HACKBANG.get(project['code'],
		                                             'N:/%s' % project['code']),\
		    'projectname': project['code'],
		    'seqname':     seqname,
		    'import_dir':  ''
		}
		if import_dir:
			files_by_type = self.find_files(import_dir, path_overrides)
			paths.update({
			    'import_dir':  import_dir.str,
			    'edl':         files_by_type['edl'].str,
			    'movie':       files_by_type['mov'].str,
			    'premiere':    (files_by_type['prproj'].str
			                    if files_by_type.get('premiere') else '')})

			for ext in ('xml','wav'):
				if files_by_type[ext]:
					paths.update({ext: files_by_type[ext].str,
						          'date_'+ext: files_by_type[ext].modified().datetime})
				else:
					paths.update({ext: '', 'date_'+ext: None})
		else:
			paths.update(path_overrides)

		paths['audio'] = paths['wav']
		for k in ('movie','edl'):
			if paths[k]:
				paths[k+'_date'] = Path(paths[k]).modified().datetime
			else:
				paths[k+'_date'] = ''

		# Not totally sure what this is for, or if it's needed
		self._set_edit_version(paths, custom_edit_name, version, import_dir)

		paths['seq_dir']    = '{root}/editorial/sequences/{seqname}'.format(**paths)

		# audio_output path for stop motion projects is completely different and will be set elsewhere
		paths['audio_output']  = '{root}/footage/{seqname}/audio/SHOTNAME_{edit_version}.wav'.format(**paths)
		paths['shot_output']   = '{seq_dir}/animatic/SHOTNAME_{edit_version}.mov'.format(**paths)

		self.__dict__.update(paths)

	def find_files(self, import_dir, path_overrides):
		files_by_type = import_dir.files()
		files_by_type = {'edl':[], 'xml':[], 'mov':[], 'mp4':[], 'wav':[], 'prproj':[]}
		for f in Path(import_dir).files():
			ext = f.ext2
			if ext in files_by_type:
				files_by_type[ext].append(f)

		if files_by_type['mp4'] and not files_by_type['mov']:
			files_by_type['mov'] = files_by_type.pop('mp4')
		else:
			files_by_type.pop('mp4')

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
