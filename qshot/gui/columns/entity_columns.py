import qshot.qgrid2.columns as qgrid_columns
from qshot.configg.gui import COLORS


class AssetCodeColumn(qgrid_columns.Column):
	def __init__(self, *args, **kwargs):
		self._defaults = {
			'datatype': 'str',
			'name': 'code',
			'nicename': 'Name',
			#'cellDelegateClass': CurrentStepDelegate,
			#'cellContextMenu': CurrentContextMenu,
		    'html': True,
		    'wordwrap': True,
			#'showMenuOnDoubleClick': True,
			#'width': 25,
			#'copyable': False,
			#'progressBar': True
		}
		super(AssetCodeColumn, self).__init__(*args, **kwargs)

	def dataSetter(self, itemX, rowObjectX, colConfigX, rowDataX):
		text= rowDataX['code']
		#names = []
		#text = self.value
		asstype = rowDataX['type'].lower()
		html = ''
		if asstype == 'char':
			html = '<font color=%s>%s</font>' % (COLORS.asset.char, text)
		elif 'morten' in asstype or 'bakery' in asstype:
			html = '<font color=%s>%s</font>' % (COLORS.asset.prop_morten, text)
		elif 'bakery' in asstype:
			html = '<font color=%s>%s</font>' % (COLORS.asset.prop_bakery, text)
		elif asstype.startswith('prop'):
			html = '<font color=%s>%s</font>' % (COLORS.asset.prop, text)
		elif 'set' in asstype:
			html = '<font color=%s>%s</font>' % (COLORS.asset.set, text)
		else:
			html = '<font color=lightgrey>%s</font>' % text

		#self.value_display = text
		#self.value_sort = self.value or 'zzzzzz'

		entry = {
				'value': text,
				'display': html,
				'group': html,
				'sort': text.lower(),
				'pixmap': None#status[0].icon.getQPixmap() if status[0].icon else None
			}
		return entry