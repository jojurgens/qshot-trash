#!/usr/bin/env python

"""
 Converts xml to python objects. The only method you need to call is parse()

 Partially inspired by xml2obj (http://code.activestate.com/recipes/149368-xml2obj/)

 Author: Christian Stefanescu (http://0chris.com)

 License: MIT License - http://www.opensource.org/licenses/mit-license.php
"""

import os
from xml.sax import make_parser, handler
try:
    from StringIO import StringIO
except ImportError:
    from io import StringIO
try:
    from types import StringTypes
    is_string = lambda x: isinstance(x, StringTypes)
except ImportError:
    is_string = lambda x: isinstance(x, str)

__version__ = '1.1.0'


class Element(object):
    """
    Representation of an XML element.
    """
    def __init__(self, name, attributes):
        self._name = name
        self._attributes = attributes
        self.children = []
        self.is_root = False
        self.cdata = ''

    def add_child(self, element):
        self.children.append(element)

    def add_cdata(self, cdata):
        self.cdata = self.cdata + cdata

    def get_attribute(self, key):
        return self._attributes.get(key)

    def get_elements(self, name=None):
        if name:
            return [e for e in self.children if e._name == name]
        else:
            return self.children

    def __getitem__(self, key):
        return self.get_attribute(key)

    def __getattr__(self, key):
        matching_children = [x for x in self.children if x._name == key]
        if matching_children:
            if len(matching_children) == 1:
                self.__dict__[key] = matching_children[0]
                return matching_children[0]
            else:
                self.__dict__[key] = matching_children
                return matching_children
        else:
            raise IndexError('Unknown key <%s>' % key)

    def __iter__(self):
        yield self

    def __str__(self):
        return (
            "Element <%s> with attributes %s, children %s and cdata %s" %
            (self._name, self._attributes, self.children, self.cdata)
        )

    def __repr__(self):
        return (
            "Element(name = %s, attributes = %s, cdata = %s)" %
            (self._name, self._attributes, self.cdata)
        )

    def __nonzero__(self):
        return self.is_root or self._name is not None

    def __eq__(self, val):
        return self.cdata == val

    def __dir__(self):
        children_names = [x._name for x in self.children]
        return children_names

    def __len__(self):
        return len(self.children)


class Handler(handler.ContentHandler):
    """
    SAX handler which creates the Python object structure out of ``Element``s
    """
    def __init__(self):
        self.root = Element(None, None)
        self.root.is_root = True
        self.elements = []

    def startElement(self, name, attributes):
        name = name.replace('-', '_')
        name = name.replace('.', '_')
        name = name.replace(':', '_')
        attrs = dict()
        for k, v in attributes.items():
            attrs[k] = v
        element = Element(name, attrs)
        if len(self.elements) > 0:
            self.elements[-1].add_child(element)
        else:
            self.root.add_child(element)
        self.elements.append(element)

    def endElement(self, name):
        self.elements.pop()

    def characters(self, cdata):
        self.elements[-1].add_cdata(cdata)


def parse(filename):
    """
    Interprets the given string as a filename, URL or XML data string,
    parses it and returns a Python object which represents the given
    document.

    Raises ``ValueError`` if the argument is None / empty string.

    Raises ``xml.sax.SAXParseException`` if something goes wrong
    during parsing.s
    """
    if (
        filename is None
        or (is_string(filename) and filename.strip()) == ''
    ):
        raise ValueError('parse() takes a filename, URL or XML string')
    parser = make_parser()
    sax_handler = Handler()
    parser.setContentHandler(sax_handler)
    if is_string(filename) and (os.path.exists(filename) or is_url(filename)):
        parser.parse(filename)
    else:
        if hasattr(filename, 'read'):
            parser.parse(filename)
        else:
            parser.parse(StringIO(filename))

    return sax_handler.root


def is_url(string):
    try:
        return string.startswith('http://') or string.startswith('https://')
    except:
        return False


def extract(xmlfile):
    from qshot import Path
    xmlfile = Path(xmlfile)
    text = xmlfile.read()
    tree = parse(text)

    def extract_node(node, data):
        used_names = {}
        data = node._attributes
        for child in node.children:
            name = child._name
            if name in ('scen_channels', 'scen_stereoSetup', 'scen_xsheetColumn',
                        'scen_dmx3Setup', 'scen_mocoSetup'):
                continue
            if name=='scen_edl':
                data['edl'] = []
                for c in child.children:
                    data['edl'].append([int(c['file']), int(c['vframe'])])
                continue

            if name == 'scen_cameraSettings':
                if child._attributes['camera']==u"UScreenCapture":
                    continue
            #    name = 'cameraSettings (%s)' % child._attributes['camera']
            elif name == 'scen_pass':
                name = child._attributes['name']#'scen_pass (%s)' % child._attributes['name']
            elif name=='scen_edl':
                name = 'edl'
            if name in data:
                used_names.setdefault(name, 0)
                used_names[name] += 1
                name = '%s (%i)' % (name, used_names[name])

            extracted = extract_node(child, {})

            if not extracted:
                continue
            if sorted(extracted.keys()) == [u'property', u'value']:
                if extracted['property'] in ('External Flash', 'color', 'Picture Style',):
                    continue
                data[extracted['property']] = extracted['value']
                #print  extracted['property'], extracted['value']
            else:
                name = name.replace('scen_','')
                if name == 'cameraSettings':
                    # there may be some fringe cases where multiple cameras are used
                    data.setdefault(name, [])
                    data[name].append(extracted)
                elif name in data:
                    data[name].update(extracted)
                else:
                    data[name] = extracted

        return data


    data = extract_node(tree.children[0], {})
    data['scene'] = {}
    for k, v in data.items():
        if isinstance(v, basestring):
            data['scene'][k] = data.pop(k)

    def clean(item):
        for k, v in item.items():
            k = str(k)
            if v=='true':
                item[k] = True
            elif v=='false':
                item[k] = False
            elif isinstance(v, dict):
                item[k] = clean(v)
            elif isinstance(v, list):
                item[k] = v
            elif v and isinstance(v, basestring):
                if all([x.isdigit() for x in v]):
                    item[k] = int(v)
                else:
                    item[k] = str(v)
            else:
                item[k] = str(v)
##                elif all([x.isdigit() for x in v.replace('.','')]):
##                    item[k] = round(float(v), len(v.split('.')[1]))
        return item

    data = clean(data)
    data['xml'] = {
        'path': xmlfile.str,
        'created': xmlfile.created().str,
        'modified': xmlfile.modified().str,
        'text': text
    }
    return data



if __name__=='__main__':
    import time
    tm = time.time()
    data = extract(r'N:/solan2/footage/q002.0/takes/q002-0_s001-0.dgn/q002-0_s001-0_Take_anim1-t6/take.xml')
    tm = round(time.time()-tm, 3)
    import pprint
    print pprint.pformat(data)
    print tm