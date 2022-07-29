# -*- coding: utf-8-*-

from __future__ import print_function
from __future__ import division
import os, time
from UserList import UserList
from qshot.lib.qpath import Path
from qshot.lib.qpath import scandir
from qshot.lib.qpath.pathstr import splitnum
from qshot.lib.dicts import sdict
import qshot.config as CONFIG
import qshot.entities.version.scan_folders4 as scan
import qshot.lib.qpath.imseq as qpath_imseq
from qshot.qsix import unicode
from qshot.qsix import basestring
from qshot.qsix import map2

FILETYPES = ['jpg','jpeg','exr','png','tif','tiff','tga','dpx','iff'] # make this a global config




class ImSeq(sdict):
	def __init__(self, files, **swallow):
		if not files:
			return

		f = Path(files[0])
		file_first, file_last = Path(files[0]),Path(files[-1])


		#name = f.splitnum()[0].stem.replace('-jpegHD','').replace('-jpegNoCrop','')#splitstr('-beauty')[0], f.parent.stem)

		#try:
		cut_in, cut_out = int(file_first.splitnum()[1]), int(file_last.splitnum()[1])
##		except Exception as err:
##			cut_in, cut_out = None, None
##			prinxt 'Extracting frame numbers failed:\n%s\n%s - %s\n' \
##		          % (f, err.__class__.__name__, err)

		f = Path(files[0])
		name = f.splitnum('#')[0].name
		if name.endswith('.'):
			name = name[:-1]

		cut_duration = None
		if (cut_in is not None and cut_out is not None):
			cut_duration = cut_out-cut_in+1

		splitnum = file_first.splitnum()
		digits = len(splitnum[1])
		framenum = '%0' + str(digits) + 'd' # move this to actual splutnum method, or is itr there?
		path_template = '%s%s%s' % (splitnum[0], framenum, splitnum[2])

		self.__dict__.update({
	        '_files': map2(unicode, files),

	        'name': unicode(name),
	        'id': unicode(name),
	        'cut_in': cut_in,
	        'cut_out': cut_out,
	        'cut_duration': cut_duration,
	        'imseq_path': path_template,
		    'thumbnail': get_thumbnail(files)
	    })
		#self.thumbnail = get_thumbnail(self.cut_in, self.cut_out, files)

	def __deepcopy__(self, memo):
		from copy import deepcopy
		this = self.__class__(None)
		this.__dict__ = deepcopy(self.__dict__)
		return this

	def copy(self):
		cop = ImSeq(None)
		cop.__dict__.update(self.__dict__.copy())
		return cop

	@property
	def files(self):
		return map2(Path, self._files)



class ScanDir(UserList):

	def __init__(self, folders, imseq_class=ImSeq, filetypes=FILETYPES,
	             use_proxy=False, find_proxy=True, minimum_length=24, movies=False,
	             callback=None):

##		self.filetypes = filetypes or FILETYPES
##		self.movies = movies
##		if self.movies:
##			self.filetypes = self.filetypes[:] + ['mov','mp4', 'm4v', 'avi', 'mpg', 'mpeg']
##		self.use_proxy = use_proxy
##		self.find_proxy = find_proxy
##		self.minimum_length = minimum_length

		if isinstance(folders, basestring):
			folders = [folders]
		elif isinstance(folders, tuple):
			folders = list(folders,)
##		folders = map(Path, folders)
##
##		self.folders = folders
##		self.imseq_class = imseq_class
##		#if 'solan' in folders[0]:
##		#	self.minimum_length = 1
##		#else:
##
		self.imseqs = []
		self.errors = []
		self.versions = []

		for f in folders:
			for entry in scandir.walk(f):
				imseqs = qpath_imseq.extract_sequences(entry,
						                               minimum_length=6,
						                               get_size=False,
						                               get_date=False,
						                               exclude_filetypes=None)
				if imseqs:
					self.imseqs.extend(imseqs)
					version = scan.extract_filesystem_version(imseqs)
					if version:
						self._add_more_data_to_versions(version)
						self.versions.append(version)
						callback(version)

	def _add_more_data_to_versions(self, version):
		imseq_info = get_imseq_info(version.files2()[0])
		version.image_info = imseq_info[0]
		version.info = imseq_info[1]

		thumbnail = get_thumbnail(version.files2())

		try:
			version.thumbnail = {'thumbnail': {
		                            'path': thumbnail,
		                            'sizes': [(imseq_info[1]['width'],
		                                       imseq_info[1]['height'])]}}
		except:
			pass # fail 2015



def get_imseq_info(img):
	import qshot.lib.image as image
	try:
		info = image.identify(img, errors='return')
	except Exception as err:
		if "'ascii' codec" in str(err):
			return (u'<font color=red>ÆØÅ error</font>', {})
		else:
			return (u'<font color=red>Error: %s</font>'%str(err), {})

	if isinstance(info, basestring):
		return ('READ ERROR: '+info, {})
	return ('%(dimensions)s (%(aspect_str)s) %(filesize)s' % info, info)


def get_thumbnail(files):
	try:
		frame = files[int(len(files)//2)]
	except:
		frame = files[0]

	def get_proxy(f, ext): # NOT case sensitive!
		for x in ('.exr','.dpx','.tif','.tiff','.iff','.EXR','.DPX','.TIF','.TIFF','.IFF'):
			f = f.replace(x, ext)
		return unicode(f)

	if not any([frame.lower().endswith(x) for x in ('jpg','jpeg','png')]):
		for ext in ('.jpeg', '.png', '.jpg'):
			proxy = get_proxy(frame, ext)
			if os.path.exists(proxy):
				return unicode(proxy)
	return frame


class GetImSeqs(UserList):

	def __init__(self, folders, imseq_class=ImSeq, filetypes=FILETYPES,
	             use_proxy=False, find_proxy=True, minimum_length=24, movies=False):

		self.filetypes = filetypes or FILETYPES
		self.movies = movies
		if self.movies:
			self.filetypes = self.filetypes[:] + ['mov','mp4', 'm4v', 'avi', 'mpg', 'mpeg']
		self.use_proxy = use_proxy
		self.find_proxy = find_proxy
		self.minimum_length = minimum_length

		if isinstance(folders, basestring):
			folders = [folders]
		elif isinstance(folders, tuple):
			folders = list(folders,)
		folders = map2(Path, folders)

		self.folders = folders
		self.imseq_class = imseq_class
		#if 'solan' in folders[0]:
		#	self.minimum_length = 1
		#else:

		self.imseqs = []
		self.errors = []

	def __deepcopy__(self, memo):
		from copy import deepcopy
		return self.__class__(deepcopy(self.__dict__))

	def get(self):
		[q for q in self.scan()]
		return self.imseqs

	def _do_imseq(self, rootfolder, files):
		if len(files)>=self.minimum_length:
			try:
				imseq = self.imseq_class(files)
				self.imseqs.append(imseq)
				return imseq
			except:
				self.errors.append(rootfolder)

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

##	def _find_proxy(self, rootfolder, imseq):
##		frame = imseq.files[0]
##		if any([frame.lower().endswith(x) for x in ('.exr','.dpx','.tif','.tiff','.iff')]):
##			for ext in ('.jpeg', '.png', '.jpg'):
##				proxy_file = Path(frame).splitext()[0] + ext
##				if proxy_file.exists():
##					files = rootfolder.files('*'+ext, fast=True)
##					if files:
##						imseq = self._do_imseq(rootfolder, files)
##						return imseq
##		return imseq


	def extract_seqs_from_list(self, files):
		seqs = {}
		for f in files:
			name = splitnum(f)[0]
			name = os.path.basename(name)
			seqs.setdefault(name, [])
			seqs[name].append(f)
		return list(seqs.values())


	def scan(self):
		image_sequences = []
		for rootfolder in self.folders:
			if rootfolder.isfile():
				rootfolder = rootfolder.parent
			files = rootfolder.files(types=self.filetypes, fast=True)
			self.movies = True
			if self.movies:
				for f in files:
					if any([f.lower().endswith(x)
					        for x in ['mov','mp4', 'm4v', 'avi', 'mpg', 'mpeg']]):
						yield f

			seqs_in_same_dir = self.extract_seqs_from_list(files)
			for seqfiles in seqs_in_same_dir:
				imseq = self._do_imseq(rootfolder, seqfiles)
				proxy = None
				if imseq:
					if self.use_proxy:
						proxy = self._find_proxy(rootfolder, imseq)
					if proxy:
						print('a1:',rootfolder)
						yield proxy
					else:
						print('a2:',rootfolder)
						yield imseq

					if self.find_proxy:
						proxy = self._find_proxy(rootfolder, imseq)
						if proxy:
							print('a3:',rootfolder)
							yield proxy

			# and again (filthy code)
			for subdir, files in self.walkdirs([rootfolder]):

				if self.movies:
					for f in files:
						if any([f.lower().endswith(x)
							    for x in ['mov','mp4', 'm4v', 'avi', 'mpg', 'mpeg']]):
							yield f

				seqs_in_same_dir = self.extract_seqs_from_list(files)
				for seqfiles in seqs_in_same_dir:
					imseq = self._do_imseq(subdir, seqfiles)
					proxy = None
					if imseq:
						if self.use_proxy:
							proxy = self._find_proxy(subdir, imseq)
						if proxy:
							print('b1:',subdir)
							yield proxy
						else:
							print('b2:',subdir)
							yield imseq

						if self.find_proxy:
							proxy = self._find_proxy(subdir, imseq)
							if proxy:
								print('b3:',subdir)
								yield proxy


	def scan_folder(self, rootfolder, files):
		#files = files or
		imseq = self._do_imseq(rootfolder, files)
		proxy = None
		if imseq:
			if self.use_proxy:
				proxy = self._find_proxy(rootfolder, imseq)
			if proxy:
				print('1:',rootfolder)
				yield proxy
			else:
				print('2:',rootfolder)
				yield imseq

			if self.find_proxy:
				proxy = self._find_proxy(rootfolder, imseq)
				if proxy:
					print('3:',rootfolder)
					yield proxy


	def walkdirs(self, folders):
		for folder in folders:
			files = None
			current_dir = folder
			for subfolder in Path(folder).walk(guess=True, fast=False, files=False):
				#prinxt subfolder
				files = subfolder.files(types=self.filetypes, fast=True)
				#prinxt subfolder.files(fast=True)

				if len(files)>=self.minimum_length:
					yield subfolder, files
				elif self.movies:
					movies = []
					for f in files:
						if any([f.lower().endswith(x)
						        for x in ['mov','mp4', 'm4v', 'avi', 'mpg', 'mpeg']]):
							movies.append(f)
					if movies:
						yield subfolder, movies


					#filetypes = set([os.path.splitext(f)[1] for f in files])


if __name__=='__main__':

	start = r'C:\qvisten\N\pelle2\footage\q002.0\shots'
	walker = GetImSeqs(start)
	for f in walker.scan():
		print(f.name, f.cut_in, f.cut_out, f.thumbnail)
	1
