import re
regex = re.compile(".*?\((.*?)\)")
import qshot.lib.edl.EDL as edl
from qshot.api import db
from qshot import odict
from qshot.lib.helpers import wordwrap


def strip_brackets(test_str):
    ret = ''
    skip1c = 0
    skip2c = 0
    for i in test_str:
        if i == '[':
            skip1c += 1
        elif i == '(':
            skip2c += 1
        elif i == ']' and skip1c > 0:
            skip1c -= 1
        elif i == ')'and skip2c > 0:
            skip2c -= 1
        elif skip1c == 0 and skip2c == 0:
            ret += i
    return ret

##x = "ewq[a [(b] ([c))]] This is a sentence. (once a day) [twice a day]"
##x = a(x)
##print x
##print repr(x)


cutlist = edl.EditList(r'N:\hakkebakke\editorial\publish\reel\hakkebakke v095 wholemovie.edl')
for c in cutlist:
	c.shotname = c.clip_name[:13]

cutlist2 = odict()
for c in cutlist:
	if c.shotname not in cutlist2:
		cutlist2[c.shotname] = c


shots = db.execute('SELECT code, dialogue, dialogue_english FROM Shot WHERE projectname="hakkebakke"')
shots = dict((s['code'],s) for s in shots)

i = 1
for shotname, cut in cutlist2.items():
	if shotname in shots\
	   and shots[shotname]['dialogue_english']:
		#text = re.findall(regex, shots[shotname]['dialogue_english'])
		text = strip_brackets(shots[shotname]['dialogue_english'])
		text =  wordwrap(text, 50)
		print """
{i}
{IN},000 --> {OUT},000
{dlg}""".format(i=i,
		        IN=(cut.edit_in - 86400)[:8],
		        OUT=(cut.edit_out - 86400)[:8],
		        dlg=text)


