#!/usr/bin/python
# -*- coding: utf-8-*-

import csv

##def unicode_csv_reader(utf8_data, dialect=csv.excel, **kwargs):
##    csv_reader = csv.reader(utf8_data, dialect=dialect, **kwargs)
##    for row in csv_reader:
##        yield [unicode(cell, 'utf-8') for cell in row]
##
##filename = "C:\Users\joju\Downloads\knerten4_takes.csv"
##reader = unicode_csv_reader(open(filename))
##rows = []
##for row in reader:
##    for i,x in enumerate(row):
##        row[i] = unicode(x).replace('#a', u'æ')\
##                           .replace('#A', u'Æ')\
##                           .replace('#o', u'ø')\
##                           .replace('#O', u'Ø')\
##                           .replace('#@', u'å')
##    rows.append(row)
##reader
#!/usr/bin/python
# -*- coding: utf-8-*-

import csv
import codecs
from qshot.lib.edl import t2f
from qshot.sql.model import Project, Take, Sequence
fileName = r"C:\qvisten_pipeline\qshot-dev\qshot\projects\knerten4\knerten4_takes.csv"

if __name__=='__main__':
    PRJ = Project.find_one(Project.code=='knerten4')
    with open(fileName,'r') as fileInput:
        rows = [x for x in csv.reader(fileInput)]
        headers = rows[0]
        rows = rows[1:]
        data = []
        for y, row in enumerate(rows[1:]):
            for i,x in enumerate(row):
                row[i] = unicode(x.replace(u'#a', u'æ')\
                                   .replace(u'#A', u'Æ')\
                                   .replace(u'#o', u'ø')\
                                   .replace(u'#O', u'Ø')\
                                   .replace(u'#@', u'å'))
            data.append(dict(zip(headers, row)))
            tags = data[-1]['Tag Text'].split(',')
            data[-1]['tagstr'] = '#'.join([x.strip() for x in tags])
        #headers = rows[0][0].split('\t')


    SEQS = {}
    for i, row in enumerate(data):#[21:30]:
        if row['Sequence'] not in SEQS:
            if row['Sequence']:
                SEQS[row['Sequence']] = Sequence(row['Sequence'],
                                                 project = PRJ)
            else:
                SEQS[row['Sequence']] = None

        cut_in  = t2f(row['Start'])
        cut_out = t2f(row['End'])
        take = Take(sg = row['Id'],
                    shoot_day    = row['Day'],
                    code         = row['Name'],
                    name         = 'q%s - s%s - t%s' % (row['Sequence'], row['Shot Name'], row['Take']),
                    #seqname     = row['Sequence'],
                    status       = 'omt' if 'vfx' not in row['tagstr'].lower() else 'rdy',
                    shotname     = row['Shot Name'],
                    takenum      = row['Take'],
                    description  = row['Take Notes'],
                    comment      = row['Shot Notes'],
                    cut_in       = cut_in,
                    cut_out      = cut_out,
                    cut_in_tc    = row['Start'],
                    cut_out_tc   = row['End'],
                    length_xsheet=cut_out-cut_in+1,
                    project      = PRJ,
                    tagstr       = row['tagstr'],
                    sequence     = SEQS[row['Sequence']])
        take.add_to_session()
        print i, take
    Take.commit()

    SEQS = Sequence.find(Sequence.projectname=='knerten4', joinedload='takes')
    for seq in SEQS:
        if all([t.status=='omt' for t in seq.takes]):
            print 'omit', seq
            seq.status = 'omt'
    Take.commit()
    print 'Done'

##    for row in rows:
##        for i,x in enumerate(row):
##            row[i] = x.encode('UTF-8')



# 2017 started this but ising ALE script
"""
#!/usr/bin/python
# -*- coding: utf-8-*-

import csv

##def unicode_csv_reader(utf8_data, dialect=csv.excel, **kwargs):
##    csv_reader = csv.reader(utf8_data, dialect=dialect, **kwargs)
##    for row in csv_reader:
##        yield [unicode(cell, 'utf-8') for cell in row]
##
##filename = "C:\Users\joju\Downloads\knerten4_takes.csv"
##reader = unicode_csv_reader(open(filename))
##rows = []
##for row in reader:
##    for i,x in enumerate(row):
##        row[i] = unicode(x).replace('#a', u'æ')\
##                           .replace('#A', u'Æ')\
##                           .replace('#o', u'ø')\
##                           .replace('#O', u'Ø')\
##                           .replace('#@', u'å')
##    rows.append(row)
##reader
#!/usr/bin/python
# -*- coding: utf-8-*-

import csv
import codecs
from qshot.lib.edl import t2f
from qshot import Path
#from qshot.sql.model import Project, Take, Sequence

fileName = r"n:\knerten4\editorial\qshot_import\Knerten Polfarer-utf.ale"
csv.register_dialect('ALE', delimiter='\t')

if __name__=='__main__':
	#PRJ = Project.find_one(Project.code=='knerten4')
	#with open(fileName,'r') as fileInput:
	lines = Path(fileName).lines()
	headers = lines[0].split('\t')
	data = []
	for line in lines[1:]:
		entries = line.split('\t')
		assert len(entries)==len(headers)
		#rows = [x for x in csv.reader(fileInput)]
		##headers = rows[0]
		##rows = rows[1:]
		##data = []
		##for y, row in enumerate(rows[1:]):
		##	for i,x in enumerate(row):
		##		row[i] = unicode(x.replace(u'#a', u'æ')\
		##						 .replace(u'#A', u'Æ')\
		##						 .replace(u'#o', u'ø')\
		##						 .replace(u'#O', u'Ø')\
		##						 .replace(u'#@', u'å'))
		data.append(dict(zip(headers, entries)))
		tags = data[-1]['Tags'].split(',')
		data[-1]['tagstr'] = '#'.join([x.strip() for x in tags])
		#headers = rows[0][0].split('\t')


	SEQS = {}
	for i, row in enumerate(data):#[21:30]:
		#if row['Sequence'] not in SEQS:
		#	if row['Sequence']:
		#		SEQS[row['Sequence']] = Sequence(row['Sequence'],
		#		                                 project = PRJ)
		#	else:
		#		SEQS[row['Sequence']] = None
        #
		cut_in  = t2f(row['Start'])
		cut_out = t2f(row['End'])
		take = Take(sg = row['Id'],
		            #shoot_day    = row['Day'],
		            code         = row['Name'],
		            name         = 'q%s - s%s - t%s' % (row['Sequence'], row['Shot Name'], row['Take']),
		            #seqname     = row['Sequence'],
		            status       = 'omt' if 'vfx' not in row['tagstr'].lower() else 'rdy',
		            shotname     = row['Shot Name'],
		            takenum      = row['Take'],
		            description  = row['Take Notes'],
		            comment      = row['Shot Notes'],
		            cut_in       = cut_in,
		            cut_out      = cut_out,
		            cut_in_tc    = row['Start'],
		            cut_out_tc   = row['End'],
		            length_xsheet=cut_out-cut_in+1,
		            project      = PRJ,
		            tagstr       = row['tagstr'],
		            sequence     = SEQS[row['Sequence']])
		take.add_to_session()
		print i, take
	Take.commit()

	SEQS = Sequence.find(Sequence.projectname=='knerten4', joinedload='takes')
	for seq in SEQS:
		if all([t.status=='omt' for t in seq.takes]):
			print 'omit', seq
			seq.status = 'omt'
	Take.commit()
	print 'Done'

##    for row in rows:
##        for i,x in enumerate(row):
##            row[i] = x.encode('UTF-8')

"""
