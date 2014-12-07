import qshot.sql.model as m
import qshot.sql.events as events
events.NO_EVENTS = True
from qshot.gui.thumbnail import get_dimensions
import datetime as dt
from qshot import Path
from qshot.qt import QtGui
app = QtGui.QApplication([])
from pprint import pformat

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

##seqs = m.Sequence.find(m.Sequence.path_thumbnail!=None)
##shots = m.Shot.find(m.Shot.projectname.in_(['solan','big_buck_bunny','pelle1','pelle2']))
##shots = dict((s.id, s) for s in shots)
##for seq in seqs:
##	shot_id = seq.path_thumbnail.split('Shot/')[1].split('/')[0]
##	seq._thumbnail = shots[int(shot_id)]._thumbnail
##m.Sequence.commit()


entities   = m.Assetfile.find(m.Assetfile._thumbnail != None)
entity_type = 'Assetfile'
COPY = True

for ent in entities:
	thumb, source = ent.path_thumbnail, Path(ent.path_thumbnail_source)
	thumb, sizes = thumb.split('|')
	#sizes = sorted(map(int, sizes.split(','))
	#sizes = [300]
	thumbfile = Path(thumb%320)
	if not thumbfile.exists():
		thumbfile = Path(thumb%300)
	if not thumbfile.exists():
		thumbfile = Path(thumb%150)
	thumb_size = get_dimensions(thumbfile)
	#prinxt ent.thumbnail['thumbnail_sizes'], thumb_size, ent.thumbnail['thumbnail_sizes'] == [thumb_size]
	if Path(thumb%thumb_size[0]).name != thumbfile.name:
		thumbfile = thumbfile.rename(thumb%thumb_size[0])
		print thumbfile.name, (thumb%thumb_size[0])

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
