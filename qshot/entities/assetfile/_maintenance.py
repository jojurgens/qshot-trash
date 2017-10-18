from qshot.qt import QtGui
qapp = QtGui.QApplication([])

from qshot.sql.model import Asset, Assetfile, not_, or_, sqh
from qshot import Path
import qshot.gui.thumbnail.thumbnail as thumbnail

def set_project_on_assetfiles():
	ASSETFILES = Assetfile.query(joinedload=['asset','project'])\
	    .filter(or_(Assetfile.projectname=='',
	                Assetfile.projectname==None,
	                Assetfile.code=='',
	                Assetfile.code==None))
	ASSETFILES = sorted(ASSETFILES, key=lambda af: (af.projectname, af.path))


	changed = False
	for af in ASSETFILES:
		if not af.project_id:
			af.project = af.asset.project
			changed = True

		if not af.projectname:
			af.projectname = af.project.code
			print af.projectname, af
			changed = True

		if not af.code:
			af.code = Path(af.path).name
			changed = True
	if changed:
		Assetfile.commit()

if __name__=='__main__':
	set_project_on_assetfiles()


##for af in ASSETFILES:
##	if not Path(af.path).exists():
##		print af.projectname, af.id, af.asset, af.path, af.path_origin

##	if 'qshot_storage' in af.path:
##		continue
##	source = af.path
##	if 'r:' in source.lower():
##		continue
##	source_copy = thumbnail.copy_source_image('Assetfile', af.id, af.path)
##	af.path_origin = af.path
##	af.path = source_copy
##
##	print '\n%s\n%s' % (af.path_origin, af.path)
##
##	if af._thumbnail:
##		thumb_entry = _extract_thumbnail(af._thumbnail)
##		thumb_entry['thumbnail_origin'] = af.path_origin
##		thumb_entry['thumbnail_source'] = af.path
##		af._thumbnail = str(thumb_entry)

##Assetfile.commit()



# auto update from knutsen design folders
##from qshot.qt import QtGui
##qapp = QtGui.QApplication([])
##
##from qshot.sql.model import Asset, Assetfile, not_
##from qshot import Path
##import qshot.gui.thumbnail.thumbnail as thumbnail
##
##ASSETS = Asset.find(Asset.projectname=='knutsen', not_(Asset.code.like('%_props')))
##ASSETFILES = None#Assetfile.find(Assetfile.path_thumbnail_source.like('%knutsen%'))
##for ASS in ASSETS:
##	path = Path(ASS.path_root, 'design')
##	if not path or not path.exists():
##		continue
##
##	images = path.images()
##	images = [img for img in images if 'thumbnail' not in img.lower()]
##	if images:
##		print ('-'*80) + '\n%s\n\t' % ASS.code
##		print '\n\t'.join(images)
##		#status = None
##		#if 'approved' in
##		thumbnail.ASSETFILE_DROP(ASS, images,
##		                         type = 'Design',
##		                         step = 'design',
##		                         format = 'image',
##		                         projectname = 'knutsen')
