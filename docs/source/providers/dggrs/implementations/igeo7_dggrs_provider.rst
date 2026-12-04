IGEO7 DGGRS Provider
--------------------

The ``IGEO7Provider`` uses ``dggrid4py 0.7.2`` and selects the DGGRID and IGEO7 implementation from the configured CRS, initial vertex longitude, and installed DGGRID version. Both IGEO7 v1 and v2 are exposed through this single provider and the ``igeo7`` DGGRS ID.

When DGGRID 9.1 or later is installed, ``crs`` is ``wgs84``, and ``dggs_vert0_lon`` is ``11.20`` (the provider default), the provider uses ``DGGRIDv9`` and the IGEO7 v2 metafile settings. In other configurations it uses ``DGGRIDv8`` and the IGEO7 v1 settings. For IGEO7 v1 with WGS84 coordinates, the provider converts coordinates between geodetic and authalic latitude; for IGEO7 v2, it uses DGGRID 9 output directly.

Initialisation parameters
=========================
The initialisation parameters ``parameters`` provided in the :ref:`dggrs table<dggrs>` are passed to the metafile configuration selected by the provider.

The IGEO7 v1 configuration supports the following parameters (default values):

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
For IGEO7 v1, conversion between authalic and WGS84 geodetic coordinates is controlled by the DGGRS ``crs``. When ``crs`` is ``wgs84``, the provider converts input coordinates and output geometries. This conversion is not applied when the provider selects the DGGRID 9 / IGEO7 v2 implementation.


Example configuration
=====================

.. code-block:: json
   :caption: use DGGRID 9.1 or later with the default settings to select IGEO7 v2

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
   :caption: set `dggs_vert0_lon` to `11.25` to select IGEO7 v1 with WGS84 coordinate conversion

    "dggrs": {"1":
            {"igeo7":
                 {"title": "IGEO7 DGGRS with z7string",
                  "description": "Hexagonal grid with ISEA projection and refinement ratio of 7. z7 space-filling curve",
                  "crs": "wgs84",
                  "shapeType": "hexagon",
                  "definition_link": "https://agile-giss.copernicus.org/articles/6/32/2025/",
                  "defaultDepth": 1,
                  "classname": "igeo7_dggrs_provider.IGEO7Provider",
                  "parameters": {"dggs_vert0_lon": 11.25}
                 }
            }
	}

The DGGRID 9 / IGEO7 v2 configuration accepts these Z7 string parameters:

.. code-block:: python

   input_hier_ndx_form: str = 'DIGIT_STRING'
   output_hier_ndx_form: str = 'DIGIT_STRING'

