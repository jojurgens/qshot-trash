from __future__ import print_function
def fix_stupid_thumbnails():
	from qshot.sql.model import Shot
	shots = Shot.find(Shot.projectname=='hakkebakke', joinedload=['versions'])
	for s in shots:
		if s.versions:
			thumb = s.versions[-1]._thumbnail
			if thumb:
				print('YEAH', s, s.versions[-1])
				s._thumbnail = thumb
			else:
				print('NO THUMB', s, s.versions[-1])
		else:
			print('NO VERSION', s)
	shots
	Shot.commit()

if __name__=='__main__':
	fix_stupid_thumbnails()