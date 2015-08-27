if __name__=='__main__':
	def slash(pr):
		if pr.path_root:
			pr.path_root = pr.path_root.replace('\\','/').capitalize()
			if pr.path_root.endswith('/'):
				pr.path_root = pr.path_root[:-1]
		if pr.path_movie:
			pr.path_movie = pr.path_movie.replace('\\','/')
		if pr.path_online:
			pr.path_online = pr.path_online.replace('\\','/')
		if pr.path_offline:
			pr.path_offline = pr.path_offline.replace('\\','/')

	def strip(pr):
		if not pr.path_root:
			return
		root = pr.path_root + '/'

		if pr.path_movie:
			pr.path_movie = pr.path_movie.replace(root, '')
		if pr.path_online:
			pr.path_online = pr.path_online.replace(root, '')
		if pr.path_offline:
			pr.path_offline = pr.path_offline.replace(root, '')

	from qshot.sql.model import Project

	for p in Project.find():
		slash(p)
		strip(p)
		if p.path_root.startswith('R:'):
			p.path_archive = p.path_root
		print 'ROOT:',p.path_root, '     MOVIE:',p.path_movie

	pr




##R:/commercial_1994-2003/
##R:/commercial_2003-10/
##R:/commercial_2010-12/
##R:/commercial_2010-15/
##R:/commercial_2012-13/
##R:/commercial_2014/
##R:/feature/
##R:\commercial_2003-10\