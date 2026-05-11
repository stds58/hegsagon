"""Утилиты для генерации KML-файлов.

Модуль предоставляет функции для создания файлов KML с визуализацией
гексагонов для использования в геоинформационных системах.
"""

from typing import List

from fastapi import Response


def generate_kml_response(
    hexagons: List[List],
    polygon_name: str = "H3 Hexagons",
) -> Response:
    """Генерирует HTTP-ответ с KML-файлом для скачивания.

    Формирует валидный KML-документ с полигонами гексагонов,
    стилизованными для отображения в Google Earth или QGIS.

    Почему используется ORJSONResponse:
        - orjson быстрее стандартного json для сериализации.
        - Автоматически устанавливает правильные заголовки.

    Формат ответа:
        - Content-Type: application/vnd.google-earth.kml+xml
        - Content-Disposition: attachment (скачивание файла)

    Args:
        hexagons: Список гексагонов формата [h3_index, level, cell_id].
        polygon_name: Название документа в KML.

    Returns:
        Response: HTTP-ответ с KML-контентом и заголовками.
    """
    kml_content = _build_kml_document(hexagons, polygon_name)

    return Response(
        content=kml_content,
        media_type="application/vnd.google-earth.kml+xml",
        headers={
            "Content-Disposition": f'attachment; filename="{polygon_name.replace(" ", "_")}.kml"'
        },
    )


def _build_kml_document(hexagons: List[List], document_name: str) -> str:
    """Строит строку KML-документа с полигонами гексагонов.

    Структура KML:
        - Document с именем и стилями.
        - Placemark для каждого гексагона с координатами вершин.

    Почему координаты в формате lng,lat,0:
        - KML использует порядок [долгота, широта, высота].
        - Высота 0 означает поверхность Земли.

    Args:
        hexagons: Список гексагонов для визуализации.
        document_name: Название KML-документа.

    Returns:
        str: Валидная строка KML-документа.
    """

    header = _build_kml_header(document_name)
    placemarks = [_build_hexagon_placemark(hexagon) for hexagon in hexagons]
    footer = _build_kml_footer()

    return header + "".join(placemarks) + footer


def _build_kml_header(document_name: str) -> str:
    """Генерирует заголовок KML-документа с метаданными и стилями.

    Args:
        document_name: Название документа для отображения в гео-приложениях.

    Returns:
        str: XML-заголовок с определением стилей.
    """
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<kml xmlns="http://www.opengis.net/kml/2.2">
  <Document>
    <name>{document_name}</name>
    <description>Гексагоны системы индексации H3</description>
    <Style id="hexagonStyle">
      <PolyStyle>
        <color>7700FF00</color>
        <outline>1</outline>
        <fill>1</fill>
      </PolyStyle>
      <LineStyle>
        <color>FF0000FF</color>
        <width>1</width>
      </LineStyle>
    </Style>
"""


def _build_hexagon_placemark(hexagon: List) -> str:
    """Генерирует XML-блок Placemark для одного гексагона.

    Форматирует координаты вершин в порядок KML: [lng, lat, 0].

    Args:
        hexagon: Элемент датасета [h3_index: str, level: int, cell_id: int].

    Returns:
        str: XML-строка с описанием полигона гексагона.
    """
    import h3

    h3_index, level, cell_id = hexagon
    boundary = h3.cell_to_boundary(h3_index)

    # KML требует порядок [longitude, latitude, altitude]
    coordinates = " ".join(f"{lng},{lat},0" for lat, lng in boundary)
    # Замыкаем полигон первой точкой
    first_coord = boundary[0]
    coordinates += f" {first_coord[1]},{first_coord[0]},0"

    return f"""    <Placemark>
      <name>{h3_index}</name>
      <description>Level: {level}, Cell ID: {cell_id}</description>
      <styleUrl>#hexagonStyle</styleUrl>
      <Polygon>
        <outerBoundaryIs>
          <LinearRing>
            <coordinates>{coordinates}</coordinates>
          </LinearRing>
        </outerBoundaryIs>
      </Polygon>
    </Placemark>
"""


def _build_kml_footer() -> str:
    """Генерирует закрывающие теги KML-документа.

    Returns:
        str: Закрывающие теги </Document> и </kml>.
    """
    return """  </Document>
</kml>
"""
