from __future__ import print_function

from qshot import api, Path
from qshot.lib.qpath.fastwalk import fastwalk
from qshot.lib.qpath.imseq_fast import extract_sequences
from qshot.lib.qpath._scandir.scandir import scandir
from datetime import datetime, timedelta
fromtimestamp = datetime.fromtimestamp
from qshot.sql.model import Version
import qshot.projectpaths.version_path as vp
from qshot.projectpaths.fix_paths import join_projectdir

import qshot.sql.events
qshot.sql.events.NO_EVENTS2 = True

SET_DATES = False

def mini_query(step):
	versions = Version.find(Version.projectname=='kardemommeby',
							Version.step.in_(step))
	return versions


def round_seconds(obj):
	if obj.microsecond >= 500000:
		obj += timedelta(seconds=1)
	return obj.replace(microsecond=0)

def get_files(path):
	return [f for f in scandir(path)
			if f.path.split('.')[-1] in ('jpg','jpeg','png','exr')]

def remove_deleted_movies(versions, commit=True):
	changes = 0
	for v in versions:
		if v.path_movie:
			movie   = join_projectdir(v.project.path_root, v.path_movie)
			if movie and not movie.exists():
				print('Movie gone: %s' % movie.bslash)
				v.movie_date = None
				v.movie_path = None
				v.movie_outdated = None
				changes += 1
	if commit and changes:
		v.commit()


def add_tag(v, text, extra='', print_=True):
	tags = [x for x in v.tagstr.split('#') if x.strip()]
	tags.append(text)
	tagstr = '#'.join(sorted(set(tags)))
	if v.tagstr != tagstr:
		if print_:
			print(v.code + ' ' + text + '  -  ' + extra)
		v.tagstr = tagstr

def set_has_what(versions):
	for v in versions:
		if v.path_base:
			if v.path_base.endswith('mov'):
				if 'maya' in v.path_base:
					add_tag(v, 'mayamovOnPath', v.path_base)
				else:
					add_tag(v, 'mov_what', v.code, v.path_base)
			elif v.path_base.endswith('%s'):
				add_tag(v, 'imseq', v.code, v.path_base)
				v.has_proxy = True
			else:
				v
		else:
			if v.path_movie:
				if 'maya' in v.path_movie:
					add_tag(v, 'mayamov', v.code)
				elif 'dnxhd' in v.path_movie:
					add_tag(v, 'dnxhdOnly', v.code)
				elif 'movies' in v.path_movie:
					add_tag(v, 'movie', extra=v.path_movie)
				else:
					add_tag(v, 'someMovie', v.code)

	v.commit()



def set_proxy_date(versions):
	for v in versions:
		tags = v.tagstr.split('#')
		if not v.path_base:
			#if v.path_movie and v._filetypes=='mov':
			#	# this is just am mov version, its fine
			#	v
			continue
		elif v.path_base.endswith('.mov'):
			#add_tag(v, 'path_is_mov', v.code)
			continue

		elif v.path_base and v._filetypes=='mov':
			print('path base is mov 2')

		proxy = join_projectdir(v.project.path_root, v.path_base)
		renderdir = proxy.parent

		if not renderdir.exists():
			print('Missing: %s' % renderdir)
			add_tag(v, 'renderdir_missing')
		else:
			files = get_files(renderdir)
			if not files:
				print('No imseq: %s - %s' % (v.code, renderdir))
				add_tag(v, t.no_imseq)
				continue

			if any([f.path.lower().endswith('mov') for f in files]):
				print('is mov: %s' % files[0])

			dates = [fromtimestamp(f.stat()[8]) for f in files]
			mindate = min(dates)
			maxdate = max(dates)
			if maxdate > v.newest:
				print('\nimseq newer than saved date - %s\n\tvers: %s\n\tdisk: %s'
					  % (files[0], v.newest, maxdate))
				add_tag(v, t.IMSEQ_NEWER, print_=False)
			#	if SET_DATES:
			#		v.comment = 'Old date: %s' % v.newest.strftime('%Y-%m-%d %H.%M.%S')
			#		v.newest = maxdate
			v.date_proxy = maxdate
 	v.commit()



class t:
	PATH_BASE_EMPTY = 'path base empty'
	RENDERDIR_MISSING = 'renderdir missing'
	no_imseq = 'no_imseq'
	IMSEQ_DATE_OLD = 'imseq date old'
	IMSEQ_NEWER   = 'imseq newer'
	IMSEQ_OLDER   = 'imseq older'
	MOVIE_MISSING = 'movie missing'

def check_movs(versions):
	for v in versions:
		if not v.path_movie:
			continue
		# any movs
		movie   = join_projectdir(v.project.path_root, v.path_movie)
		if not movie.exists():
			add_tag(v, t.MOVIE_MISSING)

	changes = 0
	for v in versions:
		if not v.path_movie:
			continue
		#if 'dnxhd' in v.path_movie:
		#	add_tag(v, 'dnxhd')
		#elif '/maya/' in Path(v.path_movie).fslash:
		#	add_tag(v, 'mayamov')
		#if not v.path_movie and v.movie_date:
		#	add_tag(v, 'no path but date')
		#	if SET_DATES:
		#		v.movie_date = None
		#		v.movie_outdated = None
		#else:
		mov = join_projectdir(v.project.path_root, v.path_movie)
		movdate = round_seconds(mov.modified().datetime)
		version_movdate = round_seconds(v.movie_date) if v.movie_date else None
		if 'dnxhd' in v.path_movie:
			v.date_dnxhd = movdate
			changes += 1
		else:
			if version_movdate is None:
				print('No date on mov: %s' % v.path_movie)
				if SET_DATES:
					v.movie_date = movdate
				changes += 1
			elif v.movie_date < movdate:
				print('\nmov mismatch date - %s\n\tvrs: %s\n\tmov: %s' % (movie, v.movie_date, movdate))
				add_tag(v, 'mov date old')
				if SET_DATES:
					v.comment = 'Old mov date: %s' % movdate.strftime('%Y-%m-%d %H.%M.%S')
					v.movie_date = movdate
			elif v.movie_date > movdate:
				print('\nmov mismatch date - %s\n\tvrs: %s\n\tmov: %s' % (movie, v.movie_date, movdate))
				add_tag(v, 'mov date too new')
				if SET_DATES:
					v.movie_date = movdate
				changes += 1
	if changes:
		v.commit()

def cleanup_filetypes(versions):
	import qshot.sql.events
	qshot.sql.events.NO_EVENTS2 = True
	for v in versions:
		v.filetypes = v.filetypes
	v.commit()
	qshot.sql.events.NO_EVENTS2 = False


def hes_query():
	from qshot.sql.model import Version
	versions = Version.find(Version.projectname=='heltsuper',
							Version.step.in_(['layout', 'block', 'anim']))
	return versions

def kmb_query():
	from qshot.sql.model import Version
	versions = Version.find(Version.projectname=='kardemommeby',
							Version.step.in_(['previz', 'block', 'anim']))
	return versions

if __name__=='__main__':
	versions = kmb_query()
	#versions = hes_query()
	#set_has_what(versions)
	#set_proxy_date(versions)
	##versions = mini_query(['previz', 'layout', 'block', 'anim'])
	#remove_deleted_movies(versions)
	check_movs(versions)
	##check_imseqs(versions)