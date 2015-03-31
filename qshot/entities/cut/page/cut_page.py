from qshot.entities.shot.page.shot_page import *
import qshot.entities.cut.page.cut_menu as cut_menu



_LOGNAME = get_logname(__file__)

class Page(Page):
	page_type = 'Cut'

	_config_overrides = {
	    'classes': {
	        'GridContextMenuX': cut_menu.ViewContextMenu,
	        'GridContextMenuX_module': cut_menu
	    },
	    'config': {
	        'auto_load123': True,
	        'viewLayout_box': True,
	        'viewLayout_card': True,
	        'has_toolbar': True,
	        'has_sidebar': True,
	        'has_details': False,
	        'has_subtabs': True,
	        'config overrides hello': __file__,
	        'sidebar_width': 280,
	        'gridConfig': {
	            'thumbnailRatio': 1.77777777
	        }
	    }
	}

	__debug = register_logger(_LOGNAME+'.Page').debug
	__critical = register_logger(_LOGNAME+'.Page').critical
	__signal = register_logger(_LOGNAME+'.Page.signals').warn

	def set_step(self, x):
		pass

	def load(self, *args, **kwargs):
		self.GRID.load()

	def get_info(self, length_key=''):
		return super(Page, self).get_info('length_edit')
##		tm = time.time()
##		what = self.page_type.lower() + 's'
##		# cheap Shot/Take page hack
##		if not length_key:
##			length_key = ['cut_duration', 'length_real'][self.page_type=='Take']
##
##		if not self.ENTITY_LIST2:
##			return ''
##		count_all = len(self.ENTITY_LIST2)
##		items = self.get_selected_entities()
##		count_selected = len(items)
##
##		def sec_or_min(frames, fps=24):
##			if frames > 86400:#(fps*60*60)  bug: 24fps, wont work w frames > 2 hours
##				frames -= 86400
##				seconds = round((frames/fps))
##
##				import datetime as dt
##				sec = dt.timedelta(seconds=seconds)
##				d = dt.datetime(1,1,1) + sec
##				return '1hr, %i min, %i sec' % (d.minute, d.second)
##			else:
##				seconds = round((frames/fps))
##				if seconds > 120:
##					import datetime as dt
##					sec = dt.timedelta(seconds=seconds)
##					d = dt.datetime(1,1,1) + sec
##					return '%i min, %i sec' % (d.minute, d.second)
##				return '%i sec' % seconds
##
##		text = '%i %s' % (count_all, what)
##		approx = ''
##		if items and count_all!=count_selected:
##			text = '%i/%s %s' % (count_selected, count_all, what)
##			frames = 0
##			for x in items:
##				if x[length_key]:
##					frames += x[length_key]
##				else:
##					approx = 'At least '
##			if frames >  0:
##				seconds = sec_or_min(frames)
##				text += ' - %s%i frames  (%s)' % (approx, frames, seconds)
##
##		elif self.ENTITY_LIST2:
##			frames = 0
##			for x in self.ENTITY_LIST2:
##				if x[length_key]:
##					frames += x[length_key]
##				else:
##					approx = 'At least '
##			if frames >  0:
##				seconds = sec_or_min(frames)
##				text += ' - %s%i frames  (%s)' % (approx, frames, seconds)
##		else:
##			text = 'xxx'
##		self.__debug(text)
##
####		if CONFIG.IS_DEV:
####			return str(round(time.time()-tm,2)) + 's ' + text
##		return text

