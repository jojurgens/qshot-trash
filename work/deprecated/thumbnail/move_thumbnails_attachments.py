from __future__ import print_function
import qshot.sql.model as m
from qshot import Path, STORAGE
import datetime
import move_thumbnails as movthumb
import qshot.thumbnail_party as thumbnail
import qshot.sql.events
qshot.sql.events.NO_EVENTS2 = True

DRY_RUN = False

def move_assetfile_attachments(projectname=''):
	if projectname:
		records = m.Assetfile.find(m.Assetfile.projectname==projectname,
		                           m.Assetfile.path.like('%qshot_storage/%'))
	else:
		records = m.Assetfile.find(m.Assetfile.path.like('%qshot_storage/%'))

	thumbnails = {}
	for rec in records:
		thumbnails[rec.id] = rec.thumbnail

	changed = []
	count = 0
	for i, rec in enumerate(records):
		# look for old cache
		old_dir = Path(STORAGE  + '/attachments/%s/%i' % ('Assetfile',rec.id))
		new_dir = Path(STORAGE + '/attachments/%s/%s/%i' % (rec.projectname, 'Assetfile',rec.id))
		if old_dir.exists():# and not new_dir.exists():
			files = [x for x in old_dir.files() if 'Thumbs.db' not in x]
##            if len(files)>1:
##                if not all([x.stem == files[0].stem]):
##                    print [f for f in files if f.name != Path(rec.path).name]
##                    old_dir.startfile()#.copy_to(old_dir)
##                    old_dir
			for f in files:
				print(str(count).ljust(3), rec.projectname, 'COPY', f, '>>', new_dir)
				count += 1
				if not DRY_RUN:
					f.copy_to(new_dir)

			if '/qshot_storage/' in rec.path:
				if not DRY_RUN:
					rec.path = Path(new_dir, Path(rec.path).name)
				print('    SET ', rec.path)
				changed.append(rec)
			elif '/qshot_storage2/' not in rec.path:
				rec.path # probably too big

		if i % 100 == 0 and changed and not DRY_RUN:
			m.Assetfile.commit()

	if changed and not DRY_RUN:
		m.Assetfile.commit()



def move_note_attachments(projectname): # 8131
	query = m.Note.query().filter(m.Note.type != 'bug',
	                              m.OR(m.Note.attachment.like('%qshot_storage/thumbnail_source%'),
	                                   m.Note.attachment.like('%qshot_storage/thumbnails/%'),
	                                   m.Note.attachment.like('%qshot_storage2/attachments/None/Note%')))
	if projectname:
		query = query.filter(m.Note.projectname==projectname)
	records = [x for x in query.all() if x.attachment]

	attachments = {}
	for note in records:
		attachments[note.id] = eval(note.attachment)

	for note in records:
		moved_thumbnail = False
		moved_cache = False
		MISSING = []
		attachments = eval(note.attachment)
		changes = []
		for i, attach in enumerate(attachments):
			for attach_vrsn in attach:
				if 'qshot_storage2' in attach_vrsn['thumbnail_path']\
				   and 'qshot_storage2' in attach_vrsn['thumbnail_source']\
				   and ('qshot_storage/' in attach_vrsn['thumbnail_origin']\
				        or 'c:' in attach_vrsn['thumbnail_origin'].lower()):
					continue

				print(note, i, 'thumbnail_path:  ', attach_vrsn['thumbnail_path'])
				print(note, i, 'thumbnail_source:', attach_vrsn['thumbnail_source'])
				print(note, i, 'thumbnail_origin:', attach_vrsn['thumbnail_origin'])

				old_thumbnail = Path(attach_vrsn['thumbnail_path'])
				old_cache     = Path(attach_vrsn['thumbnail_source'])

				paths = thumbnail.thumbnail_path_2015('Note', note.projectname, note.id, old_cache)

				new_thumbnail = old_thumbnail.replace('qshot_storage/thumbnails/Note',
				                                      'qshot_storage2/thumbnails/%s/Note' % note.projectname)

				# repair fuckup
				if 'qshot_storage/' in new_thumbnail:
					new_thumbnail = new_thumbnail.replace('qshot_storage/', 'qshot_storage2/')
##					if new_thumbnail.exists():
##						attach_vrsn['thumbnail_path']    = str(new_thumbnail)
##						attach_vrsn['thumbnail']['path'] = str(new_thumbnail)
##						moved_thumbnail = True
##						FUCK_DIDDLE_DIDDLE.append(note)

				new_cache = old_cache.replace('qshot_storage/thumbnail_source/Note',
				                              'qshot_storage2/attachments/%s/Note' % note.projectname)
				old_thumbnail_exists = old_thumbnail.exists()
				new_thumbnail_exists = new_thumbnail.exists()

				if old_thumbnail_exists:
					if not new_thumbnail_exists:
						old_thumbnail.copy(new_thumbnail)
						moved_thumbnail = True
						attach_vrsn['thumbnail_path']    = str(new_thumbnail)
						attach_vrsn['thumbnail']['path'] = str(new_thumbnail)
					else:
						if attach_vrsn['thumbnail_path'] != str(new_thumbnail):
							moved_thumbnail = True
							attach_vrsn['thumbnail_path']    = str(new_thumbnail)
							attach_vrsn['thumbnail']['path'] = str(new_thumbnail)
				else:
					print(note, 'MISSING THUMBNAIL', note, old_thumbnail)


				if old_cache.exists():
					if not new_cache.exists():
						old_cache.copy(new_cache)
						moved_cache = True
						attach_vrsn['thumbnail_source']  = str(new_cache)
					else:
						if attach_vrsn['thumbnail_source'] != str(new_cache):
							attach_vrsn['thumbnail_source']  = str(new_cache)
							moved_cache = True
				else:
					print(note, 'MISSING CACHE', note, old_cache)


			if moved_thumbnail or moved_cache:
				note.attachment = str(attachments)
				changes.append(note.id)
				print('\n',note)
				if moved_thumbnail:
					print(('    old_thumbnail: {old_thumbnail}\n'
						   '    new_thumbnail: {new_thumbnail}\n').format(**locals()))
				if moved_cache:
					print(('    old_cache:     {old_cache}\n'
						   '    new_cache:     {new_cache}').format(**locals()))


			if i % 100 == 0 and changes and i!=0:
				m.Note.commit()
				changes = []

	m.Note.commit()

if __name__=='__main__':
	#move_note_attachments('')
	move_assetfile_attachments()
	#move_note_attachments('hakkebakke')
	#move_note_attachments('odd')
####	#move_assetfile_attachments('knutsen')
##	move_note_attachments('knutsen')
####
####	move_assetfile_attachments('solan2')
##	move_note_attachments('solan2')
####
####	move_assetfile_attachments('solan')
##	move_note_attachments('solan')
####
####	move_assetfile_attachments('pelle2')
##	move_note_attachments('pelle2')