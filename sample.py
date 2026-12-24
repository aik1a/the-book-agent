"""Generate only original, synthetic EPUB 3 samples in memory."""
from io import BytesIO
from zipfile import ZipFile

EDITIONS = (
    (2021, "Costa", "El faro recortaba la niebla en pequeños intervalos."),
    (2023, "Bosque", "En el bolsillo llevaba una hoja con forma de brújula."),
    (2025, "Desierto", "La sombra de la bicicleta marcaba la hora en la arena."),
)
TITLE = "El mapa del viento"
AUTHOR = "Luz Bruma"


def epub(index):
    year, name, line = EDITIONS[index]
    title = f"{TITLE} · {name} ({year})"
    buffer = BytesIO()
    with ZipFile(buffer, "w") as book:
        book.writestr("mimetype", "application/epub+zip")
        book.writestr("META-INF/container.xml", """<container version="1.0"
 xmlns="urn:oasis:names:tc:opendocument:xmlns:container">
 <rootfiles><rootfile full-path="book.opf" media-type="application/oebps-package+xml"/></rootfiles>
</container>""")
        book.writestr("book.opf", f"""<package xmlns="http://www.idpf.org/2007/opf"
 version="3.0" unique-identifier="id">
 <metadata xmlns:dc="http://purl.org/dc/elements/1.1/">
 <dc:identifier id="id">demo-{year}</dc:identifier>
 <dc:title>{title}</dc:title><dc:creator>{AUTHOR}</dc:creator><dc:language>es</dc:language>
 <meta property="dcterms:modified">2026-12-23T00:00:00Z</meta></metadata>
 <manifest><item id="page" href="page.xhtml" media-type="application/xhtml+xml" properties="nav"/></manifest>
 <spine><itemref idref="page"/></spine></package>""")
        book.writestr("page.xhtml", f"""<!DOCTYPE html>
<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" lang="es">
<head><title>{title}</title></head>
<body><nav epub:type="toc"><h1>Índice</h1><ol><li><a href="#story">{name}</a></li></ol></nav>
<section id="story"><h2>{title}</h2><p>{AUTHOR}</p><p>{line}</p>
<p>Documento ficticio de prueba · Edición {index + 1}</p></section></body></html>""")
    return buffer.getvalue()
