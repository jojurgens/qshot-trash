Api
===========================================================

.. Warning::
 Read the page on :ref:`my-reference-label`, or you may DESTROY Qshot.

Qshot offers two layers of control for interacting with the database.

* **qshot.api** provides a number of functions for finding,
  creating and updating database records.
* The **qshot.sql.model** is the underlying system for communicating with the database.
  It uses ``SqlAlchemy``.

Generally, the api is easier to use, but it is not complete yet.

You should have at least a basic understanding of how the model works,
but with some exceptions, the api should be enough in general use.


.. toctree::
   :maxdepth: 4

   text/api.rst
   text/api_create.rst
   text/api_custom_columns.rst