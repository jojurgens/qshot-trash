

def LOG(text):
	print text

"""
def sql_connect():
	db = MySQLdb.connect(host = qsconfig.mysql_hostname,
	                     port = qsconfig.mysql_port,
	                     user = qsconfig.mysql_user,
	                     passwd = qsconfig.mysql_password,
	                     cursorclass = MySQLdb.cursors.DictCursor,
	                     db='files')
	return db.cursor()
cursor = sql_connect()

def sql_files(table, shotname, sort_by_folder=True):
	query = ('SELECT dirs, name, ext, modified, bytes '
	         'FROM %s WHERE dirs LIKE "%%%s%%output%%"' % (table, shotname))
	cursor.execute(query)
	files = cursor.fetchall()
	share = qsconfig.env.getenv('feature')
	if sort_by_folder:
		dirs = {}
		for f in files:
			f['root'] = 'pelle2'
			parent = os.path.join(share, f['root'], f['dirs']).replace('\\','/')
			dirs.setdefault(parent, [])
			dirs[parent].append(f)
		return dirs
	return files
"""





class FileSystemVersion(object):

##		if not self.missing:
##			# Get modified date on first frame only
##			# No, on first AND last; use which ever is newer
##			self.get_date()
##
##			if self.metadata.get('step') in ('light', 'render'):
##				self.get_passes()
##
##			self.missing_frames, self.missing_frameranges \
##			    = find_missing_frames(self.files,
##			                          self.metadata.get('cut_in'),
##			                          self.metadata.get('cut_out'))
##
##			if self.missing_frames:
##				self.errors.append('Missing frames: %s' % self.missing_frameranges)
##
##			self._files_by_ext()
##			self._assert_equal_length()
##
##			framenums = map(int, [f.splitnum()[1] for f in self.files])
##			framenums = sorted(set(framenums))
##			self.source_in = framenums[0]
##			self.source_out = framenums[-1]
##			self.length = self.source_out - self.source_in + 1
##
##		self.summary = get_version_summary(self)
##		self.summary_basic = self.summary
##
##		if self.missing:
##			self.status = 'missing'
##		if self.missing_frames:
##			self.status = 'incomplete'



# QSHOT
##		# base path is folder path starting at project level
##		# for example x:/commercials/myProject/... > myProject/...

##		self.path_full = path
##		self.path_root = ''
##		for r in PROJECT_ROOTS:
##			if path.startswith(r+'/'):
##				path = path.replace(r+'/','').replace(r+'\\','')
##				self.path_root = r
##		self.path_base = path
##
##		# ----------------------------------------------------------------------

##		if self.missing is None:
##			self.missing = not self.exists()


##
##		# refactoring
##		#self.current = self.__dict__.get('latest')

	#@
	#def imseqs(self)


##	def get_date(self):
##		dates = {}
##		imseqs = self._proxy + self._fullres
##		for passes in self.render_passes.values():
##			imseqs.extend(passes)
##		imseqs.extend(self.id_passes)
##
##		dates = imseqs[0].dates
##		for imseq in imseqs[1:]:
##			for k in



def save_versions(versions_on_disk, db_versions):

##		# db viewables linked to current db version, keyed by relative paths
##		if db_version:
##			db_viewables = dict(((e.type, e.path_relative),e) for e in db_version.media)
##		else:
##			db_viewables = {}
	MEDIAS = []
		for type, imseqs in (('proxy', v._proxy),('fullres', v._fullres)):

			for imseq in imseqs:
##				# relative path; ie project/seq/shot/render.%04d.jpg
##				# todo: consider jpg jpeg same?
##				relative = imseq.path.replace('C:/qvisten/N/','')\
##				    .replace('C:/qvisten/P/','')\
##				    .replace('N:/','').replace('N:/','')
##
##				args = {}
##				if (type, relative) in db_medias:
##					key = (type, relative)
##					# media already saved to db. Update values that have changed
##					for k in ('length','missing','missing_frames','start','end','filetype'):
##						setval(k, imseq, db_medias[key])
##						medias.append(db_medias[key])
##				else:
##					# new media to add to version

##			imseq = v._fullres or v._proxy
##
##			if imseq:
##				version_args['source_in'] = imseq[0].start
##				version_args['source_out']= imseq[0].end
##				version_args['length']= imseq[0].length
##				version_args['modified']= imseq[0].modified.datetime
	##				#version_args['padding']= imseq[0].padding




			#if v.id_passes:

			#try:
			#versshots      = [v._SHOT_OBJ],
			#project    = v._SHOT_OBJ.project
			#except:
			#	pass


##def add_fileinfo():
##	from qshot.sql.model import Version
##	versions = Version.find(Version.project_id==324)
##	for v in versions:
##		for m in v.media:
##			# todo: splitnum, split %o4d correctly
##			#p = Path(m.path_absolute).splitnum('*',join=True)
##			p = m.path_absolute
##			folder, filename = os.path.dirname(p), os.path.basename(p)
##			filename = filename.replace('%04d','*')
##			#files_match = pathstr.splitnum(filename, '*',join=True)
##			prinxt filename
##			#files = folder.files(filename.splitnum('*',join=True)
##
###add_fileinfo()