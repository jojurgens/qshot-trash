from qshot.qt import QtCore, QtGui

import qshot.qgrid.columns

import os
THUMBDIR_SERVER = 'N:/solan/editorial/publish/thumbnails'
THUMBDIR_LOCAL = 'c:/qvisten_pipeline/qshot/thumbnails/solan/Shot'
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
THUMBDIR = THUMBDIR_LOCAL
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
	    #` 'cellDelegateClass': qshot.qgrid.delegates.HtmlDelegate
	}

class ThumbnailCell(qshot.qgrid.data.Cell):
	#_required_keys = ('backgroundColor',)
	_lazy = False # todo?
	#def __init__(self):
	#	self

	def set_data(self):
		import qshot.gui.datatypes.thumbnail as thm
		#reload(thm)
		thm.fistfuck(self)


##	def set_data(self):#, value=None
##		#value = value or self._celldata
##		#self.value = value
##		if self.value is None:# sqlalchemy
##			self.value_sort = self.value_display = ''
##		else:
##			if hasattr(self.value, 'path_full'): # imseq
##				self.value_sort = self.value_display = self.value.path_full
##			elif self.value is not None: # db
##				self.value_sort = self.value_display = self.value.pathXX()
##				self.value_display = get_version_summary(self.value)
##			else:
##				self.value_sort = self.value_display = '',''


def fistfuck(self):
	row = self._row_sourcedata
	thumb = None
	try:
		thumb = THUMBDIR + '/%s/{code}_comp.jpg'.format(**row)
	except: # CutPage
		if 'shotname' in row:
			thumb = THUMBDIR + '/%s/{shotname}_comp.jpg'.format(**row)
	self.value = thumb
	self.value_display = thumb


ThumbnailColumn._defaults['cellClass'] = ThumbnailCell