

##prinxt get_code_from_filepath('pelle2', 'render', 'q002.0_s004.0',
##                             'N:/render/2012-05-14/q002.0_s004.0-beauty.1707.png')
##prinxt get_code_from_filepath('', '', '',
##            'N:/solan/dailies/2013-02-12/fx/snow_turbulence_v004_dof-beauty.0692.png')
##prinxt get_code_from_filepath('', '', '',
##            'J:/N/ftp/solan/dailies/2013-02-22/preview/slede_snow_comptest_v1.0043.png')
##get_code_from_filepath



#pelle2 code hack
# code = metadata['shotname'] + '_render-' + Path(imseqs[0].files[0]).parent.name


##class Walk(UserList):
##
##	def __init__(self, folders, imseq_class=Imseq, filetypes=FILETYPES):
##		self.filetypes = filetypes
##		if isinstance(folders, basestring):
##			folders = [folders]
##		elif isinstance(folders, tuple):
##			folders = list(folders,)
##		folders = map(Path, folders)
##
##		self.folders = folders
##		self.imseq_class = imseq_class
##		if 'solan' in folders[0]:
##			self.minimum_size = 1
##		else:
##			self.minimum_size = 5
##
##		self.imseqs = []
##		self.all_files = []
##
##
##	def all(self):
##		[q for q in self]
##		return self.imseqs
##
##
##	def __iter__(self):
##		image_sequences = []
##		for rootfolder in self.folders:
##			files = rootfolder.files()
##			for seq in extract_sequences(files):
##				imseq = self.imseq_class(seq)
##				self.imseqs.append(imseq)
##				yield imseq
##
##			rootfolder = rootfolder,
##
##			for parentdir, files in self.walkdirs(rootfolder):
##				for seq in find_sequences(files):
##					imseq = self.imseq_class(seq)
##					self.imseqs.append(imseq)
##					yield imseq
##
##
##	def __deepcopy__(self, memo):
##		from copy import deepcopy
##		return self.__class__(deepcopy(self.__dict__))
##
##
##	def walkdirs(self, folders):
##		for folder in folders:
##			files = None
##			current_dir = folder
##			for subfolder in folder.walk(guess=True, fast=True, files=False):
##				files = Path(subfolder).files()
##				self.all_files.extend(files)
##				imagefiles = [f for f in files if f.split('.')[-1] in self.filetypes]
##				if len(imagefiles)>=self.minimum_size:
##					yield subfolder, imagefiles

Imseq







qpatyh.imseq:
	def _find_proxy(self, rootfolder, imseq):
		frame = imseq.files[0]
		if any([frame.lower().endswith(x) for x in ('.exr','.dpx','.tif','.tiff','.iff')]):
			for ext in ('.jpeg', '.png', '.jpg'):
				proxy_file = Path(frame).splitext()[0] + ext
				if proxy_file.exists():
					files = rootfolder.files('*'+ext, fast=True)
					if files:
						imseq = self._do_imseq(rootfolder, files)
						return imseq


def get_thumbnail(files):
	try:
		frame = files[int(len(files)/2)]
	except:
		frame = files[0]

	def get_proxy(f, ext): # NOT case sensitive!
		for x in ('.exr','.dpx','.tif','.tiff','.iff','.EXR','.DPX','.TIF','.TIFF','.IFF'):
			f = f.replace(x, ext)
		return f

	if not any([frame.lower().endswith(x) for x in ('jpg','jpeg','png')]):
		for ext in ('.jpeg', '.png', '.jpg'):
			proxy = get_proxy(frame, ext)
			if os.path.exists(proxy):
				return proxy
	return frame


	def _files_by_ext(self):
		self.files_by_ext = {}
		for f in self.files:
			ext = str(f.ext)[1:]
			self.files_by_ext.setdefault(ext, [])
			self.files_by_ext[ext].append(f)


	def _assert_equal_length(self):
		lengths_by_type = dict((x, len(self._files_by_ext[x])) for x in self.files_by_ext.keys())
		#if 'dpx' in lengths_by_type and 'exr' in lengths_by_type:
		#	del(lengths_by_type['exr'])
		first = lengths_by_type.values()[0]
		self.equal_lengths = all([(l==first) for l in lengths_by_type.values()])
		if not self.equal_lengths:
			lengths = []
			for ext, imq in self.files_by_ext.items():
				lengths.append('%s: %s' % (ext, len(imq)))
			self.errors.append(('fullres/proxy have different lengths: ' + \
			                    ', '.join(lengths)))


	def _assert_equal_range(self):
		lengths_by_type = dict((x, len(self.files_by_ext[x])) for x in self.files_by_ext.keys())
		#if 'dpx' in lengths_by_type and 'exr' in lengths_by_type:
		#	del(lengths_by_type['exr'])
		first = lengths_by_type.values()[0]
		self.equal_lengths = all([(l==first) for l in lengths_by_type.values()])
		if not self.equal_lengths:
			lengths = []
			for ext, imq in self.files_by_ext.items():
				lengths.append('%s: %s' % (ext, len(imq)))
			self.errors.append(('fullres/proxy have different lengths: ' + \
			                    ', '.join(lengths)))


	def get_passes(self):
		for f in self.files:
			chunks = f.split('.')
			if chunks[-1]=='png' and all([x.isdigit() for x in chunks[-3]]): # name.num.ext
				asset = chunks[-2]
				self.id_passes.setdefault(asset, [])
				self.id_passes[asset].append(f)
			else:
				passname = chunks[-3].split('-')[-1]
				self.passes.setdefault(passname, {})
				self.passes[passname].setdefault(chunks[-1], [])
				self.passes[passname][chunks[-1]].append(f)


	def _get_framerange(self):
		try:
			if self.passes:
				first_imseq = self.passes.values()[0].values()[0]
			else:
				first_imseq = self.files

			cut_in  = int(Path(first_imseq[0]).splitnum()[1])
			cut_out = int(Path(first_imseq[-1]).splitnum()[1])
			length = cut_out - cut_in + 1
			return cut_in, cut_out, length
		except:
			return None, None, None

	# TODO: PAth BUG WITH IP IN PATH
	def __getattr__(self, k):
		return vars(self)[k]
	__getitem__ = __getattr__

	def __setitem__(self, k, v):
		if k not in vars(self):
			raise KeyError(k)
		vars(self)[k] = v

	def update(self, data):
		for k, v in data.items():
			self.__setitem__(k,v)

	@property
	def info(self):
		return vars(self)

	# path methods that normally return self.__class__
