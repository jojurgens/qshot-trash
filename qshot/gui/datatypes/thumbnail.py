import os, datetime, time
import qshot
from qshot.qt import QtCore, QtGui
from qshot import _extract_thumbnail
import qshot.config as CONFIG
import qshot.sql.base as base
import qshot.loggers
if qshot.QGRID1:
	import qshot.qgrid.columns as qgrid_columns
	import qshot.qgrid.data as qgrid_data
else:
	import qshot.qgrid2.columns as qgrid_columns
	import qshot.qgrid2.data as qgrid_data



class ImageColumn(qgrid_columns.Column):
	_defaults = {
	    'datatype':   'filmstrip',
	    'code':       'thumbnail',
	    'name':       'thumbnail',
	    'nicename':   'Thumbnail',
	    'FANCY_NEW':  True,
	    'copyText':   False
	}

class FilmStripColumn(qgrid_columns.Column):
	_defaults = {
	    'datatype':   'filmstrip',
	    'code':       'thumbnail',
	    'name':       'thumbnail',
	    'nicename':   'Thumbnail',
	    'FANCY_NEW':  True,
	    'copyText':   False
	}
##	def __init__(self, *args, **kwargs):
##		super(FilmStripColumn, self).__init__(*args, **kwargs)

ThumbnailColumn = FilmStripColumn
TIMING = qshot.loggers.MAIN_TIMING['FilmStripCell']


class FilmStripCell(qgrid_data.Cell):
	#_lazySetData = False
# huh?
##	def __init__(self, *args, **kwargs):
##		super(FilmStripCell, self).__init__(*args, **kwargs)
##		try:
##			viewType = self.controller.viewManager.currentViewType
##		except:
##			viewType = 'error'
##
##		if self._rowSourceData.get('entity_type')=='Assetfisle':
##			self.setCellData()
##		elif self._rowSourceData.get('_thumbnail'):
	#def __getattr__(self, key):
	#	if key=='value':
	#		return self.setCellData()
	#	super(FilmStripCell, self).__getattr__(key)

	def __getitem__(self, key):
		if key in self.__dict__:
			return self.__dict__[key]
		if key =='value':
			return self.setCellData()
		return super(FilmStripCell, self).__getitem__(key)

	def setCellData(self):
		tm = time.time()
		if TIMING:
			TIMING['count'] += 1
			TIMING['calls'] += 1
		if '_thumbnail' in self._row_sourcedata:
			# Qshot hack
			value = self._row_sourcedata.get('_thumbnail')
		else:
			value = self._row_sourcedata['thumbnail']
		#if value=='deferred':
		#	return None

		if not value:
			self.value, self.value_display, self.value_sort = {},'','zzzzzz'
			return {}
		else:
			tmx = time.time() if TIMING else None
			self.value = _extract_thumbnail(value, sql=True)
			self.value_display = str(value).replace(',',',\n\t')
			if TIMING:
				TIMING['extract'] += time.time()-tmx

		self.friendly_sort_hack()

		if TIMING:
			TIMING['all'] += time.time()-tm
##			if TIMING['count'] % 1000 == 0:
##				print 'THUMB CALLS:  ',round(TIMING['calls'], 3)
##				print 'THUMB EXTRACT:',round(TIMING['extract'], 3)
##				print 'THUMB ALL:    ',round(TIMING['all'], 3)
##				print
##				TIMING['count'] = 0
		self._cellTime = time.time()-tm


	def friendly_sort_hack(self):
		"""Magic sort when clicking thumbnail header. maybe deprecate"""
		d = self._rowSourceData
		if 'SORT_FIELD' in d:
			self.value_sort = d['SORT_FIELD']
			return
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
		elif 'code' in d:
			self.value_sort = d['code']
		else:
			self.value_sort = self.value

		return self.value_sort

	def __get_tooltip_no_dont_do_it(self):
		if 'version_latest' in self._rowSourceData.keys():
			import qshot.entities.version.summary as summary
			#return summary.get_tooltip(self._rowSourceData['version_latest'])
			v = self._rowSourceData['version_latest']
			return '<b>%s</b><br>Age %s' % (v['code'], v['_html_summary_data']['age'])


ThumbnailCell = FilmStripCell


class ImageCell(qgrid_data.Cell):
	# Show an image, which is passed simply as a path to the source image,
	# uinstead of using the whole Qshot humbnail system

	def setCellData(self):
		tm = time.time()
		value = self._row_sourcedata['thumbnail']
		self.value = {'thumbnail': {'path': value, 'sizes':[720]}}
		self.value_display = value
		self._cellTime = time.time()-tm

##class TaskFilmStripCell(ThumbnailCell):
##	_lazySetData = False # todo - doesnt work with ImageDelegate
##
##	def setCellData(self):
##		value = self._row_sourcedata.get('_thumbnail')
##		if not value:
##			return super(FilmStripCell, self).setCellData()
##		if value:
##			if isinstance(value, basestring):
##				value = eval(value.replace('Path(','('))
##
##			# temp hack fixing
##			if isinstance(value['filmstrip_sizes'], str):
##				value['filmstrip_sizes'] = \
##					map(int, [x for x in value['filmstrip_sizes'].split(',') if x])
##			if isinstance(value['thumbnail_sizes'], str):
##				value['thumbnail_sizes'] = \
##					map(int, [x for x in value['thumbnail_sizes'].split(',') if x])
##
####			display = '\n'.join(
####			for k,v in value.items():
####				display.append('%s%s' % (k.ljust(20),v))
##			self.value_display = str(value).replace(',',',\n\t')
##
##			value['filmstrip'] = dict((k.replace('filmstrip_',''), v) \
##			                          for k,v in value.items() if k.startswith('filmstrip_'))
##			value['thumbnail'] = dict((k.replace('thumbnail_',''), v) \
##			                          for k,v in value.items() if k.startswith('thumbnail_'))
##			self.value = value
##
##		else:
##			value = None
##			value_display = ''
##		self.value_sort = self._row_sourcedata.get('code',
##		                        self.value.get('source') if self.value else 'XXX')

ThumbnailColumn._defaults['cellClass'] = ThumbnailCell
FilmStripColumn._defaults['cellClass'] = FilmStripCell
ImageColumn._defaults['cellClass'] = ImageCell