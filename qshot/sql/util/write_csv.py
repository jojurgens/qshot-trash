# -*- coding: utf-8-*-

import time
def write_csv(fieldnames, dictrows, filename='', delimiter='\t',
              lineterminator='\n', extrasaction='ignore'):
	'''Write a list og dicts to csv file. If ``filename`` is None, simply returns data

	Source: http://stackoverflow.com/questions/3250236/how-to-efficiently-output-dictionary-as-csv-file-using-pythons-csv-module-out
	'''
	import csv
	out_f = open(filename, 'w')

	# Write out header
	if fieldnames != None:
		header = delimiter.join(fieldnames) + lineterminator
	else:
		header = dictrows[0].keys()
		header.sort()
	out_f.write(header)

	print "dictlist_to_csv: serializing %d entries to %s" \
		  %(len(dictrows), filename)
	t1 = time.time()

	rows = []
	for i, row in enumerate(dictrows):
		dictrows[i] = dict((k, v.encode('utf-8') if isinstance(v, unicode) else v)\
				           for k, v in row.items())

	# Write out dictionary
	data = csv.DictWriter(out_f, fieldnames,
		                  delimiter=delimiter,
		                  lineterminator=lineterminator,
		                  extrasaction=extrasaction)
	data.writerows(dictrows)
	#data.writerows(DictUnicodeProxy(dictrows))
	out_f.close()

	with open(filename, 'r') as out_f:
		text = out_f.read()

	print "dictlist_to_csv: took %.2f seconds" %(time.time() - t1)
	return text
