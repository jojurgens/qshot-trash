#!/usr/bin/python
# -*- coding: utf-8-*-

import tabulate
import qshot.sql.model as m

def build():
	tables = []
	for name in sorted(m.TABLES.keys()):
		table = m.TABLES[name]
		if name in ('Recipient',):
			continue

		# Fetch various info aboutthe column, through Class.get_column_info.
		# This method calls qshot.sql.util.introspection
		columns = table._get_column_info()

		keys = ['name','type', 'primaryjoin', 'nullable']
		column_list = [['name','type', 'info', 'nullable']]

		for colname in sorted(columns.keys()):
			entry = []
			for k in keys:
				value = columns[colname].get(k)
				if value in ([], None,{}):
					value = ''
				if value == 'RelationshipProperty':
					value = columns[colname]['relationship_type'] #['one_to_many','many_to_many'][columns[colname].get('many_to_many', False)]
				if k == 'name':
					value = '**'+value+'**'
				if k == 'many_to_many' and not value:
					value = ''
				entry.append(str(value))
			doc = getattr(table, colname).__doc__
			if doc:
				entry[2] = doc
			entry[1] = '*%s*' % entry[1]
	##		entry.append(getattr(table, colname).__doc__)
	##		if not entry[2]:
	##			entry[2] = ''

			column_list.append(entry)

		table_text = tabulate.tabulate(column_list, tablefmt="rst", headers="firstrow")
		tables.append([
			name,
			table.__doc__,
			table_text])

		table

	from qshot import Path
	output_file = Path(__file__).parent / 'text/model.rst'

	text = ['''Database Model Classes
------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------

**This page is auto generated**

''']

	for table in tables:
		text.append('\n\n' + table[0] + '\n' + ('='*180) +'\n\n')
		if table[1]:
			text.append('\n'+table[1]+u'\n\n')
		text.append(table[2])
	output_file.write(u'\n'.join(text))

if __name__=='__main__':
	build()