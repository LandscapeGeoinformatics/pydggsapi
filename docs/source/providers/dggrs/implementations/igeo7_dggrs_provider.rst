IGEO7 DGGRS Provider
--------------------

The DGGRS provider ``IGEO7Provider`` uses ``dggrid4py 0.7.2`` and DGGRID 8 to generate hexagonal DGGRS using the IGEO7 indexing schema. This is the IGEO7 v1 implementation and remains available alongside the DGGRID 9 implementation described below.

Initialisation parameters
=========================
The initialisation parameters ``parameters`` provided in the :ref:`dggrs table<dggrs>` are stored in the ``self.properties`` object that belongs to the  IGEO7MetafileConfig class.

The IGEO7MetafileConfig stores dggrid metafile configuration.  Currently, it supports the following parameters(default values) for metafile configurations: 

.. code-block:: python
  
   # Z7 index schema setting
   input_address_type: str = 'HIERNDX'
   input_hier_ndx_system: str = 'Z7'
   input_hier_ndx_form: str = 'DIGIT_STRING'
   output_address_type: str = 'HIERNDX'
   output_cell_label_type: str = 'OUTPUT_ADDRESS_TYPE'
   output_hier_ndx_system: str = 'Z7'
   output_hier_ndx_form: str = 'DIGIT_STRING'
   # initial vertex lon setting
   dggs_vert0_lon: decimal.Decimal | float | str = 11.25
   # The following parameters are included to let users know what value is used.
   # It should not be changed.
   dggs_vert0_lat: Final[decimal.Decimal | float | str] = 58.28252559
   dggs_vert0_azimuth: Final[decimal.Decimal | float | str] = 0.0



WGS84 Geodetic Coordinates System
=================================
IGEO7Provider supports conversion between authalic and WGS84 geodetic coordinates. It is controlled by the ``crs`` of the dggrs. The conversion is enabled if and only if ``crs == wgs84``. When enabled, the provider performs the conversion for both input coordinates and output geometries.


Example of parameter settings
=============================

.. code-block:: json
   :caption: enable WGS84 geodetic conversion and use `11.25` for the `dggs_vert0_lon` by default

	"dggrs": {"1": 
             {"igeo7": 
                {"title": "IGEO7 DGGRS with z7string",
                 "description": "Hexagonal grid with ISEA projection and refinement ratio of 7. z7 space-filling curve", 
                 "crs": "wgs84", 
                 "shapeType": "hexagon", 
                 "definition_link": "https://agile-giss.copernicus.org/articles/6/32/2025/", 
                 "defaultDepth": 1, 
                 "classname": "igeo7_dggrs_provider.IGEO7Provider"
                 }
            }
	}

.. code-block:: json
   :caption: manually set the `dggs_vert0_lon` to 11.25 and disable WGS84 geodetic conversion

    "dggrs": {"1":
            {"igeo7":
                 {"title": "IGEO7 DGGRS with z7string",
                  "description": "Hexagonal grid with ISEA projection and refinement ratio of 7. z7 space-filling curve",
                  "crs": "authalic",
                  "shapeType": "hexagon",
                  "definition_link": "https://agile-giss.copernicus.org/articles/6/32/2025/",
                  "defaultDepth": 1,
                  "classname": "igeo7_dggrs_provider.IGEO7Provider",
                  "parameters": {"dggs_vert0_lon": 11.25}
                 }
            }
	}

IGEO7v2 DGGRS Provider
-----------------------

The ``IGEO7v2Provider`` uses ``DGGRID 9.1`` through ``dggrid4py 0.7.2`` and implements the IGEO7v2 grid definition. Register it with the distinct DGGRS ID ``igeo7v2`` and set ``classname`` to ``igeo7_dggrs_provider.IGEO7v2Provider``.

Unlike ``IGEO7Provider``, ``IGEO7v2Provider`` does not apply authalic-to-geodetic coordinate conversion in pydggsapi; DGGRID 9.1 output is used directly.

The supported initialisation parameters are:

.. code-block:: python

   input_hier_ndx_form: str = 'DIGIT_STRING'
   output_hier_ndx_form: str = 'DIGIT_STRING'

The ``crs`` DGGRS metadata field may still be used for API documentation, but ``IGEO7v2Provider`` ignores it for coordinate conversion. Set it to ``wgs84`` when serving WGS84 coordinates.

Example of IGEO7 v2 parameter settings
======================================

.. code-block:: json
   :caption: register the DGGRID 9 implementation

   "dggrs": {"1":
             {"igeo7v2":
                {"title": "IGEO7 v2 DGGRS with z7string",
                 "description": "Hexagonal IGEO7 v2 grid using Z7 digit-string indexing",
                 "crs": "wgs84",
                 "shapeType": "hexagon",
                 "definition_link": "https://agile-giss.copernicus.org/articles/6/32/2025/",
                 "defaultDepth": 1,
                 "classname": "igeo7_dggrs_provider.IGEO7v2Provider"
                 }
             }
   }

