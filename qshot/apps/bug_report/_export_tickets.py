#!/usr/bin/python
# -*- coding: utf-8-*-

from qshot.sql.model import Note

notes = Note.find(Note.type=='bug', Note.author=='alvaro', Note.closed==True)
notes

print '"subject","content"'

for n in notes:
	subject = n.subject.replace('qShot:','').replace('Qshot:','').strip()
	if subject=='Left outer join queries':
		continue
	#print '-- %s' % subject
	content = n.created_at.strftime('%Y-%m-%d')

	if n.content:
		content += u' - ' + n.content.split('------')[0].strip().replace('<br>','\n')
		content = content.split('<br><hr><br>')[0].strip().replace('\t','    ').replace('\n','\\n')
		#if content:
		#	print content
	print '"%s","%s"' % (subject, content)
	#print '-'*151