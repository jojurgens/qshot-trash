### test columns
##import qshot
##from qshot.api import ColumnSchemaCache
##schemas = ColumnSchemaCache.get('Shot', 'sabeltann')
##
##insertIndex = 1
##
##for custcol in schemas:
##	code = custcol.code.split('/')[-1]
##	##if code not in columnNames:
##	entry = [code, custcol.name, custcol.datatype, True,
##             {'hidden': True,# not custcol.default_visible,
##              'private': False, #not custcol.gui_visible,
##              'columnGroup': custcol.category or 'Custom Columns'
##              }]
##	if custcol.datatype=='assetlist':
##		qshot.constants.CUSTCOL_CLOTHSIM
##		clothInsertIndex = [i for i, x in enumerate(self.columns_config)
##	                        if isinstance(x, tagEditor.AssetColumn)][0]
##		col = tagEditor.AssetColumn(code=code,
##	                                editable=False,
##	                                nicename=custcol.name,
##	                                **entry[-1])
##		self.columns_config.insert(clothInsertIndex, col)
##	else:
##		self.columns_config.insert(insertIndex, entry)
##	insertIndex += 1
