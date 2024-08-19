"""
Demonstrates use of ``dataSetter`` methods to control how data is displayed in the grid.
"""
from __future__ import absolute_import
import sys
from random import randint
import _bootstrap
from _bootstrap import Column

if sys.version_info.major==3:
	def int_to_en(num):
		"""Given an int32 number, print it in English. https://stackoverflow.com/a/32640407"""
		d = { 0 : 'zero', 1 : 'one', 2 : 'two', 3 : 'three', 4 : 'four', 5 : 'five',
			  6 : 'six', 7 : 'seven', 8 : 'eight', 9 : 'nine', 10 : 'ten',
			  11 : 'eleven', 12 : 'twelve', 13 : 'thirteen', 14 : 'fourteen',
			  15 : 'fifteen', 16 : 'sixteen', 17 : 'seventeen', 18 : 'eighteen',
			  19 : 'nineteen', 20 : 'twenty',
			  30 : 'thirty', 40 : 'forty', 50 : 'fifty', 60 : 'sixty',
			  70 : 'seventy', 80 : 'eighty', 90 : 'ninety' }
		k = 1000
		m = k * 1000
		b = m * 1000
		t = b * 1000

		assert(0 <= num)

		if (num < 20):
			return d[num]

		if (num < 100):
			if num % 10 == 0: return d[num]
			else: return d[num // 10 * 10] + '-' + d[num % 10]

		if (num < k):
			if num % 100 == 0: return d[num // 100] + ' hundred'
			else: return d[num // 100] + ' hundred and ' + int_to_en(num % 100)

		if (num < m):
			if num % k == 0: return int_to_en(num // k) + ' thousand'
			else: return int_to_en(num // k) + ' thousand, ' + int_to_en(num % k)

		if (num < b):
			if (num % m) == 0: return int_to_en(num // m) + ' million'
			else: return int_to_en(num // m) + ' million, ' + int_to_en(num % m)
else:
	def int_to_en(num):
		return str(num)


DATA = []
for i in range(30):
	DATA.append({'id': i, 'value2': i * 2, 'value3': 100 + i})
i = 0
for y in range(3):
	for x in range(10):
		DATA[i]['value1'] = x
		i += 1



def dataSetter1(item, rowObject, colConfig, rowData):
	value = rowData[colConfig.code]
	return {
		'value': value,
		'display': str(value),
		'group': str(value),
		'sort': value
	}

def dataSetter2(item, rowObject, colConfig, rowData):
	value = rowData[colConfig.code]
	return {
		'value': value,
		'display': '#%03d' % value,
		'group': '%03d' % value,
		'sort': value
	}

def dataSetter3(item, rowObject, colConfig, rowData):
	value = rowData[colConfig.code]
	return {
		'value': value,
		'display': '#%06d' % value,
		#'group': 'Value 3: %06d' % value,
		'sort': value
	}

class MyColumn(Column):
	def dataSetter(self, item, rowObject, colConfig, rowData):
		value = rowData[colConfig.code]
		return {
			'value': value,
			'display': 'The number is %i' % value,
			'group': 'My Number: %03d' % value,
			'sort': value
		}

def dataSetter3b(item, rowObject, colConfig, rowData):
	value = rowData['value3']
	return {
		'value': value,
		'display': '1: {}, 2: {}, 3: {}'.format(
			*map(int_to_en, [rowData['value1'], rowData['value2'], rowData['value3']])
		),
		'group': 'Value 1: %03d' % rowData['value1'],
		'sort': value
	}



def main():
	columns = [
		{'code': 'value1', 'datatype': 'int', 'dataSetter': dataSetter1, 'width': 45},
		{'code': 'value2', 'dataSetter': dataSetter2, 'width': 60},
		MyColumn('value3', width=140),
		{'code': 'value3b', 'dataSetter': dataSetter3b},
	]

	qapp, dialog = _bootstrap.run_demo(
		name='qgrid-dataSetters',
		columns=columns,
		data=DATA,
		defaultGrouping='value1',
		defaultSorting='value2',
		size=(640, 780),
		exec_=False
	)

	dialog.grid.setGroupingNEW([{'column': u'value1'}])
	qapp.exec_()

if __name__=='__main__':
	main()
