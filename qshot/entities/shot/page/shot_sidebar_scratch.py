import datetime as dt

def SmSidebar__getClearableComboFilters(self, entries):
	entries_cleaned = []
	puppet_count = None
	if entries:
		assets_contains = []
		assets_not_contains = []
		for i, entry in enumerate(entries):
			if entry[0]=='sm_puppet_count':
				puppet_count = entry
			# hugo's happy refactor (no idea what it was)
			elif entry[1] in ('is', 'contains'):
				if entry[0] in ('sm_puppet', 'sm_prop_anim'):
					assets_contains.extend(entry[2])
				else:
					assets_contains.append(entry[2])
			else:
				if entry[0] in ('sm_puppet', 'sm_prop_anim'):
					assets_not_contains.extend(entry[2])
				else:
					assets_not_contains.append(entry[2])

		if assets_contains:
			entries_cleaned.append(['assets', 'contains', assets_contains])
		if assets_not_contains:
			entries_cleaned.append(['assets', 'not_contains', assets_not_contains])
	#print '\n'.join(map(str, entries_cleaned))
	return entries_cleaned, puppet_count



def solan_lalala(self, filters):
	today = dt.datetime.now().strftime('%A').lower()
	quick_conditions = self.boxes['quickfilters'].get_filters('SideBar.get_filters')
	#if quick_conditions:
	#	filters['conditions']['conditions'].extend(quick_conditions)

	# filthy hacking to make sure seqlist lights up in pretty blue if this
	# is still initial load and something has been selected
	if filters.get('sequences'):
		self.accordions['seqlist'].setShowClearButton(True, repaint=True)

	# even filthier hacking to include shots that are still shooting but not on date in question
	if quick_conditions and quick_conditions[0][2] in (today, 'this_week'):
		linked = {'conditions': [{'conditions': [['status', 'is', ['ip','rev']],
		                                         ['step', 'is', 'shoot'],
		                                         ['link_type', 'is', 'Shot']],
		                          'operator': 'and'}],
		          'operator': 'all',
		          'operator_above_hackyschmack': 'fuck yeah'}
	else:
		linked = None

	return quick_conditions, linked


def odd_boxes(self, boxes):
	boxes.sm_misc = ('sm_misc', 'Shot Data')
	#boxes.sm_shoot_more = ('sm_shoot_more', 'Shoot')
	boxes.sm_vfx = ('sm_vfx', 'Vfx')

def elias_boxes(self, boxes):
	boxes.sm_misc = ('sm_misc', 'Shot Data')

# deperecated:


##		for code, box in self.boxes.items():
##			self.accordions[code].clear_selection.connect(
##				lambda b=box: b.clear_selection())


##	def apply_sidebar_settings(self):
##		super(SideBar, self).apply_sidebar_settings()
####		if 'quickfilters' in self.boxes:
####			quickf = self.boxes['quickfilters']
####			#status = quickf.get_saved_settings().get('status')
####			#if status:
####			"""Set QuickFilters box, AND Task box if any relevant status buttons
####			were previously checked. Note that this should NOT fire a filters changed
####			event that will then call grid.load, as that is done no matter what by
####			EntityPage."""
####			quickf.apply_settings()
##
##		for box in self.boxes.values():
##			if hasattr(box, 'apply_settings'):
##				box.apply_settings()
##		self.set_accordion_clearButton()