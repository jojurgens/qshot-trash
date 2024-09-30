SQL & Database
===========================================================

.. Warning::
 Read the page on :ref:`my-reference-label`, or you may DESTROY Qshot.


Qshot offers two layers of control for interacting with the database.

 * **qshot.api** provides a number of functions for finding,
   creating and updating database records.
 * **qshot.sql.model** is the underlying system for communicating with the database.
   It uses ``SqlAlchemy``.

Generally, the api is easier to use, but it is not complete yet.

You should have at least a basic understanding of how the model works,
but with some exceptions, the api should be enough for general use.

.. toctree::
   :maxdepth: 4

   text/sql
   text/sql_querying
   text/sql_advanced
   text/model