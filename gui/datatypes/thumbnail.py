import datetime
from qshot.qt import QtCore, QtGui

import qshot.qgrid.columns
import qshot.qgrid.data
import qshot.qgrid.delegates
from qshot.gui.thumbnail import thumbnail_path

import os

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


##class ThumbnailColumn(qshot.qgrid.columns.Column):
##	_defaults = {
##	    'datatype':   'image',
##	    'name':       '_thumbnail',
##	    'nicename':   'Thumbnail',
##	    'html':       True,
##	    'wordwrap':   False,
##	    'editable':   False,
##	    'FANCY_NEW':  True,
##	    'width':      72
##	}
##	def __init__(self, *args, **kwargs):
##		super(ThumbnailColumn, self).__init__(*args, **kwargs)
##
##class ThumbnailCell(qshot.qgrid.data.Cell):
##	_lazy = False # todo - doesnt work with ImageDelegate
##
##	def set_dataXX(self):
##		thumb = self._row_sourcedata.get('path_thumbnail')
##		if thumb:
##			try:
##				split = thumb.split('|')
##				if len(split)==2:
##					thumb, sizes = split
##					steps = ''
##				elif len(split)==3:
##					thumb, sizes, steps = split
##				sizes = map(int, sizes.split(','))
##				steps = steps.split(',')
##
##				if len(sizes)==1:
##					thumb = thumb % sizes[0]
##			except:
##				return 'error'
##		else:
##			thumb, sizes, steps = '', [], []
##
##
##
####				if all([x.isdigit() for x in split[1]]):
####					thumb = split[0] % int(split[1])
####				else:
####					raise ValueError('thumbnail')
####			else:
####				raise ValueError('thumbnail')
####				thumb, thumbdata = split
####				if thumbdata=='320':
####					thumb = thumb % 320
####				elif thumbdata=='300':
####					thumb = thumb % 300
####				elif thumbdata=='150':
####					thumb = thumb % 150
####				#else:
####				#	prinxt ('temp thunbnail hack broke')
####			else:
####				if self._row_sourcedata['entity_type']=='Shot':
####					thumb, sizes, steps = split
####					#STEP = self._row_sourcedata.get('path_thumbnail')
####					thumb = thumb.replace('%s', 'comp')
##
###	thumb = None
####	try:
####		thumb = THUMBDIR + '/%s/{code}_comp.jpg'.format(**row)
####	except: # CutPage
####		if 'shotname' in row:
####			thumb = THUMBDIR + '/%s/{shotname}_comp.jpg'.format(**row)
##		self.value = thumb
##		#self.value_display = thumb
##		self.steps = steps
##		self.sizes = sizes
##
##		# hacky: help us sort things correctly
##		d = self._rowSourceData
##		entity_type = self._rowSourceData.get('entity_type')
##
##		# SORT HACK!
##		if entity_type in ('Shot', 'Sequence'):
##			if '%s_%i' in self.value:
##				self.value = thumb.replace('%s', 'comp')
##		elif entity_type=='Asset':
##			type, subtype, code = d['type'], d['subtype'], d['code']
##			if not subtype:
##				subtype = 'zzz'
##			self.value_sort = u'{type}/{subtype}/{code}'.format(**locals())
####			try:
####				self.value_sort = '{type}/{subtype}/{code}'.format(**locals())
####			except UnicodeEncodeError:
####				#from qlib.helpers import unicode_hack
####				#code = unicode_hack(code)
####				self.value_sort = u'{type}/{subtype}/{code}'.format(**locals())
##
##
##		elif entity_type=='Project':
##			type, name = d['project_type'], d['name']
##			if not type:
##				type = 'zzz'
##			self.value_sort = u'{type}/{name}'.format(**locals())
##
##		elif entity_type=='User':
##			active = d['active'] or False
##			working, name = ('b','a')[active], d['code']
##			self.value_sort = u'{working}/{name}'.format(**locals())
##
##	#if self.



class FilmStripColumn(qshot.qgrid.columns.Column):
	_defaults = {
	    'datatype':   'filmstrip',
	    'code':       'thumbnail',
	    'name':       'thumbnail',
	    'nicename':   'Thumbnail',
	    'FANCY_NEW':  True
	}
	def __init__(self, *args, **kwargs):
		super(FilmStripColumn, self).__init__(*args, **kwargs)

ThumbnailColumn = FilmStripColumn

class FilmStripCell(qshot.qgrid.data.Cell):
	_lazy = False # todo - doesnt work with ImageDelegate

	def set_data(self):
		value = self._row_sourcedata.get('thumbnail')
		if not value:
			self.value, self.value_display, self.value_sort = '','',''
			return ''# super(FilmStripCell, self).set_data()
		#if value:
##		if isinstance(value, basestring):
##			value = eval(value.replace('Path(','('))

		# temp hack fixing
##		if '
##		if isinstance(value['filmstrip_sizes'], str):
##			value['filmstrip_sizes'] = \
##		        map(int, [x for x in value['filmstrip_sizes'].split(',') if x])
##		if isinstance(value['thumbnail_sizes'], str):
##			value['thumbnail_sizes'] = \
##		        map(int, [x for x in value['thumbnail_sizes'].split(',') if x])

##			display = '\n'.join(
##			for k,v in value.items():
##				display.append('%s%s' % (k.ljust(20),v))
		self.value_display = str(value).replace(',',',\n\t')

##		value['filmstrip'] = dict((k.replace('filmstrip_',''), v) \
##	                              for k,v in value.items() if k.startswith('filmstrip_'))
####		value['thumbnail'] = {}
####		value['thumbnail_source'] = {}
####		for k, v in value.items():
####			if 'source'
##
##
##		value['thumbnail'] = dict((k.replace('thumbnail_',''), v) \
##	                              for k,v in value.items() if k.startswith('thumbnail_') and ')
		self.value = value
		self.friendly_sort_hack()

##		else:
##			value = None
####			value_display = ''
##		self.value_sort = self._row_sourcedata.get('code',
##		                        self.value.get('source') if self.value else 'XXX')


	def friendly_sort_hack(self):
		d = self._rowSourceData
		entity_type = d.get('entity_type')
		if entity_type == 'Shot':
			#if '%s_%i' in self.value:
			self.value_sort = '%s/%s/%s' % (d['projectname'],d['seqname'],d['code'])
		elif entity_type=='Asset':
			type, subtype, code = d['type'], d['subtype'], d['code']
			if not subtype:
				subtype = 'zzz'
			self.value_sort = u'{type}/{subtype}/{code}'.format(**locals())
##			try:
##				self.value_sort = '{type}/{subtype}/{code}'.format(**locals())
##			except UnicodeEncodeError:
##				#from qlib.helpers import unicode_hack
##				#code = unicode_hack(code)
##				self.value_sort = u'{type}/{subtype}/{code}'.format(**locals())
		elif entity_type=='Project':
			type, name = d['project_type'], d['name']
			if not type:
				type = 'zzz'
			self.value_sort = u'{type}/{name}'.format(**locals())
		elif entity_type=='User':
			active = d['active'] or False
			working, name = ('b','a')[active], d['code']
			self.value_sort = u'{working}/{name}'.format(**locals())
		elif 'projectname' in d:
			self.value_sort = '%s/%s' % (d['projectname'],d['code'])
		else:
			self.value_sort = d['code']


ThumbnailCell = FilmStripCell

class TaskFilmStripCell(ThumbnailCell):
	_lazy = False # todo - doesnt work with ImageDelegate

	def set_data(self):
		value = self._row_sourcedata.get('_thumbnail')
		if not value:
			return super(FilmStripCell, self).set_data()
		if value:
			if isinstance(value, basestring):
				value = eval(value.replace('Path(','('))

			# temp hack fixing
			if isinstance(value['filmstrip_sizes'], str):
				value['filmstrip_sizes'] = \
					map(int, [x for x in value['filmstrip_sizes'].split(',') if x])
			if isinstance(value['thumbnail_sizes'], str):
				value['thumbnail_sizes'] = \
					map(int, [x for x in value['thumbnail_sizes'].split(',') if x])

##			display = '\n'.join(
##			for k,v in value.items():
##				display.append('%s%s' % (k.ljust(20),v))
			self.value_display = str(value).replace(',',',\n\t')

			value['filmstrip'] = dict((k.replace('filmstrip_',''), v) \
			                          for k,v in value.items() if k.startswith('filmstrip_'))
			value['thumbnail'] = dict((k.replace('thumbnail_',''), v) \
			                          for k,v in value.items() if k.startswith('thumbnail_'))
			self.value = value

		else:
			value = None
			value_display = ''
		self.value_sort = self._row_sourcedata.get('code',
		                        self.value.get('source') if self.value else 'XXX')

ThumbnailColumn._defaults['cellClass'] = ThumbnailCell
FilmStripColumn._defaults['cellClass'] = FilmStripCell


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