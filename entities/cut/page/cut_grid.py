import qshot.gui.pages.entity_grid

class Grid(qshot.gui.pages.entity_grid.Grid):

	def load(self, edlfile='', caller='a'):
		self.__debug('')
		if caller=='Main.reload_page':
			conform.SHOTS['shots'] = None

		self.clear()
		if not edlfile:
			# first combo item is nada. refactor this, bitch
			return

		self.widget.setCursor(Qt.BusyCursor)

		#if num == -1:
		#	num = self.toolBar.reel_combo.currentIndex()

		filters = {
		    'all':       self.toolBar.cb_all.isChecked(),
		    'ok':        self.toolBar.cb_ok.isChecked(),
		    'errors':    self.toolBar.cb_errors.isChecked(),
		    'unfin':     self.toolBar.cb_not_fin.isChecked(),
		    'trim':      self.toolBar.cb_head_tail.isChecked(),
		    'm2':        self.toolBar.cb_m2.isChecked(),
		}

		data = conform.main(edlfile)
		used = {}

		for d in data:
			used.setdefault(d['clip_name'],[])
			used[d['clip_name']].append(d)


		filtered_data = []
		for d in data:
			if not filters['all']:
				if filters['m2'] and d['m2']==0:
					continue
				if filters['ok'] and d['status'] not in ('','ok'):
					continue
				if filters['errors'] and d['status'] not in ('errors', 'missing'):
					continue
				if filters['unfin'] and d['status'] != 'unfin':
					continue
##			if not filters['trim'] and d['status'] == 'trim':
##				continue
##			if not filters['unfin'] and d['status'] == 'unfin':
##				continue

			d['type'] = 'Cut'
			d['uses'] = len(used[d['clip_name']])

			if not d['media']:
				d['media'] = 'MISSING'

			filtered_data.append(d)

		self._on_data_loaded(filtered_data)

		self.view().header().setSortIndicatorShown(False)

		self.DADDY.toolBar.set_info(edlfile)
		self.DADDY.widget.setCursor(Qt.ArrowCursor)