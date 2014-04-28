from qshot.qt import QtCore, QtGui

import qshot.qgrid.columns

import os
STORAGE_SERVER = 'S:/pipeline/qshot_storage/'
STORAGE_LOCAL  = 'c:/qvisten_pipeline/qshot/'



def thumbnail_path(entity_type='', id=None, sizes=None, thumbnail=True,
                   placeholder='drop_image'):
	if id:
		thumbdir = (STORAGE_SERVER + '/thumbnails/',
		            '{entity_type}/{id}/'.format(**locals()))
		if thumbnail:
			return (thumbdir[0],
			        thumbdir[1] + 'thumbnail_%i.jpg',
			        sizes)
	elif placeholder:
		return (STORAGE_SERVER + '/placeholders/',
		        '%s_%%s.png' % placeholder, [290])
	return []


##if not os.path.exists(THUMBDIR_LOCAL):
##	THUMBDIR = THUMBDIR_SERVER
##	#import subprocess
##	#bat =
##	from qshot.lib.qpath import Path
##	bat = Path().tempfile(suffix='.bat')
##	bat.write('robocopy %s %s /S' % (THUMBDIR_SERVER, THUMBDIR_LOCAL))
##	bat.startfile()
##	#subprocess.Popen('robocopy %s %s /S' % (THUMBDIR_SERVER, THUMBDIR_LOCAL), shell=True)
##else:
##	THUMBDIR = THUMBDIR_LOCAL
#THUMBDIR = THUMBDIR_LOCAL
class ThumbnailColumn(qshot.qgrid.columns.Column):
	_defaults = {
	    'datatype':   'image',
	    'name':       'thumbnail',
	    'nicename':   'Thumbnail',
	    'html':       True,
	    'wordwrap':   False,
	    'editable':   False,
	    'FANCY_NEW':  True,
	    'width':      72
	}

class ThumbnailCell(qshot.qgrid.data.Cell):
	_lazy = False # todo?

	def set_data(self):
		import qshot.gui.datatypes.thumbnail2 as thumbnail2
		reload(thumbnail2)
		thumbnail2.fistfuck(self)


def fistfuck(self):
	thumb = self._row_sourcedata['path_thumbnail']
	if thumb:
		thumb = thumb.split('|')[0] % 320
#	thumb = None
##	try:
##		thumb = THUMBDIR + '/%s/{code}_comp.jpg'.format(**row)
##	except: # CutPage
##		if 'shotname' in row:
##			thumb = THUMBDIR + '/%s/{shotname}_comp.jpg'.format(**row)
	self.value = thumb
	self.value_display = thumb


ThumbnailColumn._defaults['cellClass'] = ThumbnailCell


"""
http://www.mail-archive.com/python_inside_maya@googlegroups.com/msg05950.html

pixmap = QtGui.QPixmap('/path/to/image.png')

# resize pixmap
pixmap = pixmap.scaled(button.size(), QtCore.Qt.KeepAspectRatioByExpanding,
QtCore.Qt::SmoothTransformation)

# crop pixmap - the following assumes the image aspect is always wider than
the button.  if that's not the case

# you'll need to compare your image/button aspects and crop
# vertically/horizontally as necessary

cropOffsetX = (pixmap.width() - button.size().width()) / 2
pixmap = pixmap.copy(cropOffsetX, 0, button.size().width(),
button.size().height())

button.setIcon(QtGui.QIcon(pixmap))

"""