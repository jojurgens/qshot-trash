#!/usr/bin/python
# -*- coding: utf-8-*-

import os, time
import datetime as dt
import MySQLdb
from qpath import Path
import qlib.helpers as h
import database_config as qsconfig


'''
Examples: ::

	/* select all items where complete path contains pombar or pombär*/
	SELECT * FROM files WHERE fullpath LIKE '%pombar%' OR fullpath LIKE '%pombär%'

	/* select all items where complete path contains pombar or pombär AND file is maya*/
	SELECT * FROM files WHERE (fullpath LIKE '%pombar%' OR fullpath LIKE '%pombär%') AND (ext='ma' OR ext='mb') ORDER BY fullpath

	/* count number of results*/
	SELECT COUNT(filename) FROM files WHERE fullpath LIKE '%pombar%' OR fullpath LIKE '%pombär%'

	/* select all maya files, group by root folder (ie shows all project folders that contain maya files and the first maya file found)*/
	SELECT * FROM files WHERE (ext='ma' OR ext='mb') GROUP BY root ORDER BY root
'''

"""

CREATE TABLE `files` (
  `id` INT(8) NOT NULL AUTO_INCREMENT,
  `drive` VARCHAR(64) DEFAULT NULL,
  `rootdir` VARCHAR(128) DEFAULT NULL,
  `subdirs` VARCHAR(256) DEFAULT NULL,
  `filename` VARCHAR(256) DEFAULT NULL,
  `ext` VARCHAR(10) DEFAULT NULL,
  `created` DATETIME DEFAULT NULL,
  `modified` DATETIME DEFAULT NULL,
  `logged` DATETIME DEFAULT NULL,
  `size_str` VARCHAR(32) DEFAULT NULL,
  `size` DOUBLE DEFAULT NULL,
  PRIMARY KEY  (`id`)
) ENGINE=MYISAM  DEFAULT CHARSET=latin1;
"""

def scan(pth):

	def chop(f):
		if '\\' in f:
			f = f.slash()
		if f[0]=='/':
			f = f[1:]
		pieces = f.split('/')
		return Path(pieces[0]), Path(*pieces[1:]).slash()

	files = []
	for f in Path(pth).walk():
		values = _do_file(f)
		if values is False:
			continue
		#except:
		#	prinxt 'FAIL', f
		yield values

def _do_file(f):
	# todo: cleanup Path.split slash policy
	#f = f.replace('D:/feature', '
	#ff = f.replace('D:/feature', 'N:')
	ff = f.replace('D:/feature/solan_askim_backup/grExports/vfx', 'grExports')
	_drive, _path = ff.splitroot()
	_drive = str(_drive).replace('/','')
	_root, _path = _path.splitroot()
	_root = unicode(_root).replace('/','')
	#_path = unicode(_path)

	if '$Recycle.Bin' in _root:
		return False

	if f.isdir():
		return False

	dirs, file = _path.splitpath()
	file, ext = Path(file).splitext()
	ext = ext[1:]
	#else:
	#	dirs, file, ext = None, None, None

	if _drive.startswith('\\\\'):
		dirs = unicode(dirs).replace('/','\\')

	values = {
	        'drive': _drive,
	        'root': _root,
	        'dirs': dirs,
	        'name': file,
	        'ext': ext,
	        'logged': str(dt.datetime.now())
	      }
	#prinxt _root, dirs, file
	#prinxt f
	info = True

	if info:
		try:
			bytes = os.path.getsize(f)
			values.update({
					'created': f.created().str,
					'modified': f.modified().str,
					'bytes': bytes,
					#'kb': int(bytes / float(2**20 / 2**10)),
					'size': size_str(bytes),
			})
		except Exception as err:
			print err
			values.update(dict((k,None) for k in ('created','modified',
			                                      'bytes','kb','size')))
	return values

def size_str(size=None):
	'''Returns file size formatted as ``14kb``, ``2mb``, etc.'''
	suffixes = [("bytes",2**10), ("kb",2**20), ("mb",2**30), ("gb",2**40), ("tb",2**50)]
	for suf, lim in suffixes:
		if size > lim:
			continue
		else:
			return '%s %s' % (round(size/float(lim/2**10),2), suf)

def main(pth, table):
	import time
	tm = time.time()
	db = sql_connect()

	i = 0
	files = []
	TM = tm = time.time()
	count = 0

	for f in scan(pth):
		files.append(f)
		if i == 1000:
			print 'commit'
			sql(table, files, db.cursor())
			i = 0
			count += 1000
			files = []

			print '%i files: %i/%i seconds' % (count, time.time()-tm, time.time()-TM)
			tm = time.time()
			1

		i += 1
	sql(table, files, db.cursor())

def sql_connect():
	db = MySQLdb.connect(host = qsconfig.mysql_hostname,
	                     port = qsconfig.mysql_port,
	                     user = qsconfig.mysql_user,
	                     passwd = qsconfig.mysql_password,
	                     db='files')
	return db


def sql(table, files, cursor):
	TM = time.time()
	#MySQL = SQL(autoCommit=False, autoClose=False)

	def cleanValues(vals):
		valString = []
		for i, val in enumerate(vals):
			if val is None:
				vals[i] = 'NULL'
			elif isinstance(val, int) or isinstance(val, float) or isinstance(val, long):
				vals[i] = u'%s' % val #unicode(val).replace('\\', '\\\\')
			elif isinstance(val, basestring):
				vals[i] = u'"%s"' % val.replace('\\', '\\\\').replace('"', '"')
		return vals

	keys = ', '.join(['`%s`' % k for k in files[0].keys()])


	statement = ['INSERT INTO %s (%s) VALUES ' % (table, keys)]#, values)
	for f in files:
		#f['full_path'] = f['full_path']#.replace('/','\\')
		#f['logged'] = '2010-09-01 00:00:00'
		values = ', '.join(cleanValues(f.values()))
		statement.append('(%s), '%values)

		##exMany.append(values)
	statement_str = ' '.join(statement)[:-2]
	# C:\Program Files\BitNami ownCloud Stack\apps\owncloud\data\root\files
	try:
		cursor.execute(statement_str)
	except UnicodeEncodeError as err:
		print UnicodeEncodeError, err
		for f in files:
			#f['full_path'] = f['full_path']#.replace('/','\\')
			#f['logged'] = '2010-09-01 00:00:00'
			values = ', '.join(cleanValues(f.values()))
			statement_str = u'INSERT INTO files (%s) VALUES (%s)' % (keys, values)
			try:
				cursor.execute(statement_str)
			except:
				print 'UNICODE ERROR:'
				#statement
				for x in statement_str:
					try:
						print x,
					except:
						print '#',
				print

	#cursor.commit()

		#MySQL.query('INSERT INTO files (%s) VALUES (%s)' % (keys, values))
##		##queries.append('INSERT INTO files (%s) VALUES (%s)' % (keys, values))
##		i += 1
##		if i==2000:
##			prinxt str('%s\n'+\
##			          '      Submit batch %s of %s (%s of %s files)\n'+\
##			          '      %s (total: %s/%s)')\
##			      % (dump.split('/')[-1].split(".")[0], y, totalBatches, u, len(files),
##			         sec(time.time()-tm), sec(time.time()-TM), sec(time.time()-totalTime))
##			##MySQL.executemany('INSERT INTO files (%s)'% keys +' VALUES (%'+'s)' , exMany)
##			##MySQL.query(';\n'.join(queries))
##			MySQL.commit()
##
##			##queries = []
##			i=0
##			y+=1
##			tm = time.time()
##		u+=1
##
##	MySQL.commit()
##	MySQL.close()
## ERROR !!! print Path(r'C:\__SYNC\dumps').files()

if __name__=='__main__':
	#main(r'c:/Program Files/BitNami ownCloud Stack/apps/owncloud/data/root/files')
	#main(r'D:/feature/solan/footage', 'solan_footage')
	main(r'D:/feature/solan_askim_backup/grExports/vfx/solan/footage', 'solan_footage')

	# pelle2_footage
	# pelle2
	# solan
	# solan_footage
	# knerten
	# feature
	# commercial
	# qarchive, nas

##	main(r'P:/')
##	main(r'\\192.168.110.160\nas-backup')
##	main(r'\\RENDERMANAGER\Framestore\completedProjects')
##	main(r'X:\frames\solan_askim_backup')
