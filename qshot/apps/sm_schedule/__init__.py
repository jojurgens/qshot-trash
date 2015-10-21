def fix_stupid_thumbnails():
	from qshot.sql.model import Shot
	shots = Shot.find(Shot.projectname=='hakkebakke', joinedload=['versions'])
	for s in shots:
		if s.versions:
			s._thumbnail = s.versions[-1]._thumbnail
	shots
	Shot.commit()

if __name__=='__main__':
	fix_stupid_thumbnails()