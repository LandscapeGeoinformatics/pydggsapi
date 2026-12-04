# here should be DGGRID related functions and methods
# DGGRID ISEA7H resolutions

from pydggsapi.dependencies.dggrs_providers.abstract_dggrs_provider import (
    AbstractDGGRSProvider
)
from pydggsapi.schemas.common_geojson import GeoJSONPolygon, GeoJSONPoint
from pydggsapi.schemas.api.dggrs_providers import (
    ZoneIdRepresentationType,
    DGGRSProviderZoneInfoReturn,
    DGGRSProviderZonesListReturn,
    DGGRSProviderConversionReturn,
    DGGRSProviderGetRelativeZoneLevelsReturn,
    DGGRSProviderZonesElement,
)
from pydggsapi.schemas.ogc_dggs.common_ogc_dggs_api import CrsModel, ReturnGeometryTypes

import os
import tempfile
import logging
import shapely
import numpy as np
import decimal
from typing import Any, Union, List, Final, Optional, get_args
from dggrid4py import DGGRIDv8, DGGRIDv9
from dggrid4py.igeo7 import get_z7string_resolution, z7hex_to_z7string
from dggrid4py.auxlat import geoseries_to_authalic, geoseries_to_geodetic
from geopandas.geoseries import GeoSeries
from dotenv import load_dotenv
from shapely.geometry import box
from dataclasses import dataclass
import subprocess
import inspect

logger = logging.getLogger()

load_dotenv()

igeo7cell_statistics = {0: {"Cells": 12, "Area (km^2)": 51006562.1724089, "CLS (km)": 8199.5003701},
                        1: {"Cells": 72, "Area (km^2)": 7286651.7389156, "CLS (km)": 3053.2232428},
                        2: {"Cells": 492, "Area (km^2)": 1040950.2484165, "CLS (km)": 1151.6430095},
                        3: {"Cells": 3432, "Area (km^2)": 148707.1783452, "CLS (km)": 435.1531492},
                        4: {"Cells": 24012, "Area (km^2)": 21243.8826207, "CLS (km)": 164.4655799},
                        5: {"Cells": 168072, "Area (km^2)": 3034.8403744, "CLS (km)": 62.1617764},
                        6: {"Cells": 1176492, "Area (km^2)": 433.5486249, "CLS (km)": 23.4949231},
                        7: {"Cells": 8235432, "Area (km^2)": 61.9355178, "CLS (km)": 8.8802451},
                        8: {"Cells": 57648012, "Area (km^2)": 8.8479311, "CLS (km)": 3.3564171},
                        9: {"Cells": 403536072, "Area (km^2)": 1.2639902, "CLS (km)": 1.2686064},
                        10: {"Cells": 2824752492, "Area (km^2)": 0.18057, "CLS (km)": 0.4794882},
                        11: {"Cells": 19773267432, "Area (km^2)": 0.0257957, "CLS (km)": 0.1812295},
                        12: {"Cells": 138412872012, "Area (km^2)": 0.0036851, "CLS (km)": 0.0684983},
                        13: {"Cells": 968890104072, "Area (km^2)": 0.0005264, "CLS (km)": 0.0258899},
                        14: {"Cells": 6782230728492, "Area (km^2)": 0.0000752, "CLS (km)": 0.0097855},
                        15: {"Cells": 47475615099432, "Area (km^2)": 0.0000107, "CLS (km)": 0.0036986},
                        16: {"Cells": 332329305696012, "Area (km^2)": 0.0000015348198699, "CLS (km)": 0.0013979246590466},
                        17: {"Cells": 2326305139872072, "Area (km^2)": 0.0000002192599814, "CLS (km)": 0.0005283658570631},
                        18: {"Cells": 16284135979104492, "Area (km^2)": 0.0000000313228545, "CLS (km)": 0.0001997035227209},
                        19: {"Cells": 113988951853731432, "Area (km^2)": 0.0000000044746935, "CLS (km)": 0.0000754808367233},
                        20: {"Cells": 797922662976120012, "Area (km^2)": 0.0000000006392419, "CLS (km)": 0.0000285290746744},
                        }


@dataclass
class IGEO7v2MetafileConfig():
    # Z7 String config
    input_hier_ndx_form: str = 'DIGIT_STRING'
    output_hier_ndx_form: str = 'DIGIT_STRING'

    @classmethod
    def from_dict(cls, params):
        return cls(**{
            k: v for k, v in params.items()
            if k in inspect.signature(cls).parameters
        })


# Follows the definition of IGEO7v1
# https://dggrid4py.readthedocs.io/en/latest/IGEO7.html
@dataclass
class IGEO7v1MetafileConfig():
    # Z7 String config
    input_address_type: str = 'HIERNDX'
    input_hier_ndx_system: str = 'Z7'
    input_hier_ndx_form: str = 'DIGIT_STRING'
    output_address_type: str = 'HIERNDX'
    output_cell_label_type: str = 'OUTPUT_ADDRESS_TYPE'
    output_hier_ndx_system: str = 'Z7'
    output_hier_ndx_form: str = 'DIGIT_STRING'
    # initial vertex lon setting
    dggs_vert0_lon: decimal.Decimal | float | str = 11.25
    dggs_vert0_lat: Final[decimal.Decimal | float | str] = 58.28252559
    dggs_vert0_azimuth: Final[decimal.Decimal | float | str] = 0.0


def z7textual_to_z7int(z7_textual_zone_id: str):
    base, digits = z7_textual_zone_id[:2], z7_textual_zone_id[2:]
    digits = digits.ljust(20, '7')
    binary_repr = [np.binary_repr(int(base), width=4)]
    binary_digits = [np.binary_repr(int(d), width=3) for d in digits]
    binary_repr += binary_digits
    binary_repr = ''.join(binary_repr)
    return int(binary_repr, 2)


def z7int_to_z7textual(z7_int_zone_id: int, refinement_level=int):
    hexstring = hex(z7_int_zone_id)
    z7textual = z7hex_to_z7string(hexstring)
    return z7textual[: refinement_level + 2]


vz7int_to_z7textual = np.vectorize(z7int_to_z7textual)
vz7textual_to_z7int = np.vectorize(z7textual_to_z7int)
vz7hex_to_z7textual = np.vectorize(z7hex_to_z7string)


class IGEO7Provider(AbstractDGGRSProvider):

    def __init__(self, **params):

        executable = os.environ['DGGRID_PATH']
        working_dir = tempfile.mkdtemp()
        dggrid_version = subprocess.run([executable, '-v'], stdout=subprocess.PIPE)
        # example output string of dggrid version
        # 'DGGRID version 9.1 released October 23, 2026\nbuilt with GDAL version 3130300\nbuilt without H3\n'
        dggrid_version = float(dggrid_version.stdout.decode('utf-8').split(" ")[2])
        self.dggrs = 'IGEO7'
        self.data = igeo7cell_statistics
        self.apply_authalic_conversion = False
        crs = params.pop("crs", CrsModel("wgs84"))
        dggs_vert0_lon = float(params.get("dggs_vert0_lon", 11.20))
        if (not isinstance(crs.root, str)):
            raise NotImplementedError("CRS model not support, please use wkt")
        if (crs.root.lower() == "wgs84" and
           dggs_vert0_lon == 11.20 and
           dggrid_version >= 9.1):
            self.dggrid_instance = DGGRIDv9(executable=executable, working_dir=working_dir, silent=True)
            self.properties = IGEO7v2MetafileConfig.from_dict(params)
            logger.info("instaniate DGGRIv9")
        else:
            self.dggrid_instance = DGGRIDv8(executable=executable, working_dir=working_dir, silent=True)
            logger.info("instaniate DGGRIv8")
            if (crs.root.lower() == "wgs84"):
                self.apply_authalic_conversion = True
            self.properties = IGEO7v1MetafileConfig(**params)

    def convert(self, zoneIds: List[str], targedggrs: str,
                zone_id_repr: ZoneIdRepresentationType = 'textual') -> DGGRSProviderConversionReturn:
        raise NotImplementedError(f"{__name__} convert not support")

    def get(self, zoom):
        # zoom must be integer and between 0 and 15 inclusive
        if not isinstance(zoom, int):
            raise TypeError("zoom must be integer")
        if zoom < 0 or zoom > 15:
            raise ValueError("zoom must be between 0 and 15 inclusive")

        return self.data[zoom]

    def generate_hexgrid(self, bbox, resolution, authalic_conversion=True):
        # ISEA7H grid at resolution, for extent of provided WGS84 rectangle into GeoDataFrame
        bbox = self._geodetic_to_authalic(bbox)[0]
        gdf = self.dggrid_instance.grid_cell_polygons_for_extent(self.dggrs, resolution, clip_geom=bbox, **self.properties.__dict__)
        if (authalic_conversion):
            gdf.geometry = self._authalic_to_geodetic(gdf.geometry)
        return gdf

    def generate_hexcentroid(self, bbox, resolution, authalic_conversion=True):
        # ISEA7H grid at resolution, for extent of provided WGS84 rectangle into GeoDataFrame
        bbox = self._geodetic_to_authalic(bbox)[0]
        gdf = self.dggrid_instance.grid_cell_centroids_for_extent(self.dggrs, resolution, clip_geom=bbox, **self.properties.__dict__)
        if (authalic_conversion):
            gdf.geometry = self._authalic_to_geodetic(gdf.geometry)
        return gdf

    # default values from dggrid4py on clip_subset_type and clip_cell_res
    def centroid_from_cellid(self, cellid: List[str], zone_level, clip_subset_type='WHOLE_EARTH', clip_cell_res=1, authalic_conversion=True):
        gdf = self.dggrid_instance.grid_cell_centroids_from_cellids(cellid, self.dggrs, zone_level,
                                                                    clip_subset_type=clip_subset_type,
                                                                    clip_cell_res=clip_cell_res,
                                                                    **self.properties.__dict__)
        if (clip_cell_res == 1):
            gdf = gdf.set_index("name").loc[cellid].reset_index()
        if (authalic_conversion):
            gdf.geometry = self._authalic_to_geodetic(gdf.geometry)
        return gdf

    # default values from dggrid4py on clip_subset_type and clip_cell_res
    def hexagon_from_cellid(self, cellid: List[str], zone_level, clip_subset_type='WHOLE_EARTH', clip_cell_res=1, authalic_conversion=True):
        gdf = self.dggrid_instance.grid_cell_polygons_from_cellids(cellid, self.dggrs, zone_level,
                                                                   clip_subset_type=clip_subset_type,
                                                                   clip_cell_res=clip_cell_res,
                                                                   **self.properties.__dict__)
        if (clip_cell_res == 1):
            gdf = gdf.set_index("name").loc[cellid].reset_index()
        if (authalic_conversion):
            gdf.geometry = self._authalic_to_geodetic(gdf.geometry)
        return gdf

    def cellid_from_centroid(self, geodf_points_wgs84, zoomlevel):
        geodf_points_wgs84 = self._geodetic_to_authalic(geodf_points_wgs84)
        gdf = self.dggrid_instance.cells_for_geo_points(geodf_points_wgs84, True, self.dggrs, zoomlevel, **self.properties.__dict__)
        return gdf

    def cellids_from_extent(self, clip_geom, zoomlevel):
        clip_geom = self._geodetic_to_authalic(clip_geom)[0]
        gdf = self.dggrid_instance.grid_cellids_for_extent(self.dggrs, zoomlevel, clip_geom=clip_geom, **self.properties.__dict__)
        return gdf

    def zone_id_from_textual(self, cellIds: List[str], zone_id_repr: str) -> List[Any]:
        if (zone_id_repr not in get_args(ZoneIdRepresentationType)):
            raise ValueError("{__name__} {zone_id_repr} representation is not supported.")
        if (len(cellIds) == 0):
            return []
        if (zone_id_repr == "textual"):
            return cellIds
        if (zone_id_repr == "int"):
            return vz7textual_to_z7int(cellIds).tolist()
        if (zone_id_repr == "hexstring"):
            hexstring = np.vectorize(hex)(vz7textual_to_z7int(cellIds))
            return hexstring.tolist()

    def zone_id_to_textual(self, cellIds: List[Any], zone_id_repr: str, refinement_level: int) -> List[str]:
        if (zone_id_repr not in get_args(ZoneIdRepresentationType)):
            raise ValueError("{__name__} {zone_id_repr} representation is not supported.")
        if (len(cellIds) == 0):
            return []
        if (zone_id_repr == "textual"):
            return cellIds
        if (zone_id_repr == "int"):
            return vz7int_to_z7textual(cellIds, refinement_level).tolist()
        if (zone_id_repr == "hexstring"):
            return vz7hex_to_z7textual(cellIds).tolist()

    def get_cls_by_zone_level(self, zone_level: int):
        return self.data[zone_level]["CLS (km)"]

    def get_zone_level_by_cls(self, cls_km: float):
        for k, v in self.data.items():
            if v["CLS (km)"] < cls_km:
                return k

    def get_cells_zone_level(self, cellIds: List[str]):
        try:
            zones_level = get_z7string_resolution(cellIds[0])
            return [zones_level]
        except Exception as e:
            logger.error(f'{__name__} zone id {cellIds} dggrid get zone level failed : {e}')
            raise Exception(f'{__name__} zone id {cellIds} dggrid get zone level failed')

    def get_relative_zonelevels(self, cellId: str, base_level: int, zone_levels: List[int],
                                geometry: Optional[ReturnGeometryTypes] = 'zone-region'):
        children = {}
        geometry = geometry.lower() if (geometry is not None) else geometry
        method = self.hexagon_from_cellid if (geometry == 'zone-region') else self.centroid_from_cellid
        geojson = GeoJSONPolygon if (geometry == 'zone-region') else GeoJSONPoint
        try:
            for z in zone_levels:
                gdf = method([cellId], z, clip_subset_type='COARSE_CELLS', clip_cell_res=base_level,
                             authalic_conversion=self.apply_authalic_conversion)
                g = [geojson(**shapely.geometry.mapping(g)) for g in gdf['geometry'].values.tolist()]
                children[z] = DGGRSProviderZonesElement(**{'zoneIds': gdf['name'].astype(str).values.tolist(),
                                                           'geometry': g})
        except Exception as e:
            logger.error(f'{__name__} get_relative_zonelevels, get children failed {e}')
            raise Exception(f'{__name__} get_relative_zonelevels, get children failed {e}')

        return DGGRSProviderGetRelativeZoneLevelsReturn(relative_zonelevels=children)

    # Alway returns a GeoSeries
    def _authalic_to_geodetic(self, geometry) -> GeoSeries:
        if (not isinstance(geometry, GeoSeries)):
            geometry = GeoSeries(geometry)
        if (not self.apply_authalic_conversion):
            return geometry
        return geoseries_to_geodetic(geometry)

    # Alway returns a GeoSeries
    def _geodetic_to_authalic(self, geometry) -> GeoSeries:
        if (not isinstance(geometry, GeoSeries)):
            geometry = GeoSeries(geometry)
        if (not self.apply_authalic_conversion):
            return geometry
        return geoseries_to_authalic(geometry)

    def zonesinfo(self, cellIds: List[str]):
        zone_level = get_z7string_resolution(cellIds[0])
        try:
            centroid = self.centroid_from_cellid(cellIds, zone_level, authalic_conversion=self.apply_authalic_conversion).geometry
            hex_geometry = self.hexagon_from_cellid(cellIds, zone_level, authalic_conversion=self.apply_authalic_conversion).geometry
        except Exception:
            logger.error(f'{__name__} zone id {cellIds} dggrid convert failed')
            raise Exception(f'{__name__} zone id {cellIds} dggrid convert failed')
        geometry, bbox, centroids = [], [], []
        for g in hex_geometry:
            geometry.append(GeoJSONPolygon(**eval(shapely.to_geojson(g))))
            bbox.append(list(g.bounds))
        for c in centroid:
            centroids.append(GeoJSONPoint(**eval(shapely.to_geojson(c))))
        return DGGRSProviderZoneInfoReturn(**{'zone_level': zone_level, 'shapeType': 'hexagon',
                                              'centroids': centroids, 'geometry': geometry, 'bbox': bbox,
                                              'areaMetersSquare': self.data[zone_level]["Area (km^2)"] * 1000000})

    def zoneslist(self, bbox: Union[box, None],
                  zone_level: int, parent_zone: Union[str, int, None],
                  returngeometry: ReturnGeometryTypes, compact=True):

        if (bbox is not None):
            try:
                hex_gdf = self.generate_hexcentroid(bbox, zone_level, authalic_conversion=False)
                hex_gdf.set_index("name", inplace=True)
            except Exception as e:
                logger.error(f'{__name__} query zones list, bbox: {bbox} dggrid convert failed :{e}')
                raise Exception(f"{__name__} query zones list, bbox: {bbox} dggrid convert failed {e}")
            logger.info(f'{__name__} query zones list, number of hexagons: {len(hex_gdf)}')
        if (parent_zone is not None):
            try:
                parent_zone_level = self.get_cells_zone_level([parent_zone])[0]
                childern_hex_gdf = self.centroid_from_cellid([parent_zone], zone_level, clip_subset_type='COARSE_CELLS',
                                                             clip_cell_res=parent_zone_level, authalic_conversion=False)
                childern_hex_gdf.set_index('name', inplace=True)
                hex_gdf = hex_gdf.join(childern_hex_gdf, how='inner', rsuffix='_p') if (bbox is not None) else childern_hex_gdf
            except Exception as e:
                logger.error(f'{__name__} query zones list, parent_zone: {parent_zone} get children failed {e}')
                raise Exception(f'parent_zone: {parent_zone} get children failed {e}')
        if (len(hex_gdf) == 0):
            raise Exception(f"{__name__} Parent zone {parent_zone} is not with in bbox: {bbox} at zone level {zone_level}")
        if (compact):
            i = 0
            hex_gdf.reset_index(inplace=True)
            while (i >= 0):
                hex_gdf['compact'] = hex_gdf['name'].apply(lambda x: x[:-1] if (len(x) == (zone_level - i + 2)) else x)
                counts = hex_gdf.groupby("compact")['name'].count()
                i += 1
                counts_idx = np.where(counts == pow(7, i))[0]
                replace = counts.iloc[counts_idx].index
                if (len(replace) > 0):
                    new_geometry = self.hexagon_from_cellid(replace, (zone_level - i), authalic_conversion=self.apply_authalic_conversion)
                    new_geometry.set_index('name', inplace=True)
                    replace_idx = np.isin(hex_gdf['compact'].values, replace.values).nonzero()[0]
                    hex_gdf.iloc[replace_idx, 0] = hex_gdf.iloc[replace_idx]['compact']
                    hex_gdf.set_index('name', inplace=True)
                    hex_gdf.update(new_geometry)
                    hex_gdf.reset_index(inplace=True)
                else:
                    i = -1
            hex_gdf = hex_gdf.drop_duplicates(subset=['name']).set_index('name')
            logger.info(f'{__name__} query zones list, compact : {len(hex_gdf)}')
        geometry = None
        if (returngeometry is not None):
            if (returngeometry != 'zone-centroid'):
                hex_gdf = self.hexagon_from_cellid(hex_gdf.index.values, zone_level, authalic_conversion=False)
                hex_gdf.set_index("name", inplace=True)
            hex_gdf['geometry'] = self._authalic_to_geodetic(hex_gdf['geometry'])
            geotype = GeoJSONPoint if (returngeometry == 'zone-centroid') else GeoJSONPolygon
            geometry = [geotype(**eval(shapely.to_geojson(g))) for g in hex_gdf['geometry'].values.tolist()]
        area = [self.data[zone_level]['Area (km^2)'] * 1000000] * len(hex_gdf)
        # hex_gdf.reset_index(inplace=True)
        return DGGRSProviderZonesListReturn(**{'zones': hex_gdf.index.values.astype(str).tolist(),
                                               'geometry': geometry,
                                               'returnedAreaMetersSquare': area})
