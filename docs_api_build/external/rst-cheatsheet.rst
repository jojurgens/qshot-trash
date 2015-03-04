Rst CheatSheet
====================================


.. role:: small

Date Formatting (``strfime`` and ``strptime``)
----------------------------------------------


+-----------+--------------------------------+------------------------+-------+
| Directive | Meaning                        | Example                | Notes |
+===========+================================+========================+=======+
| ``%a``    | Weekday as locale's            || Sun, Mon, ..., Sat    | \(1)  |
|           | abbreviated name.              |  (en_US);              |       |
|           |                                || So, Mo, ..., Sa       |       |
|           |                                |  (de_DE)               |       |
+-----------+--------------------------------+------------------------+-------+
| ``%A``    | Weekday as locale's full name. || Sunday, Monday, ...,  | \(1)  |
|           |                                |  Saturday (en_US);     |       |
|           |                                || Sonntag, Montag, ..., |       |
|           |                                |  Samstag (de_DE)       |       |
+-----------+--------------------------------+------------------------+-------+
| ``%w``    | Weekday as a decimal number,   | 0, 1, ..., 6           |       |
|           | where 0 is Sunday and 6 is     |                        |       |
|           | Saturday.                      |                        |       |
+-----------+--------------------------------+------------------------+-------+
| ``%d``    | Day of the month as a          | 01, 02, ..., 31        |       |
|           | zero-padded decimal number.    |                        |       |
+-----------+--------------------------------+------------------------+-------+
| ``%b``    | Month as locale's abbreviated  || Jan, Feb, ..., Dec    | \(1)  |
|           | name.                          |  (en_US);              |       |
|           |                                || Jan, Feb, ..., Dez    |       |
|           |                                |  (de_DE)               |       |
+-----------+--------------------------------+------------------------+-------+
| ``%B``    | Month as locale's full name.   || January, February,    | \(1)  |
|           |                                |  ..., December (en_US);|       |
|           |                                || Januar, Februar, ..., |       |
|           |                                |  Dezember (de_DE)      |       |
+-----------+--------------------------------+------------------------+-------+
| ``%m``    | Month as a zero-padded         | 01, 02, ..., 12        |       |
|           | decimal number.                |                        |       |
+-----------+--------------------------------+------------------------+-------+
| ``%y``    | Year without century as a      | 00, 01, ..., 99        |       |
|           | zero-padded decimal number.    |                        |       |
+-----------+--------------------------------+------------------------+-------+
| ``%Y``    | Year with century as a decimal | 1970, 1988, 2001, 2013 |       |
|           | number.                        |                        |       |
+-----------+--------------------------------+------------------------+-------+
| ``%H``    | Hour (24-hour clock) as a      | 00, 01, ..., 23        |       |
|           | zero-padded decimal number.    |                        |       |
+-----------+--------------------------------+------------------------+-------+
| ``%I``    | Hour (12-hour clock) as a      | 01, 02, ..., 12        |       |
|           | zero-padded decimal number.    |                        |       |
+-----------+--------------------------------+------------------------+-------+
| ``%p``    | Locale's equivalent of either  || AM, PM (en_US);       | \(1), |
|           | AM or PM.                      || am, pm (de_DE)        | \(2)  |
+-----------+--------------------------------+------------------------+-------+
| ``%M``    | Minute as a zero-padded        | 00, 01, ..., 59        |       |
|           | decimal number.                |                        |       |
+-----------+--------------------------------+------------------------+-------+
| ``%S``    | Second as a zero-padded        | 00, 01, ..., 59        | \(3)  |
|           | decimal number.                |                        |       |
+-----------+--------------------------------+------------------------+-------+
| ``%f``    | Microsecond as a decimal       | 000000, 000001, ...,   | \(4)  |
|           | number, zero-padded on the     | 999999                 |       |
|           | left.                          |                        |       |
+-----------+--------------------------------+------------------------+-------+
| ``%z``    | UTC offset in the form +HHMM   | (empty), +0000, -0400, | \(5)  |
|           | or -HHMM (empty string if the  | +1030                  |       |
|           | the object is naive).          |                        |       |
+-----------+--------------------------------+------------------------+-------+
| ``%Z``    | Time zone name (empty string   | (empty), UTC, EST, CST |       |
|           | if the object is naive).       |                        |       |
+-----------+--------------------------------+------------------------+-------+
| ``%j``    | Day of the year as a           | 001, 002, ..., 366     |       |
|           | zero-padded decimal number.    |                        |       |
+-----------+--------------------------------+------------------------+-------+
| ``%U``    | Week number of the year        | 00, 01, ..., 53        | \(6)  |
|           | (Sunday as the first day of    |                        |       |
|           | the week) as a zero padded     |                        |       |
|           | decimal number. All days in a  |                        |       |
|           | new year preceding the first   |                        |       |
|           | Sunday are considered to be in |                        |       |
|           | week 0.                        |                        |       |
+-----------+--------------------------------+------------------------+-------+
| ``%W``    | Week number of the year        | 00, 01, ..., 53        | \(6)  |
|           | (Monday as the first day of    |                        |       |
|           | the week) as a decimal number. |                        |       |
|           | All days in a new year         |                        |       |
|           | preceding the first Monday     |                        |       |
|           | are considered to be in        |                        |       |
|           | week 0.                        |                        |       |
+-----------+--------------------------------+------------------------+-------+
| ``%c``    | Locale's appropriate date and  || Tue Aug 16 21:30:00   | \(1)  |
|           | time representation.           |  1988 (en_US);         |       |
|           |                                || Di 16 Aug 21:30:00    |       |
|           |                                |  1988 (de_DE)          |       |
+-----------+--------------------------------+------------------------+-------+
| ``%x``    | Locale's appropriate date      || 08/16/88 (None);      | \(1)  |
|           | representation.                || 08/16/1988 (en_US);   |       |
|           |                                || 16.08.1988 (de_DE)    |       |
+-----------+--------------------------------+------------------------+-------+
| ``%X``    | Locale's appropriate time      || 21:30:00 (en_US);     | \(1)  |
|           | representation.                || 21:30:00 (de_DE)      |       |
+-----------+--------------------------------+------------------------+-------+
| ``%%``    | A literal ``'%'`` character.   | %                      |       |
+-----------+--------------------------------+------------------------+-------+


Inline Markup
-------------

Inline markup allows words and phrases within text to have character styles (like italics and boldface) and functionality (like hyperlinks).

+----------------------------------------------------------+------------------------------------------------+
| ::                                                       |                                                |
|                                                          |                                                |
|    *emphasis*                                            | *emphasis*                                     |
+----------------------------------------------------------+------------------------------------------------+
| ::                                                       |                                                |
|                                                          |                                                |
|    **strong emphasis**                                   | **strong emphasis**                            |
+----------------------------------------------------------+------------------------------------------------+
| ::                                                       | The rendering and meaning of interpreted text  |
|                                                          | is domain- or application-dependent.           |
|    `interpreted text`                                    |                                                |
+----------------------------------------------------------+------------------------------------------------+
| ::                                                       |                                                |
|                                                          |                                                |
|    ``inline literal``                                    | ``inline literal``                             |
+----------------------------------------------------------+------------------------------------------------+
| ::                                                       |                                                |
|                                                          |                                                |
|    reference_                                            | reference_                                     |
+----------------------------------------------------------+------------------------------------------------+
| ::                                                       |                                                |
|                                                          |                                                |
|    `phrase reference`_                                   | `phrase reference`_                            |
+----------------------------------------------------------+------------------------------------------------+
| ::                                                       |                                                |
|                                                          |                                                |
|    anonymous__                                           | anonymous__                                    |
+----------------------------------------------------------+------------------------------------------------+
| ::                                                       |                                                |
|                                                          |                                                |
|    _`inline internal target`                             | _`inline internal target`                      |
+----------------------------------------------------------+------------------------------------------------+
| ::                                                       | The result is substituted in from the          |
|                                                          | substitution definition.                       |
|    |substitution reference|                              |                                                |
+----------------------------------------------------------+------------------------------------------------+
| ::                                                       |                                                |
|                                                          |                                                |
|    footnote reference [1]_                               | footnote reference [1]_                        |
+----------------------------------------------------------+------------------------------------------------+
| ::                                                       |                                                |
|                                                          |                                                |
|    citation reference [CIT2002]_                         | citation reference [CIT2002]_                  |
+----------------------------------------------------------+------------------------------------------------+
| ::                                                       |                                                |
|                                                          |                                                |
|    http://docutils.sf.net/                               | http://docutils.sf.net/                        |
+----------------------------------------------------------+------------------------------------------------+

__ http://docutils.sourceforge.net/docs/user/rst/quickref.html#hyperlink-targets

.. _reference: http://docutils.sourceforge.net/docs/user/rst/quickref.html#hyperlink-targets

.. _phrase reference: http://docutils.sourceforge.net/docs/user/rst/quickref.html#hyperlink-targets

Escaping with Backslashes
-------------------------

reStructuredText uses backslashes ("\") to override the special meaning given to markup characters and get
the literal characters themselves. To get a literal backslash, use an escaped backslash ("\\"). For example:

+----------------------------------------------------------+------------------------------------------------+
| ::                                                       |                                                |
|                                                          |                                                |
|    *escape* ``with`` "\"                                 | *escape* ``with`` "\"                          |
+----------------------------------------------------------+------------------------------------------------+
| ::                                                       |                                                |
|                                                          |                                                |
|    \*escape* \``with`` "\\"                              | \*escape* \``with`` "\\"                       |
+----------------------------------------------------------+------------------------------------------------+

Lists
-----

+----------------------------------------------------------+------------------------------------------------------+
| ::                                                       |                                                      |
|                                                          |                                                      |
|    - This is item 1. A blank line before the first       |    - This is item 1. A blank line before the first   |
|      and last items is required.                         |      and last items is required.                     |
|    - This is item 2                                      |    - This is item 2                                  |
|                                                          |                                                      |
|    - Item 3: blank lines between items are optional.     |    - Item 3: blank lines between items are optional. |
|    - Item 4: Bullets are "-", "*" or "+".                |    - Item 4: Bullets are "-", "*" or "+".            |
|      Continuing text must be aligned after the bullet    |      Continuing text must be aligned after the bullet|
|      and whitespace.                                     |      and whitespace.                                 |
+----------------------------------------------------------+------------------------------------------------------+
| ::                                                       |                                                      |
|                                                          |                                                      |
|    3. This is the first item                             |    3. This is the first item                         |
|    4. This is the second item                            |    4. This is the second item                        |
|    5. Enumerators are arabic numbers,                    |    5. Enumerators are arabic numbers,                |
|       single letters, or roman numerals                  |       single letters, or roman numerals              |
|    6. List items should be sequentially                  |    6. List items should be sequentially              |
|       numbered, but need not start at 1                  |       numbered, but need not start at 1              |
|       (although not all formatters will                  |       (although not all formatters will              |
|       honour the first index).                           |       honour the first index).                       |
|    #. This item is auto-enumerated                       |    #. This item is auto-enumerated                   |
+----------------------------------------------------------+------------------------------------------------------+
| ::                                                       |                                                      |
|                                                          |                                                      |
|    what                                                  |    what                                              |
|      Definition lists associate a term with              |      Definition lists associate a term with          |
|      a definition.                                       |      a definition.                                   |
|                                                          |                                                      |
|    how                                                   |    how                                               |
|      The term is a one-line phrase, and the              |      The term is a one-line phrase, and the          |
|      definition is one or more paragraphs or             |      definition is one or more paragraphs or         |
|      body elements, indented relative to the             |      body elements, indented relative to the         |
|      term. Blank lines are not allowed                   |      term. Blank lines are not allowed               |
|      between term and definition.                        |      between term and definition.                    |
+----------------------------------------------------------+------------------------------------------------------+
| ::                                                       |                                                      |
|                                                          |                                                      |
|    :Authors:                                             |    :Authors:                                         |
|        Tony J. (Tibs) Ibbs,                              |        Tony J. (Tibs) Ibbs,                          |
|        David Goodger                                     |        David Goodger                                 |
|                                                          |                                                      |
|        (and sundry other good-natured folks)             |        (and sundry other good-natured folks)         |
|                                                          |                                                      |
|    :Version: 1.0 of 2001/08/08                           |    :Version: 1.0 of 2001/08/08                       |
|    :Dedication: To my father.                            |    :Dedication: To my father.                        |
+----------------------------------------------------------+------------------------------------------------------+
| ::                                                       |                                                      |
|                                                          |                                                      |
|    -a            command-line option "a"                 |    -a            command-line option "a"             |
|    -b file       options can have arguments              |    -b file       options can have arguments          |
|                  and long descriptions                   |                  and long descriptions               |
|    --long        options can be long also                |    --long        options can be long also            |
|    --input=file  long options can also have              |    --input=file  long options can also have          |
|                  arguments                               |                  arguments                           |
|    /V            DOS/VMS-style options too               |    /V            DOS/VMS-style options too           |
+----------------------------------------------------------+------------------------------------------------------+

.. raw:: pdf

   Spacer 0 4

Section Structure
-----------------

+----------------------------------------------------------+--------------------------------------------------------+
| ::                                                       |                                                        |
|                                                          |   .. class:: faketitle                                 |
|    Title                                                 |                                                        |
|    =====                                                 |   Title                                                |
|                                                          |                                                        |
|    Titles are underlined (or over- and underlined) with  |   Titles are underlined (or over- and underlined) with |
|    a nonalphanumeric character at least as long as the   |   a nonalphanumeric character at least as long as the  |
|    text.                                                 |   text.                                                |
|                                                          |                                                        |
|    A lone top-level section is lifted up to be the       |   A lone top-level section is lifted up to be the      |
|    document's title                                      |   document's title                                     |
|                                                          |                                                        |
+----------------------------------------------------------+--------------------------------------------------------+

Blocks
------

+---------------------------------------------------------------+------------------------------------------------------+
| ::                                                            |                                                      |
|                                                               |                                                      |
|    This is a paragraph.                                       | This is a paragraph.                                 |
|                                                               |                                                      |
|    Paragraphs line up at their left edges, and are            | Paragraphs line up at their left                     |
|    normally separated by blank lines.                         | edges, and are normally separated                    |
|                                                               | by blank lines.                                      |
+---------------------------------------------------------------+------------------------------------------------------+
| ::                                                            |                                                      |
|                                                               |                                                      |
|    A paragraph containing only two colons indicates           |    A paragraph containing only two colons            |
|    the following indented or quoted text is a literal         |    indicates that the following indented             |
|    block or quoted text is a literal block.                   |    or quoted text is a literal block.                |
|                                                               |                                                      |
|    ::                                                         |    ::                                                |
|                                                               |                                                      |
|      Whitespace, newlines, blank lines, and  all kinds of     |      Whitespace, newlines, blank lines, and          |
|      markup (like *this* or \this) is preserved here.         |      all kinds of markup (like *this* or             |
|                                                               |      \this) is preserved by literal blocks.          |
|    You can also tack the ``::`` at the end of a               |                                                      |
|    paragraph::                                                |    You can also tack the ``::`` at the end of a      |
|                                                               |    paragraph::                                       |
|       It's very convenient to use this form.                  |                                                      |
|                                                               |      It's very convenient to use this form.          |
|    Per-line quoting can also be used for unindented           |                                                      |
|    blocks::                                                   |    Per-line quoting can also be used for             |
|                                                               |    unindented blocks::                               |
|    > Useful for quotes from email and                         |                                                      |
|    > for Haskell literate programming.                        |    > Useful for quotes from email and                |
|                                                               |    > for Haskell literate programming.               |
+---------------------------------------------------------------+------------------------------------------------------+
| ::                                                            |                                                      |
|                                                               |                                                      |
|    | Line blocks are useful for addresses,                    |    | Line blocks are useful for addresses,           |
|    | verse, and adornment-free lists.                         |    | verse, and adornment-free lists.                |
|    |                                                          |    |                                                 |
|    | Each new line begins with a                              |    | Each new line begins with a                     |
|    | vertical bar ("|").                                      |    | vertical bar ("|").                             |
|    |     Line breaks and initial indents                      |    |     Line breaks and initial indents             |
|    |     are preserved.                                       |    |     are preserved.                              |
|    | Continuation lines are wrapped                           |    | Continuation lines are wrapped                  |
|      portions of long lines; they begin                       |      portions of long lines; they begin              |
|      with spaces in place of vertical bars.                   |      with spaces in place of vertical bars.          |
+---------------------------------------------------------------+------------------------------------------------------+
| ::                                                            |                                                      |
|                                                               |                                                      |
|   Block quotes are just:                                      |   Block quotes are just:                             |
|                                                               |                                                      |
|       Indented paragraphs,                                    |       Indented paragraphs,                           |
|                                                               |                                                      |
|           and they may nest.                                  |           and they may nest.                         |
+---------------------------------------------------------------+------------------------------------------------------+
| ::                                                            |                                                      |
|                                                               |                                                      |
|   Doctest blocks are interactive                              |   Doctest blocks are interactive                     |
|   Python sessions. They begin with                            |   Python sessions. They begin with                   |
|   "``>>>``" and end with a blank line.                        |   "``>>>``" and end with a blank line.               |
|                                                               |                                                      |
|   >>> print "This is a doctest block."                        |   >>> print "This is a doctest block."               |
|   This is a doctest block.                                    |   This is a doctest block.                           |
+---------------------------------------------------------------+------------------------------------------------------+
| ::                                                            |                                                      |
|                                                               |                                                      |
|   A transition marker is a horizontal line                    |   A transition marker is a horizontal line           |
|   of 4 or more repeated punctuation                           |   of 4 or more repeated punctuation                  |
|   characters.                                                 |   characters.                                        |
|                                                               |                                                      |
|   ------------                                                |   .. class:: faketrans                               |
|                                                               |                                                      |
|   A transition should not begin or end a                      |   +-----------+                                      |
|   section or document, nor should two                         |   |           |                                      |
|   transitions be immediately adjacent.                        |   +-----------+                                      |
|                                                               |                                                      |
|                                                               |                                                      |
|                                                               |   A transition should not begin or end a             |
|                                                               |   section or document, nor should two                |
|                                                               |   transitions be immediately adjacent.               |
+---------------------------------------------------------------+------------------------------------------------------+

.. raw:: pdf

   PageBreak

Tables
------

There are two syntaxes for tables in reStructuredText. Grid tables are complete but cumbersome to create. Simple
tables are easy to create but limited (no row spans, etc.).

+---------------------------------------------------------------+------------------------------------------------------+
| ::                                                            |                                                      |
|                                                               |   .. class:: exampletable1                           |
|                                                               |                                                      |
|   +------------+------------+-----------+                     |   +------------+------------+-----------+            |
|   | Header 1   | Header 2   | Header 3  |                     |   | Header 1   | Header 2   | Header 3  |            |
|   +============+============+===========+                     |   +============+============+===========+            |
|   | body row 1 | column 2   | column 3  |                     |   | body row 1 | column 2   | column 3  |            |
|   +------------+------------+-----------+                     |   +------------+------------+-----------+            |
|   | body row 2 | Cells may span columns.|                     |   | body row 2 | Cells may span columns.|            |
|   +------------+------------+-----------+                     |   +------------+------------+-----------+            |
|   | body row 3 | Cells may  | - Cells   |                     |   | body row 3 | Cells may  | - Cells   |            |
|   +------------+ span rows. | - contain |                     |   +------------+ span rows. | - contain |            |
|   | body row 4 |            | - blocks. |                     |   | body row 4 |            | - blocks. |            |
|   +------------+------------+-----------+                     |   +------------+------------+-----------+            |
+---------------------------------------------------------------+------------------------------------------------------+
| ::                                                            |                                                      |
|                                                               |   .. class:: exampletable1                           |
|                                                               |                                                      |
|   =====  =====  ======                                        |   =====  =====  ======                               |
|      Inputs     Output                                        |      Inputs     Output                               |
|   ------------  ------                                        |   ------------  ------                               |
|     A      B    A or B                                        |     A      B    A or B                               |
|   =====  =====  ======                                        |   =====  =====  ======                               |
|   False  False  False                                         |   False  False  False                                |
|   True   False  True                                          |   True   False  True                                 |
|   False  True   True                                          |   False  True   True                                 |
|   True   True   True                                          |   True   True   True                                 |
|   =====  =====  ======                                        |   =====  =====  ======                               |
+---------------------------------------------------------------+------------------------------------------------------+

Explicit Markup
---------------

Explicit markup blocks are used for constructs which float (footnotes), have no direct paper-document representation
(hyperlink targets, comments), or require specialized processing (directives).
They all begin with two periods and whitespace, the "explicit markup start".

+---------------------------------------------------------------+-------------------------------------------------------------+
| ::                                                            |                                                             |
|                                                               |                                                             |
|   Footnote references, like [5]_.                             |   Footnote references, like [5]_.                           |
|   Note that footnotes may get                                 |   Note that footnotes may get                               |
|   rearranged, e.g., to the bottom of                          |   rearranged, e.g., to the bottom of                        |
|   the "page".                                                 |   the "page".                                               |
|                                                               |                                                             |
|   .. [5] A numerical footnote. Note                           |   .. [5] A numerical footnote. Note                         |
|      there's no colon after the ``]``.                        |      there's no colon after the ``]``.                      |
+---------------------------------------------------------------+-------------------------------------------------------------+
| ::                                                            |                                                             |
|                                                               |                                                             |
|   Autonumbered footnotes are                                  |   Autonumbered footnotes are                                |
|   possible, like using [#]_ and [#]_.                         |   possible, like using [#]_ and [#]_.                       |
|                                                               |                                                             |
|   .. [#] This is the first one.                               |   .. [#] This is the first one.                             |
|   .. [#] This is the second one.                              |   .. [#] This is the second one.                            |
|                                                               |                                                             |
|   They may be assigned 'autonumber                            |   They may be assigned 'autonumber                          |
|   labels' - for instance,                                     |   labels' - for instance,                                   |
|   [#fourth]_ and [#third]_.                                   |   [#fourth]_ and [#third]_.                                 |
|                                                               |                                                             |
|   .. [#third] a.k.a. third_                                   |   .. [#third] a.k.a. third_                                 |
|                                                               |                                                             |
|   .. [#fourth] a.k.a. fourth_                                 |   .. [#fourth] a.k.a. fourth_                               |
+---------------------------------------------------------------+-------------------------------------------------------------+
| ::                                                            |                                                             |
|                                                               |                                                             |
|   Auto-symbol footnotes are also                              |   Auto-symbol footnotes are also                            |
|   possible, like this: [*]_ and [*]_.                         |   possible, like this: [*]_ and [*]_.                       |
|                                                               |                                                             |
|   .. [*] This is the first one.                               |   .. [*] This is the first one.                             |
|   .. [*] This is the second one.                              |   .. [*] This is the second one.                            |
+---------------------------------------------------------------+-------------------------------------------------------------+
| ::                                                            |                                                             |
|                                                               |                                                             |
|   Citation references, like [CIT2002]_.                       |   Citation references, like [CIT2002]_.                     |
|   Note that citations may get                                 |   Note that citations may get                               |
|   rearranged, e.g., to the bottom of                          |   rearranged, e.g., to the bottom of                        |
|   the "page".                                                 |   the "page".                                               |
|                                                               |                                                             |
|   .. [CIT2002] A citation                                     |   .. [CIT2002] A citation                                   |
|      (as often used in journals).                             |      (as often used in journals).                           |
|                                                               |                                                             |
|   Citation labels contain alphanumerics,                      |   Citation labels contain alphanumerics,                    |
|   underlines, hyphens and fullstops.                          |   underlines, hyphens and fullstops.                        |
|   Case is not significant.                                    |   Case is not significant.                                  |
|                                                               |                                                             |
|   Given a citation like [this]_, one                          |   Given a citation like [this]_, one                        |
|   can also refer to it like this_.                            |   can also refer to it like this_.                          |
|                                                               |                                                             |
|   .. [this] here.                                             |   .. [this] here.                                           |
+---------------------------------------------------------------+-------------------------------------------------------------+
| ::                                                            |                                                             |
|                                                               |                                                             |
|   External hyperlinks, like Python_.                          |   External hyperlinks, like Python_.                        |
|                                                               |                                                             |
|   .. _Python: http://www.python.org/                          |   .. _Python: http://www.python.org/                        |
+---------------------------------------------------------------+-------------------------------------------------------------+
| ::                                                            |                                                             |
|                                                               |                                                             |
|   External hyperlinks, like `Python                           |   External hyperlinks, like `Python                         |
|   <http://www.python.org/>`_.                                 |   <http://www.python.org/>`_.                               |
+---------------------------------------------------------------+-------------------------------------------------------------+
| ::                                                            |                                                             |
|                                                               |                                                             |
|   Internal crossreferences, like example_.                    |   Internal crossreferences, like example_.                  |
|                                                               |                                                             |
|   .. _example:                                                |   .. _example:                                              |
|                                                               |                                                             |
|   This is an example crossreference target.                   |   This is an example crossreference target.                 |
+---------------------------------------------------------------+-------------------------------------------------------------+
| ::                                                            |                                                             |
|                                                               |                                                             |
|   Python_ is `my favourite                                    |   Python_ is `my favourite                                  |
|   programming language`__.                                    |   programming language`__.                                  |
|                                                               |                                                             |
|   .. _Python: http://www.python.org/                          |   .. _Python: http://www.python.org/                        |
|                                                               |                                                             |
|   __ Python_                                                  |   __ Python_                                                |
+---------------------------------------------------------------+-------------------------------------------------------------+
| ::                                                            |   .. _titles are targets, too:                              |
|                                                               |   .. class:: faketitle                                      |
|   Titles are targets, too                                     |                                                             |
|   =======================                                     |   Titles are targets, too                                   |
|                                                               |                                                             |
|   Implict references, like `Titles are targets, too`_.        |   Implict references, like                                  |
|                                                               |   `Titles are targets, too`_.                               |
+---------------------------------------------------------------+-------------------------------------------------------------+
|                                                                                                                             |
|Directives are a general-purpose extension mechanism, a way of adding support for new constructs without adding              |
|new syntax. For a description of all standard directives, see reStructuredText Directives (http://is.gd/2Ecqh).              |
|                                                                                                                             |
+---------------------------------------------------------------+-------------------------------------------------------------+
| ::                                                            |                                                             |
|                                                               |                                                             |
|   For instance:                                               |   For instance:                                             |
|                                                               |                                                             |
|   .. image:: magnetic-balls.jpg                               |   .. image:: magnetic-balls.jpg                             |
|      :width: 40pt                                             |      :width: 40pt                                           |
|                                                               |                                                             |
+---------------------------------------------------------------+-------------------------------------------------------------+
|                                                                                                                             |
|                                                                                                                             |
| Substitutions are like inline directives, allowing graphics and arbitrary constructs within text.                           |
|                                                                                                                             |
+---------------------------------------------------------------+-------------------------------------------------------------+
| ::                                                            |                                                             |
|                                                               |                                                             |
|   The |biohazard| symbol must be used on containers used to   |   The |biohazard| symbol must be used on containers used to |
|   dispose of medical waste.                                   |   dispose of medical waste.                                 |
|                                                               |                                                             |
|   .. |biohazard| image:: biohazard.png                        |   .. |biohazard| image:: biohazard.png                      |
|      :align: middle                                           |      :align: middle                                         |
|      :width: 12                                               |      :width: 12                                             |
+---------------------------------------------------------------+-------------------------------------------------------------+
|                                                                                                                             |
| Any text which begins with an explicit markup start but doesn't use the syntax of any of the constructs above, is a comment.|
|                                                                                                                             |
+---------------------------------------------------------------+-------------------------------------------------------------+
| ::                                                            |                                                             |
|                                                               |                                                             |
|   .. This text will not be shown                              |   .. This text will not be shown                            |
|      (but, for instance, in HTML might be                     |      (but, for instance, in HTML might be                   |
|      rendered as an HTML comment)                             |      rendered as an HTML comment)                           |
+---------------------------------------------------------------+-------------------------------------------------------------+
| ::                                                            |                                                             |
|                                                               |                                                             |
|   An "empty comment" does not                                 |   An "empty comment" does not                               |
|   consume following blocks.                                   |   consume following blocks.                                 |
|   (An empty comment is ".." with                              |   (An empty comment is ".." with                            |
|   blank lines before and after.)                              |   blank lines before and after.)                            |
|                                                               |                                                             |
|   ..                                                          |   ..                                                        |
|                                                               |                                                             |
|           So this block is not "lost",                        |           So this block is not "lost",                      |
|           despite its indentation.                            |           despite its indentation.                          |
+---------------------------------------------------------------+-------------------------------------------------------------+

Credits
-------

.. class:: tablacreditos

+---------------------------------------+-------------------------------------------------------+
| CP Font from LiquiType:               | http://www.liquitype.com/workshop/type_design/cp-mono |
+---------------------------------------+-------------------------------------------------------+
| Magnetic Balls V2 image by fdecomite: | http://www.flickr.com/photos/fdecomite/2926556794/    |
+---------------------------------------+-------------------------------------------------------+
| Sponsored by Net Managers             | http://www.netmanagers.com.ar                         |
+---------------------------------------+-------------------------------------------------------+
| Typeset using rst2pdf                 | http://rst2pdf.googlecode.com                         |
+---------------------------------------+-------------------------------------------------------+


.. footer::

    .. class:: tablapie

    +-------------------------------------------------------------------------------------------------------------------------------------------------------+---------------------------------------------------------------------+----------------------------------+-----------------------------------+
    | |copy| :small:`2009 Roberto Alsina <ralsina@netmanagers.com.ar>  /  Creative Commons Attribution-Noncommercial-Share Alike 2.5 Argentina License`     | |attrib| :small:`Based on quickref.txt from docutils`               | |noncomm| :small:`Non-Commercial`| |sharealike| :small:`Share Alike` |
    +-------------------------------------------------------------------------------------------------------------------------------------------------------+---------------------------------------------------------------------+----------------------------------+-----------------------------------+

.. |attrib| image:: attrib.png
   :width: 8pt
   :align: middle

.. |noncomm| image:: noncomm.png
   :width: 8pt
   :align: middle

.. |sharealike| image:: sharealike.png
   :width: 8pt
   :align: middle

.. |copy|   unicode:: U+000A9
