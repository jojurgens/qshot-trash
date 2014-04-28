import datetime as dt
from qshot.qt import QtCore, QtGui
import qshot.lib.helpers as h

from qshot.gui.splashscreen import SPLASH

SPLASH.showMessage('Loading columnconfig > column > qshot.qgrid.delegates')
import qshot.qgrid.delegates

SPLASH.showMessage('Loading columnconfig > column > qshot.qgrid.data')
import qshot.qgrid.data

SPLASH.showMessage('Loading columnconfig > column > qshot.qgrid.columns')
import qshot.qgrid.columns

SPLASH.showMessage('Loading columnconfig > column > qshot.qgrid.menus')
import qshot.qgrid.menus

SPLASH.showMessage('Loading columnconfig > column > qshot.gui.datatypes.status')
import qshot.gui.datatypes.status

SPLASH.showMessage('Loading columnconfig > column > qshot.qt.color')
from qshot.qt.color import Color2

SPLASH.showMessage('Loading columnconfig > column > qshot.entities.version.summary')
import qshot.entities.version.summary as summary

SPLASH.showMessage('Loading columnconfig > column > qshot.loggers')
import qshot.loggers as loggers
SPLASH.showMessage('Loading')

COLORS = {
    'grey': Color2('grey'),
    'red': Color2('grey'),
    'yellow': Color2('yellow')
}

LAZY_VERSIONS = False
LAZY_ERRORS = False

SPLASH.showMessage('Loading columnconfig > column > qshot.loggers')
import qshot.qt.icons as qicons

SPLASH.showMessage('Loading columnconfig > column > qicons.Shotgun().status')
_status_icons = qicons.Shotgun().status

SPLASH.showMessage('Loading1')

class VersionColumn(qshot.qgrid.columns.Column):
	_defaults = {
	    'datatype':   'str',
	    'name':       'image_sequence',
	    'nicename':   'Current Version',
	    'html':       True,
	    'wordwrap':   False,
	    'editable':   False,
	    'FANCY_NEW':  True,
	    'width':      230
	    #` 'cellDelegateClass': qshot.qgrid.delegates.HtmlDelegate
	}
	__debug = qshot.loggers.register_logger('qshot.entities.version.column.VersionColumn').debug
	def __init__(self, *args, **kwargs):
		self.__debug('')
		super(VersionColumn, self).__init__(*args, **kwargs)

class VersionCountColumn(qshot.qgrid.columns.Column):
	_defaults = {
	    'datatype':   'int',
	    'name':       'version_count',
	    'nicename':   'Version Count',
	    'FANCY_NEW': True,
	    'width': 30
	}
	__debug = qshot.loggers.register_logger('qshot.entities.version.column.VersionCountColumn').debug
	def __init__(self, *args, **kwargs):
		self.__debug('')
		super(VersionCountColumn, self).__init__(*args, **kwargs)



class VersionErrorsColumn(qshot.qgrid.columns.Column):
	_defaults = {
	    'datatype':   'str',
	    'name':       'version_errors',
	    'nicename':   'Render Errors',
	    'html':       True,
	    'wordwrap':   True,
	    'editable':   False,
	    'FANCY_NEW': True,
	    'width': 230
	    #` 'cellDelegateClass': qshot.qgrid.delegates.HtmlDelegate
	}
	__debug = qshot.loggers.register_logger('qshot.entities.version.column.VersionErrorsColumn').debug
	def __init__(self, *args, **kwargs):
		self.__debug('')
		super(VersionErrorsColumn, self).__init__(*args, **kwargs)



class VersionCell(qshot.qgrid.data.Cell):
	_required_keys = ('backgroundColor',)
	_lazy = LAZY_VERSIONS # TODO: GOTTA LOAD ALL WHEN SORTING

	__debug = qshot.loggers.register_logger('qshot.entities.version.column.VersionCell').debug
	def __init__(self, *args, **kwargs):
		self.__debug('')
		super(VersionCell, self).__init__(*args, **kwargs)

	def set_data(self):
		if self.value is None:# sqlalchemy
			self.value_sort = self.value_display = ''
			self.__debug('')
		else:
			if hasattr(self.value, 'path_full'): # imseq
				self.value_sort = self.value_display = self.value.path_full
			elif self.value is not None: # db
				#self.value_display = self.value.pathXX()
				self.value_sort = str(self.value.newest)
				summr = self.get_version_summary()
				self.value_display = str(self.value.newest) + ' ' + summr
				self.value_display = summr
			else:
				self.value_sort = self.value_display = '',''

			self.__debug(self.value.code)

		#if not self.value_display:
		#	self.value_display = str(self.value)

		self.set_color()

	def get_version_summary(self):
		all_versions = self._rowSourceData['versions']
		text = summary.get_version_summary(self.value, all_versions)
		self.__debug('Summary length: %i' % len(text))
		return text

	def set_color(self):
		if self.value and getattr(self.value, '_placeholder', None):
			#if 'VERSION' in self.value_display:
			self.textColor = COLORS['grey']



##		#print '.','VERSION SET DATA', self._celldata
##		self.value = self._celldata
##		#todo, self._celldata should always be version
##		version = self._rowdata[f.current_version]
##		#value = self._celldata
##		#return
##		#cell = row['image_sequence']
##		#if cell == '...': #blahrg
##		#	return
####		if 'VERSION' in self._celldata and 'comp' in self._celldata:
##			self.value_display = '<font color="gray">%s</font>' % self._celldata
##
##		elif version:
##			if version['status']=='incomplete':#FFB164
##				self.value_display = '<font color="red">%s' % self._celldata
##
##			elif version['status']=='missing':#FFB164
##				self.value_display = '<font color="#FF5E5E">%s' % self._celldata
##
####			elif version.get('_local_missing'):
####				self.value_display = '<font color="#FFB164">%s' % self._celldata
####
####			elif version.get('_local_outdated'):
####				self.value_display = '<font color="#CF94B9">%s' % self._celldata
####
####			elif version.get('_loading'):
####				self.value_display = '<font color="grey">%s' % self._celldata
##
####			else:
##				self.value_display = str(self._celldata
##
##		else:
##			self.value_display = ''
##
##		#import qshot.gui.datatypes.version as DT_VERSION
##		#reload(DT_VERSION)
####		if version:
####			version_summary = get_version_summary(self._rowdata[f.current_version])
####		else:
##		version_summary = ''
##
##		#self.tooltip = version_summary
##		self.value_display += '<br><font color=grey>' + version_summary.split('<table')[0]

	def get_tooltip(self):
		try:
			if self.value and getattr(self.value, '_placeholder', None):
				return ('Image sequence does not exist. Most likely, it has '
					    'not been rendered yet, or the output path is wrong.<br>'
					    'The path in this cell shows what the path <i>should</i> be.')
			else:
				return self.value.path_base + '<br>' +get_version_summary(self._rowSourceData['version_latest'])
		except Exception as err:
			return 'tooltip error:' + str(err)


	def inject(self, value):
		# todo 2013: inject source data elsewhere!
		self.__debug(value)
		self._rowSourceData['version_latest'] = value
		self.value = value
		self.set_data(value)



class VersionErrorsCell(qshot.qgrid.data.Cell):
	_required_keys = ('backgroundColor',)
	_lazy = LAZY_ERRORS # TODO: GOTTA LOAD ALL WHEN SORTING

	__debug = qshot.loggers.register_logger('qshot.entities.version.column.VersionCell').debug
	def __init__(self, *args, **kwargs):
		self.__debug('')
		super(VersionErrorsCell, self).__init__(*args, **kwargs)

	def set_data(self):
		version = self._rowSourceData['version_latest']
		self.value_sort = self.value_display = ''

		movie_date = self._rowSourceData['MOVIE_DATE']
		movie_older = False
		if version and movie_date:
			movie_older = version.newest > movie_date

		self.value = None
		if (version is not None and version._errors) or movie_older:
			errors = version._errors or ''
			if movie_older:
				errors = '#2:<font color=lightblue>Movie Older</font>;;'+errors
			if not movie_date:
				errors = '#1:Movie Missing;;'+errors
			errors = [e for e in sorted(errors.split(';;')) if e]
			self.value_sort = str(errors)
			err = []
			for line in errors:
				if not line:
					continue
				if line.startswith('#1'):
					err.append('<font color=red>%s</font>'%line[3:])
				elif line.startswith('#2'):
					err.append('<font color=yellow>%s</font>'%line[3:])
				else:
					err.append(line[3:])
			self.value_display = '<br>'.join(err)
			self.value = version


class VersionCountCell(qshot.qgrid.data.Cell):
	_required_keys = ('backgroundColor',)
	_lazy = LAZY_ERRORS # TODO: GOTTA LOAD ALL WHEN SORTING

	__debug = qshot.loggers.register_logger('qshot.entities.version.column.VersionCountCell').debug
	def __init__(self, *args, **kwargs):
		self.__debug('')
		super(VersionCountCell, self).__init__(*args, **kwargs)

	def set_data(self):
		versions = self._rowSourceData['versions']
		self.value_display = str(len(versions))
		self.value_sort = len(versions)
		self.value = versions

VersionColumn._defaults['cellClass'] = VersionCell
VersionErrorsColumn._defaults['cellClass'] = VersionErrorsCell
VersionCountColumn._defaults['cellClass'] = VersionCountCell
#VersionInfoColumn._defaults['cellClass'] = VersionInfoCell

SPLASH.showMessage('Loading')