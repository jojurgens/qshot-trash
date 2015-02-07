import time
import re
import qshot.sql.model as m
from qshot.api.query_helpers import *


def get_next_shotnumber(shots, insert_after=None):
	if not shots:
		return 1
	import qconfig.naming as nm
	nm.shotnum(shots[-1])
	if not insert_after:
		shotnum = nm.shotnum(shots[-1])
		shotnum = int(str(shotnum).split('.')[0]) + 1
		return shotnum


def get_insert_shotnums(num_shots, insert_after, insert_before):
	import qconfig.naming as nm
	start = nm.shotnum(insert_after) + 1
	end = nm.shotnum(insert_before) - 1
	if not insert_after:
		shotnum = nm.shotnum(shots[-1])
		shotnum = int(str(shotnum).split('.')[0]) + 1
		return shotnum


def expand_shotname(text):
	try:
		chunks = text.split('%')
		for i, chunk in enumerate(chunks): # chunk = chunks[0] # and ('q' in chunk or 's' in chunk)\
			if all([x in 'qs.0123456789' for x in chunk])\
			   and len([x for x in re.finditer(chunk, 'q')]) <= 1\
			   and len([x for x in re.finditer(chunk, 's')]) <=1\
			   and any([x in '01234567890' for x in chunk]):

				if 'q' in chunk and 's' in chunk and chunk.startswith('q'):
					seq = chunk.split('q')[1].split('s')[0]
					shot = chunk.split('s')[1]
					chunks[i] = 'q%03d.0_s%03d.0' % (int(seq), int(shot))
				elif chunk.startswith('q'):
					chunks[i] = 'q%03d.0' % (int(chunk[1:]))
				elif chunk.startswith('s'):
					chunks[i] = 's%03d.0' % (int(chunk[1:]))
	except Exception as err:
		print 'Error: expand_shotname -', err
		return text

	return '%'.join(chunks)