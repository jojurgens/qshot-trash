# -*- coding: utf-8-*-

PROPERTY_LIST_TEMPLATE = u"""
<!--<font style="font-size:16px; font-weight:bold">{title}</font> <tt>{{ slef }}</tt>-->
<table
 class="table table-bordered table-striped table-hover table-condensed"
 style="font-size:12px">
 {% for k, v in rows %}
    <tr>
      <td >{{ k }}</td>
      <td >{{ v }}</td>
    <tr>
    {% endfor %}
    </tr>
 </table>"""


def property_list(data, columns,
                  title='',  object_name='',
                  header_text='', footer_text=''):
	import jinja2
	rows = []
	for k in columns:
		rows.append((k, unicode(data[k])))

	html = jinja2.Environment().from_string(PROPERTY_LIST_TEMPLATE)
	html = html.render(rows=rows, title='CockSucker')
	return html





def import_animatic__ImportSequence(self):
	import jinja2
	template = """
<table class="table table-bordered table-striped table-hover table-condensed"
 style="font-size:12px">
    <tr>
{% for row in rows %}
    <tr>
	<td style="text-align:right; font-weight:bold">{{ row[0] }}</td>
	<td >{{ row[1] }}</td>
    </tr>
{% endfor %}
 </table>"""
	rows = []
	for k,v in self.__dict__.items():
		if k.startswith('_'):
			continue
		if hasattr(v, '_repr_object'):
			rows.append((k, v._repr_object(True)))
		else:
			rows.append((k,v))
	rows.sort()
	html = jinja2.Environment().from_string(LIST_TABLE_TEMPLATE)
	html = html.render(rows=rows)
	return html

LIST_TABLE_TEMPLATE = u"""
<!--<font style="font-size:16px; font-weight:bold">EditPaths</font> <tt>{{ slef }}</tt>-->
<table
 class="table table-bordered table-striped table-hover table-condensed"
 style="font-size:12px">
    <thead style="background: lightgreen">
    {% for h in headers %}
        <td><b>{{ h }}</b></td>
    {% endfor %}
    </thead>
    <tr>
{% for row in rows %}
    <tr>
    {% for v in row %}
        <td >{{ v }}</td>
    {% endfor %}
    </tr>
{% endfor %}
 </table>"""

LIST_TABLE_TEMPLATE_ROWCOLORS = u"""
<!--<font style="font-size:16px; font-weight:bold">EditPaths</font> <tt>{{ slef }}</tt>-->
<table
 class="table table-bordered table-striped table-hover table-condensed"
 style="font-size:12px">
    <thead style="background: lightgreen">
    {% for h in headers %}
        <td><b>{{ h }}</b></td>
    {% endfor %}
    </thead>
    <tr>
{% for row in rows %}
    <tr class={{ row.color }}>
    {% for k in columns %}
        <td >{{ row[k] }}</td>
    {% endfor %}
    </tr>
{% endfor %}
 </table>"""

def import_animatic__EditPath(self):
	import jinja2
	title = False
	header = True
	footer = None
	columns = 'key exists value'.split(' ')
	keys = sorted(self.__dict__.keys())
	rows = [(k, self.__dict__[k]) for k in keys]
##	for row in rows:
##		for k in ['animatic_name','edit_version',
##			if v is None:

##		for i, c in enumerate(self):
##			c = c.copy()
##			c.update(c['all_data'])
##			c['i'] = i
##			data.append([c[x] for x in columns])

	html = jinja2.Environment().from_string(LIST_TABLE_TEMPLATE)
	html = html.render(headers=['key','path','exists'],
	                   rows=self,
                       slef=self._repr_object(html=True))
	return html


def edl__EditList(self):
	import jinja2
	template = """
<table
 class="table table-bordered table-striped table-hover table-condensed"
 style="font-size:12px">
    <thead style="background: lightgreen">
    {% for h in headers %}
        <td><b>{{ h }}</b></td>
    {% endfor %}
    </thead>
    <tr>
{% for row in rows %}
    <tr>
    {% for v in row %}
        <td >{{ v }}</td>
    {% endfor %}
    </tr>
{% endfor %}
 </table>"""
	columns = ('number CODE clip_name edit_in edit_out edit_in_fr edit_out_fr '
	           'source_in source_out source_in_fr source_out_fr').split(' ')
	headers = ('num shot cut edit_in_tc edit_out_tc edit_in edit_out '
	           'source_in_tc source_out_tc source_in source_out').split(' ')
	data = []
	for i, cut in enumerate(self): # cut = self[0]
		data.append([cut[x] for x in columns])
		#data[-1][0] = i

	html = jinja2.Environment().from_string(template)
	html = html.render(headers=headers, rows=data)
	return html

def edl__Cut(self):
	import jinja2
	template = """
<table
 class="table table-bordered table-striped table-hover table-condensed"
 style="font-size:12px">
    <tr>
{% for row in rows %}
    <tr>
    {% for v in row %}
        <td >{{ v }}</td>
    {% endfor %}
    </tr>
{% endfor %}
 </table>"""
	#columns = 'key value'.split(' ')
	rows = []
	for k,v in self.__dict__.items():
		if hasattr(v, '_repr_object'):
			rows.append((k, v._repr_object(True)))
		else:
			rows.append((k,v))
	rows.sort()
	html = jinja2.Environment().from_string(template)
	html = html.render(rows=rows)
	return html



def entitylist(columns, data, show_headers=True, template=LIST_TABLE_TEMPLATE):
	import jinja2
	rows = []
	for entry in data:
		row = []
		for k in columns:
			v = entry[k]
			if hasattr(v, '_repr_object'):
				row.append(v._repr_object(True))
			else:
				row.append(v)
		rows.append(row)

	html = jinja2.Environment().from_string(LIST_TABLE_TEMPLATE)
	if show_headers:
		html = html.render(headers=columns, rows=rows)
	else:
		html = html.render(rows=rows)
	return html
