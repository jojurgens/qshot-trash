###!/usr/bin/python
### -*- coding: utf-8-*-
##"""
##qshot/header_row=4;last_row=99;mapping=sequence:code,Scene Name:title,Time of Day:time_of_day;Characters:ignore,Props:ignore,Water Behaviour:water,
##"""
##
##import gspread
##from oauth2client.service_account import ServiceAccountCredentials
##
##scope = ['https://spreadsheets.google.com/feeds']
### qshot-633@crypto-truck-144011.iam.gserviceaccount.com
##credentials = ServiceAccountCredentials.from_json_keyfile_name('My Project-ddc9711e8e13.json', scope)
##
##gc = gspread.authorize(credentials)
##
##sh = gc.open("Elias - Sequences for Qshot").sheet1
##rows = sh.get_all_records(head=4)
###text = str(all_data)
##
##goog_seqs = dict((x['sequence'], x) for x in rows)
##
##
##from qshot.sql.model import Sequence
##qshot_seqs = dict((x.code, x) for x in Sequence.find(Sequence.projectname=='elias'))
##for seq, data in goog_seqs.items():
##	mapping = {
##	    'code': data['sequence'],
##	    'title': data['Scene Name'],
##	    'location': data['Location'],
##	    'time_of_day': data['Time of Day'],
##	    'water': data['Water Behaviour'],
##	    'mood': data['Mood']}
##	print mapping
##	qs_seq = qshot_seqs.get(data['sequence'])
##	if qs_seq:
##		for k,v in mapping.items():
##			qs_seq[k] = v
##Sequence.commit()
##
##qshot_seqs
##
####ass = Asset.find_one(Asset.id==7050)
####ass.description = all_data[1]['Mood']
####ass.commit()
####
########headers = all_data[3]
########rows = []
########for i, row in enumerate(all_data[5:]):
########	row = [x.decode('utf8') for x in row]
########	rows.append(dict(zip(headers, row)))
######
####for piss in all_data:
####	for k,v in piss.items():
####		OE = u'ø'
####		piss[k] = v.encode('utf-8')
######from qshot import Path
######import pprint
######print pprint.pformat(all_data)
######f = r'c:\qvisten_pipeline\qshot-dev\qshot\apps\csv_import\goog.txt'
######Path(r'c:\qvisten_pipeline\qshot-dev\qshot\apps\csv_import\goog.txt').write(unicode(all_data))
######import codecs
######f = codecs.open('myfile', 'w', encoding='utf-8')
####
####text = unicode(all_data).decode('utf8')
####from bs4 import dammit
####u = dammit.UnicodeDammit(text, ['utf8']).unicode_markup
####print u
####u