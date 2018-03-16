from qshot.api.cache import GigaCache

def contextMenuItems(self):
	code = self.first['kolumnConfig'].code
	self.makeAction(self.first.columnConfig.nicename, enabled=False)
	self.addSeparator()

	menuConfig = self.first.columnConfig.get('cellContextMenu_args',{})
	if 'values' in menuConfig:
		values = [x['code'] for x in menuConfig['values']]
	else:
		values = GigaCache.get_columnvalues('Candidate', code,
		                                    refresh=menuConfig.get('gigacache_refresh'))

	for entry in values:
		callback = lambda x, value=entry:\
	        self.save_MULTI_SHITBANG(code, value)
		self.makeAction(entry, callback)

	self.addSeparator()
	self.makeAction('Clear', callback = \
                    lambda *x: self.save_MULTI_SHITBANG(code, ''))
	self.addSeparator()



def save_MULTI_SHITBANG(self, colname, value):
	ids = [x.sourcedata['id'] for x in self.selected]
	self.signal_command.emit('save_multiple', {'colname':colname,
                                               'ids':ids,
                                               'value':value})