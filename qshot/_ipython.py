# -*- coding: utf-8-*-

# Some of this may be outdated

PROPERTY_LIST_TEMPLATE = u"""
PROPERTY_LIST_TEMPLATE
<!--<font style="font-size:16px; font-weight:bold">{title}</font> <tt>{{ slef }}</tt>-->
<table
 width={{ width }}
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
                  header_text='', footer_text='', width='666px'):
	import jinja2
	rows = []
	for k in columns:
		rows.append((k, unicode(data[k])))

	html = jinja2.Environment().from_string(PROPERTY_LIST_TEMPLATE)
	html = html.render(rows=rows, width=width, title='CockSucker')
	return html


def import_animatic__ImportSequence(self):
	import jinja2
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
<!-- qshot._ipython.LIST_TABLE_TEMPLATE -->
<table
 class="table table-bordered table-striped table-hover table-condensed"
 style="font-size:12px; width={{width}}">
    <thead style="background: lightgreen">
    {% for h in headers %}
        <td><b>{{ h }}</b></td>
    {% endfor %}
    </thead>
    <tr>
{% for row in rows %}
    <tr>
    {% for v in row %}
        <td>{{ v }}</td>
    {% endfor %}
    </tr>
{% endfor %}
 </table>
"""
##.rTable {
##  	display: table;
##  	width: 100%;
##}
##.rTableRow {
##  	display: table-row;
##}
##.rTableHeading {
##  	display: table-header-group;
##  	background-color: #ddd;
##}
##.rTableCell, .rTableCell1, .rTableHead, .rTableHead1 {
##  	display: table-cell;
##  	padding: 3px 10px;
##  	border: 1px solid #999999;
##}
##.rTableHead1, .rTableCell1{
##    width:100px;
##    color:blue;
##}
##.rTableHeading {
##  	display: table-header-group;
##  	background-color: #ddd;
##  	font-weight: bold;
##}
##.rTableFoot {
##  	display: table-footer-group;
##  	font-weight: bold;
##  	background-color: #ddd;
##}
##.rTableBody {
##  	display: table-row-group;
##}
##
##</style>
##
##<div class="rTable">
##<div class="rTableRow">
##<div class="rTableHead1"><strong>Name</strong></div>
##<div class="rTableHead"><span style="font-weight: bold;">Telephone</span></div>
##</div>
##<div class="rTableRow">
##<div class="rTableCell1">John</div>
##<div class="rTableCell"><a href="tel:0123456785">0123 456 785</a></div>
##</div>
##<div class="rTableRow">
##<div class="rTableCell1">Cassie</div>
##<div class="rTableCell"><a href="tel:9876532432">9876 532 432</a></div>
##</div>
##</div>

LIST_TABLE_TEMPLATE_ROWCOLORS = u"""
<tt>qshot._ipython.LIST_TABLE_TEMPLATE_ROWCOLORS</tt>
<!--qshot._ipython.LIST_TABLE_TEMPLATE_ROWCOLORS-->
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
<!--qshot._ipython.edl__EditList()-->
<table
 class="table table-bordered table-striped table-hover"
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
        <td style="overflow-wrap: break-word;">{{ v }}</td>
    {% endfor %}
    </tr>
{% endfor %}
 </table>"""
	# td style="word-wrap: break-word"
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
<!--qshot._ipython.edl__Cut()-->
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


def entitylist_html(self, header='', footer='',
                    columns=None, append_columns=None, insert_columns=None):
	"""Pretty print html of EntityList children in Jupyter. Not sure if is still
	needed or if it overlaps with the above `entitylist` function"""
	##if not _qshot.IPYTHON['repr_html']:
	##	return '<pre>X%sX</pre>' % '\n'.join(map(str, self.data))
	import jinja2
##<style>
##  bikkja {font-size: 10px} #responsive
##  tr.even{background: #yellow}
##  tr.odd {background: #f3f3f3}
##</style>
	template = """
<!--qshot._ipython.entitylist_html()-->
<table
 class="table table-bordered table-striped table-hover table-condensed"
 style="font-size:12px">
    <thead style="background: lightgreen">
    {% for h in headers %}
        <td><b>{{ h }}</b></td>
    {% endfor %}
    </thead>
    <tr>
{% for entity in entities %}
    <tr>
    {% for v in entity %}
        <td >{{ v }}</td>
    {% endfor %}
    </tr>
{% endfor %}
 </table>"""
	template = header + template + footer
	#data = [ dict(zip(headers, [entity[h] for h in headers])) for entity in self]
	columns = columns or self._repr_columns[:]
	if append_columns:
		columns.extend(append_columns)
	if insert_columns:
		index = insert_columns[0]
		columns = columns[:index] + insert_columns[1] + columns[index:]
	data = [x.__dict__.copy() for x in self]

	# hacks
	if 'project' in columns:
		for x in data:
			x['project'] = '%s - <font size=grey>%s</font>' % (x['projectname'],x['project_id'])
	if 'sequence' in columns:
		for x in data:
			x['sequence'] = '%s - <font size=grey>%s</font>' % (x['seqname'],x['sequence_id'])

	data = [ [entity[h] for h in columns] for entity in data]
	html = jinja2.Environment().from_string(template)
	html = html.render(headers=columns, entities=data)
	return html
##		import qshot.lib.prettytable as prtable
##		headers = ["id", "code", "projectname"]
##		if r'C:\qvisten_pipeline\qshot-dev\docs_api_build' not in sys.path:
##			sys.path.append(r'C:\qvisten_pipeline\qshot-dev\docs_api_build')
##		import tabulate
##		html = tabulate.tabulate([x.__dict__ for x in self], headers)
##		return html

##		tabledata = [[row[k] for k in headers]
##				     for row in self]
##		from qshot.lib.prettytable import PrettyTable
##		table = PrettyTable(headers)
##		for h in headers:
##			table.align[h] = 'l'
##		for row in users:
##			table.add_row([row[k] for k in headers])
##		print table
##
##		return "<h1>" + self.text + "</h1>"

