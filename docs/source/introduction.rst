Introduction
=======================

pydggsapi runs on python3. It provides an easy setup for users to publish DGGS-enabled data sources. It uses FastAPI as the core component to implement the OGC DGGS API standard. pydggsapi also aims to provide a flexible structure that can easily extend to support different DGGRS and data storage. The following diagram shows the overall structure of pydggsapi:

|overall_structure|

pydggsapi uses TinyDB to store the definitions of collections, DGGRS providers and collection providers. You can specify the path of the DB in the environment variable ``DGGS_API_CONFIG``.

This structure provides two abstract class definitions that allow developers to quickly implement new DGGRS and Collection providers to work with pydggsapi. The DGGRS and collections providers serve as accessors to collections. Currently, it supports: 

* DGGRS: `IGEO7 <https://agile-giss.copernicus.org/articles/6/32/2025/>`_ (DGGRID 8) and IGEO7 v2 (DGGRID 9), `H3 <https://h3geo.org/>`_, `HEALPix <https://arxiv.org/pdf/astro-ph/0409513>`_ , `rHEALPix <https://dx.doi.org/10.1088/1755-1315/34/1/012012>`_, `IVEA7H <https://docs.ogc.org/is/21-038r1/21-038r1.html#ivea7h-dggrs>`_, `ISEA7H_Z7`

  The `HEALPix`, `rHEALPix`, `IVEA7H` and `ISEA7H_Z7` grids are using the `dggal 0.0.5 <https://dggal.org/>`_ implementation. Thanks for the contribution. 

* Collection provider: Clickhouse, Zarr, Parquet

Quick setup 
---------------------------

* In order to work with IGEO7 (using `DGGRID <https://github.com/sahrk/DGGRID>`_), the dggrid executable needs to be available. Use DGGRID 8 for ``IGEO7Provider`` or DGGRID 9.1 for ``IGEO7v2Provider``. You can compile DGGRID yourself, or install it into the conda/micromamba environment from conda-forge:

.. code-block:: bash

    micromamba install -c conda-forge dggrid==8.43  # IGEO7Provider
    micromamba install -c conda-forge dggrid==9.1   # IGEO7v2Provider
    export DGGRID_PATH = <path to dggrid executable>

1. Install pydggsapi using pypi (under the same virtual environment of ``dggrid``):

.. code-block:: bash

    pip install pydggsapi

or install the latest updates from GitHub (under the same virtual environment of ``dggrid``):

.. code-block:: bash

    pip install git+https://github.com/LandscapeGeoinformatics/pydggsapi.git

2. Export the ``DGGS_API_CONFIG`` environment vairable in commnd line to specify the path to the TinyDB. 

.. code-block:: bash
    
    export DGGS_API_CONFIG=<Path to TinyDB>

or create a local ``.env`` file from the ``env.sample``. Change the environment variables according to your local environment setup. Please refer to the :doc:`configuration </tinydb_configuration/index>` for more details.

.. code-block:: bash
    
    DGGS_API_CONFIG=<Path to TinyDB>
    DGGRID_PATH=<Path to dggrid executable>

Users can control some pydggsapi settings through environment variables, such as ``DGGS_PREFIX`` to set the pydggsapi prefix for reverse proxy configuration. Users can refer to the :doc:`Appendix </appendix/index>` for more information. 

3. Start the server:
   
.. code-block:: bash

   pydggsapi

The above command uses the ``gunicorn`` library to serve the pydggsapi instance, which is not compatible with Windows. We suggest installing and using ``unicorn`` instead, with parameters supplied as below:  

.. code-block:: bash

   uvicorn pydggsapi.api:app \
        --host 127.0.0.1 \
        --port 8000 \
        --workers 4 \
        --log-level info \

Docker build
------------

We have now a Dockerfile (thanks to CRIM/https://github.com/fmigneault) that allows you to easily build and run pydggsapi in a containerized environment.

You can build the docker image using the following command at the repository root diretory:

.. code-block:: bash

   docker build -t pydggsapi:tag -f docker/Dockerfile .
   

Quick setup for development
---------------------------
1. setup virtual environment with micromamba file and active it. 

.. code-block:: bash

    git clone https://github.com/LandscapeGeoinformatics/pydggsapi.git
    cd pydggsapi
    micromamba create -n <name>  -f micromamba_env.yaml
    mircomamba activate <name>


In order to work with IGEO7 (using `DGGRID <https://github.com/sahrk/DGGRID>`_), the dggrid executable needs to be available. Use DGGRID 8 for ``IGEO7Provider`` or DGGRID 9.1 for ``IGEO7v2Provider``. You can compile DGGRID yourself, or install it into the conda/micromamba environment from conda-forge:


.. code-block:: bash

    micromamba install -c conda-forge dggrid==8.43  # IGEO7Provider
    micromamba install -c conda-forge dggrid==9.1   # IGEO7v2Provider


2. run poetry to install dependencies
   
.. code-block:: bash

   poetry install

3. create a local ``.env`` file from the ``env.sample``. Change the environment variables according to your local environment setup. 

.. code-block:: bash
    
    DGGS_API_CONFIG=<Path to TinyDB>
    DGGRID_PATH=<Path to dggrid executable>

4. Start the server: 
   
.. code-block:: bash

   pydggsapi


The above command uses the ``gunicorn`` library to serve the pydggsapi instance, which is not compatible with Windows. We suggest installing and using ``unicorn`` instead, with parameters supplied as below: 

.. code-block:: bash

   uvicorn pydggsapi.api:app \
        --host 127.0.0.1 \
        --port 8000 \
        --workers 4 \
        --log-level info \



.. |overall_structure| image:: ./images/pydggsapi_overall_structure.png
   :width: 600

