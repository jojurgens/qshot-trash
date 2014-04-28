#!/usr/bin/python
# -*- coding: utf-8-*-

import HTMLParser
from qshot.lib.qpath import Path

allow = 'abcdefghijklmnopqrstuvwxyz_.-0123456789'

convert = {
    u'Æ': '&AElig;',
    u'Ø': '&Oslash;',
    u'Å': '&Aring;',
    u'æ': '&aelig;',
    u'ø': '&oslash;',
    u'å': '&aring;'
}


def verify(dirs):
	names = []
	for p in dirs:	
		if p.isfile():
			continue
		if any([x.lower() not in allow for x in p.name]):
			name = ''.join([convert.get(x, x) for x in unicode(p.parent) + '/'])
			for x in p.name:
				#if x.lower() in u'æøå':
				#	name += '<font color=red>%s</font>' % convert[x, x)
				if x==' ':
					name += '<font color=red><b>&middot;</b></font>'
				elif x.lower() not in allow:
					name += '<font color=red>%s</font>' % convert.get(x, x)
				else:
					name += x
					
			names.append(name)
	return names

def shitfucker(drive):
	subdirs = []
	for p in Path(drive+':/').listdir():
		if p.name in ('ove', 'Kreativt Forum', 'Qvisten-Stills', 'Temp'):
			continue
		if p.name.startswith('Qvisten-'):
			continue
		if p.isdir():
			subdirs.extend(verify(p.listdir()))
	
	p_root = verify(Path(drive+':/').listdir())
	
	rootfolders = '\n<br>'.join(p_root)
	subfolders = '\n<br>'.join(subdirs)
	
	text = '''
<h4>Illegal folders on %(drive)s root </h4>

%(rootfolders)s
<hr>

<h4>Illegal project subfolders on %(drive)s:</h4>

%(subfolders)s


''' % locals()
	return text

if __name__=='__main__':
	text = shitfucker('P') + shitfucker('N') + shitfucker('Q')
	
	Path(Path(__file__).parent / 'fuckyeahs.html').write(text).startfile()
				
				
				
	

