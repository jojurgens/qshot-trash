import qshot.entities.publishfile.page.publishfile_columns as columns

class ColumnConfig(columns.ColumnConfig):

	def getConfig(self, **x):
		columnConfig = super(ColumnConfig, self).getConfig()
		del(columnConfig[2], columnConfig[1])
		return columnConfig