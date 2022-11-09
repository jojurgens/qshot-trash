from __future__ import print_function
import qshot.sql.model as m
import qshot.sql.events as events
events.NO_EVENTS = True
from qshot.gui.thumbnail.thumbnail import get_dimensions, copy_source_image
import datetime as dt
from qshot import Path
from qshot.core import extract_thumbnail
from qshot.qt import QtGui
app = QtGui.QApplication([])
from pprint import pformat

entities   = m.Asset.find(m.Asset._thumbnail != None)
entity_type = 'Asset'
COPY = True
import qshot.sql.events
qshot.sql.events.NO_EVENTS = True
import datetime

MISSING_SOURCE = []

CLEANUP_SOURCE_PATH = False
CLEANUP_EMPTY_SOURCEFOLDERS = False


# Shot
{'created_at': dt.datetime(2013, 10, 23, 12, 29, 51, 838000),
 'ext': u'png',
 'filmstrip_frames': 16,
 'filmstrip_gapsize': 20L,
 'filmstrip_path': u'S:/pipeline/qshot_storage/thumbnails/Version/8718//q004.0_s001.0_filmstrip_%i.jpg',
 'filmstrip_sizes': '320',
 'shot_id': 16995L,
 'source': Path(u'P:/kongsberg/footage/q004.0/q004.0_s001.0/output_comp/v02/q004.0_s001.0_v02.%04d.%s'),
 'source_in': 1L,
 'source_out': 309L,
 'step': 'comp',
 'thumbnail_path': u'S:/pipeline/qshot_storage/thumbnails/Version/8718//q004.0_s001.0_thumbnail_%i.jpg',
 'thumbnail_sizes': '64,128,240,320,512,720',
 'thumbnail_sourceframe': 161,
 'time_convert': 9.8960000000000008,
 'version_id': 16995L}

def cleanup_thumbnail_source_path(table):
	entities   = table.find(table._thumbnail != None)
	changed = False
	STUPID = []
	ORIGIN = [[], []]
	PATH = [[], []]
	for ent in entities:
		thumbnail = extract_thumbnail(ent)
		for k, v in thumbnail.items():
			if isinstance(v, Path):
				changed = True
				STUPID.append((k,v,thumbnail))
				thumbnail[k] = v.str
			if isinstance(v, datetime.datetime):
				changed = True
				STUPID.append((k,v,thumbnail))
				thumbnail[k] = str(v).split('.')[-1]

		if 'thumbnail_source_origin' in thumbnail:
			changed = True
			ORIGIN[0].append(thumbnail)
			thumbnail['thumbnail_origin'] = thumbnail.pop('thumbnail_source_origin')
		else:
			ORIGIN[1].append(thumbnail)

		if 'thumbnail_source_path' in thumbnail:
			changed = True
			PATH[0].append(thumbnail)
			thumbnail['thumbnail_source'] = thumbnail.pop('thumbnail_source_path')
		else:
			PATH[1].append(thumbnail)
		ent._thumbnail = str(thumbnail)
	if changed:
		table.commit()

if CLEANUP_SOURCE_PATH:
	cleanup_thumbnail_source_path(m.Asset)
	cleanup_thumbnail_source_path(m.Project)
	cleanup_thumbnail_source_path(m.Shot)
	cleanup_thumbnail_source_path(m.Version)
	cleanup_thumbnail_source_path(m.Task)
	cleanup_thumbnail_source_path(m.User)

##ASS= m.Asset.find(m.Asset.projectname=='rulletrappen', m.Asset._thumbnail!=None)
##SHT= m.Shot.find(m.Shot.projectname=='rulletrappen', m.Shot._thumbnail!=None)
##TSK= m.Task.find(m.Task.projectname=='rulletrappen', m.Task._thumbnail!=None)
##VER= m.Version.find(m.Version.projectname=='rulletrappen', m.Version._thumbnail!=None)
##
##ASS= ASS[0].thumbnail
##SHT= SHT[0].thumbnail
##TSK= TSK[0].thumbnail
##VER= VER[0].thumbnail

def cleanup_empty_sourcefolder(table):
	entities   = table.find(table._thumbnail != None)
	changed = False
	for ent in entities:
		#thumbnail = ent.thumbnail
		thumbnail = extract_thumbnail(ent)
		if thumbnail.get('thumbnail_source'):
			source = Path(thumbnail['thumbnail_source'])
			if source.lower().startswith('r:'):
				continue
			if 'qshot_storage' not in thumbnail['thumbnail_source']:
				if source.exists():
					copy_to = copy_source_image(ent.__tablename__, ent.id, source)
					thumbnail['thumbnail_source'] = copy_to.str
					thumbnail['thumbnail_origin'] = source.str
					ent._thumbnail = str(thumbnail)
					changed = True
					print(copy_to)
	if changed:
		table.commit()

if CLEANUP_EMPTY_SOURCEFOLDERS:
	cleanup_empty_sourcefolder(m.User)
	cleanup_empty_sourcefolder(m.Asset)
	cleanup_empty_sourcefolder(m.Project)
	cleanup_empty_sourcefolder(m.Shot)
	cleanup_empty_sourcefolder(m.Version)
	cleanup_empty_sourcefolder(m.Task)

assets = m.Asset.find(m.Asset.projectname=='rulletrappen',
                      m.Asset._thumbnail!=None)
for asset in assets:
	thumbnail = extract_thumbnail(assets)

##			continue
##		origin = thumbnail.get('thumbnail_origin')
##		if origin:
##			prinxt table, origin
##
##	origin





COPY = True

for ent in entities:
	thumb, source = ent.path_thumbnail, Path(ent.path_thumbnail_source)

##	thumb, sizes = thumb.split('|')
##	#sizes = sorted(map(int, sizes.split(','))
##	#sizes = [300]
##	thumbfile = Path(thumb%320)
##	if not thumbfile.exists():
##		thumbfile = Path(thumb%300)
##	if not thumbfile.exists():
##		thumbfile = Path(thumb%150)
##	thumb_size = get_dimensions(thumbfile)
##	#prinxt ent.thumbnail['thumbnail_sizes'], thumb_size, ent.thumbnail['thumbnail_sizes'] == [thumb_size]
##	if Path(thumb%thumb_size[0]).name != thumbfile.name:
##		thumbfile = thumbfile.rename(thumb%thumb_size[0])
##		prinxt thumbfile.name, (thumb%thumb_size[0])

##	source_backup = Path(r'S:\pipeline\qshot_storage\thumbnail_source', entity_type, ent.id, source.name)
##	source_exists = source!= '.' and source.exists()
##	if not COPY:
##		source_backup = ''
##
##	if COPY:
##		if source_exists and not source_backup.exists():
##			try:
##				source.copy(source_backup)
##			except:
##				prinxt 'FAIL', ent, source
##		elif not source_exists:
##			prinxt 'MISSING', source


##	thumb_size = get_dimensions(thumbfile)
##	if source and source_exists:
##		source_dimensions = get_dimensions(source)
##		source_filesize = int(source.size_kb())
##		source_date = source.modified().str
##	else:
##		source_dimensions, source_filesize, source_date = None, None, None
##	entry = {
##	    'thumbnail_path': thumb.replace('//','/'),
##	    'thumbnail_date': thumbfile.modified().str,
##	    'thumbnail_sizes': [(300, 300)],
##	    'thumbnail_source_origin': str(source).replace('//','/'),
##	    'thumbnail_source_path': str(source_backup).replace('//','/'),
##	    'thumbnail_source_dimensions': source_dimensions,
##	    'thumbnail_source_filesize': source_filesize,
##	    'thumbnail_source_date': source_date
##	}
##	prinxt '\n'
##	prinxt pformat(entry)
##
##	ent._thumbnail = str(entry)
##m.Project.commit()



##entities   = m.Version.find(m.Version.path_thumbnail != None, m.Version._thumbnail==None)
##entity_type = 'Version'
##COPY = False
##
##for ent in entities:
##	thumb, source = ent.path_thumbnail, Path(ent.path_thumbnail_source)
##	thumb, sizes = thumb.split('|')
##	#sizes = sorted(map(int, sizes.split(','))
##	thumbfile = Path(thumb%int(sizes))
##	if not thumbfile.exists():
##		thumbfile = Path(thumb % 300)
##		prinxt sizes, thumbfile.name
##	if not thumbfile.exists():
##		#thumbfile = Path(thumb % 300)
##		prinxt 'MISSING THUMB', thumb
##		ent._thumbnail = None
##		continue
##	prinxt sizes, thumbfile.name, thumbfile.parent.listdir()
####	continue
####	if thumbfile != thumb%int(sizes[0]):
####		prinxt thumbfile, '\n', Path(thumb%thumb_size[0])
####		thumbfile = thumbfile.rename(thumb%thumb_size[0])
##
####	source_backup = Path(r'S:\pipeline\qshot_storage\thumbnail_source', entity_type, ent.id, source.name)
####	source_exists = source!= '.' and source.exists()
####	if not COPY:
####		source_backup = ''
####
####	if COPY:
####		if source_exists and not source_backup.exists():
####			try:
####				source.copy(source_backup)
####			except:
####				prinxt 'FAIL', ent, source
####		elif not source_exists:
####			prinxt 'MISSING', source
##
##
##	thumb_size = get_dimensions(thumbfile)
####	if source and source_exists:
####		source_dimensions = get_dimensions(source)
####		source_filesize = int(source.size_kb())
####		source_date = source.modified().str
####	else:
####		source_dimensions, source_filesize, source_date = None, None, None
##	entry = {
##	    'thumbnail_path': thumb.replace('//','/'),
##	    'thumbnail_date': thumbfile.modified().str,
##	    'thumbnail_sizes': [thumb_size],
##	    #'thumbnail_origin': str(source).replace('//','/'),
##	    'thumbnail_source': str(source).replace('//','/'),
####	    'thumbnail_source_dimensions': source_dimensions,
####	    'thumbnail_source_filesize': source_filesize,
####	    'thumbnail_source_date': source_date
##	}
##	prinxt '\n'
##	prinxt pformat(entry)
##
##	ent._thumbnail = str(entry)
##m.Project.commit()



##entities   = m.Shot.find(m.Shot.path_thumbnail != None, m.Shot._thumbnail==None)
##entity_type = 'Shot'
##COPY = False
##for ent in entities:
##	thumb = ent.path_thumbnail#, Path(ent.path_thumbnail_source)
##	if '720|' in thumb:
##		thumb, sizes, steps = thumb.split('|')
##		thumb = thumb.replace('%s', 'comp')
##	else:
##		thumb, sizes = thumb.split('|')
##	sizes = sorted(map(int, sizes.split(',')))
##
##	entry = {
##	    'thumbnail_path': thumb.replace('//','/'),
##	    #'thumbnail_date': Path(thumb%sizes[0]).modified().str,
##	    'thumbnail_sizes': sizes
##	}
####	if steps:
####		entry['thumbnail_steps'] = steps
####		prinxt steps
####	#if '%s_%i' in thumb:
##	prinxt ent.projectname,ent.code, ent._thumbnail, entry
##
##	ent._thumbnail = str(entry)
##m.Project.commit()


"""
entities   = m.Assetfile.find(m.Assetfile.path_thumbnail != None)
entity_type = 'Assetfile'
COPY = False
for ent in entities:
	thumb, source = ent.path_thumbnail, Path(ent.path_thumbnail_source)
	thumb, sizes = thumb.split('|')
	#sizes = sorted(map(int, sizes.split(','))
	thumbfile = Path(thumb%int(sizes))
	if not thumbfile.exists():
		thumbfile = Path(thumb % 300)
	if not thumbfile.exists():
		#thumbfile = Path(thumb % 300)
		print 'MISSING THUMB', thumb
		continue

	source_backup = Path(r'S:\pipeline\qshot_storage\thumbnail_source', entity_type, ent.id, source.name)
	source_exists = source!= '.' and source.exists()
	if not COPY:
		source_backup = ''

	if COPY:
		if source_exists and not source_backup.exists():
			try:
				source.copy(source_backup)
			except:
				print 'FAIL', ent, source
		elif not source_exists:
			print 'MISSING', source


	thumb_size = get_dimensions(thumbfile)
	if source and source_exists:
		source_dimensions = get_dimensions(source)
		source_filesize = int(source.size_kb())
		source_date = source.modified().str
	else:
		source_dimensions, source_filesize, source_date = None, None, None
	entry = {
	    'thumbnail_path': thumb.replace('//','/'),
	    'thumbnail_date': thumbfile.modified().str,
	    'thumbnail_sizes': [thumb_size],
	    'thumbnail_origin': str(source).replace('//','/'),
	    #'thumbnail_source': str(source_backup).replace('//','/'),
	    #'thumbnail_source_dimensions': source_dimensions,
	    #'thumbnail_source_filesize': source_filesize,
	    #'thumbnail_source_date': source_date
	}
	print '\n\n'
	print pformat(entry)

	ent._thumbnail = str(entry)
m.Project.commit()
"""
##	if thumbfile != thumb%thumb_size[0]:
##		prinxt thumbfile, '\n', Path(thumb%thumb_size[0])
##		#thumbfile.rename(thumb%thumb_size[0])



##users      = m.Project.find(m.User.path_thumbnail != None)
##assets     = m.Asset.find(m.Asset.path_thumbnail != None)
##assetfiles = m.Assetfile.find(m.Assetfile.path_thumbnail != None)
##seqs       = m.Sequence.find(m.Sequence.path_thumbnail != None)





"""
projects   = m.Project.find(m.Project.path_thumbnail != None)

for pr in projects:
	thumb, source = ent.path_thumbnail, Path(ent.path_thumbnail_source)
	thumb, sizes = thumb.split('|')
	#sizes = sorted(map(int, sizes.split(','))
	thumbfile = Path(thumb%int(sizes))
	if not thumbfile.exists():
		thumbfile = Path(thumb % 300)
	if not thumbfile.exists():
		#thumbfile = Path(thumb % 300)
		print 'MISSING THUMB', thumb
		continue

	source_backup = Path(r'S:\pipeline\qshot_storage\thumbnail_source\Project', ent.id, source.name)
	source_exists = source.exists()

	if source=='R://':
		source = ''
		source_backup = ''
		pass
##	elif source_exists and not source_backup.exists():
##		try:
##			source.copy(source_backup)
##		except:
##			prinxt 'FAIL', pr, source
##	elif not source_exists:
##		prinxt 'MISSING', source


	thumb_size = get_dimensions(thumbfile)
	if source and source_exists:
		source_dimensions = get_dimensions(source)
		source_filesize = int(source.size_kb())
		source_date = source.modified().str
	else:
		source_dimensions, source_filesize, source_date = None, None, None
	entry = {
	    'thumbnail_path': thumb.replace('//','/'),
	    'thumbnail_date': thumbfile.modified().str,
	    'thumbnail_sizes': [thumb_size],
	    'thumbnail_origin': str(source).replace('//','/'),
	    'thumbnail_source': str(source_backup).replace('//','/'),
	    'thumbnail_source_dimensions': source_dimensions,
	    'thumbnail_source_filesize': source_filesize,
	    'thumbnail_source_date': source_date
	}
	print '\n\n'
	print pformat(entry)

	ent._thumbnail = str(entry)
m.Project.commit()
##	if thumbfile != thumb%thumb_size[0]:
##		prinxt thumbfile, '\n', Path(thumb%thumb_size[0])
##		#thumbfile.rename(thumb%thumb_size[0])
"""


##users      = m.Project.find(m.User.path_thumbnail != None)
##assets     = m.Asset.find(m.Asset.path_thumbnail != None)
##assetfiles = m.Assetfile.find(m.Assetfile.path_thumbnail != None)
##seqs       = m.Sequence.find(m.Sequence.path_thumbnail != None)
