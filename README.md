# GeoTIFF → XYZ

Ein Python-Skript, das digitale Geländemodelle (GeoTIFF, z. B. DGM1) in XYZ-Punktwolken umwandelt, damit man daraus in CAD-Programmen wie Vectorworks ein 3D-Geländemodell erstellen kann.

## Warum

In der Landschaftsarchitektur braucht man für fast jeden Wettbewerb ein Geländemodell. Die Höhendaten der Vermessungsämter kommen als GeoTIFF-Kacheln, Vectorworks kann aber Punktdaten (X Y Z) importieren. Bisher war die Umwandlung Handarbeit; dieses Skript erledigt sie in einem Schritt.

## Was es macht

- liest eine oder mehrere GeoTIFF-Kacheln (ganzer Ordner oder einzelne Dateien)
- liest die Georeferenzierung direkt aus den TIFF-Tags, ohne GDAL
- setzt jeden Punkt in die Mitte seiner Rasterzelle (PixelIsArea)
- fügt alle Kacheln zu einer Datei zusammen und entfernt doppelte Punkte an den Kachelrändern
- überspringt leere Zellen (NoData)
- Rasterabstand wählbar (`--step`), damit die Punktwolke nicht zu groß wird
- optional lokale Koordinaten (`--local`) statt großer UTM-Werte

## Installation

```
pip install -r requirements.txt
```

## Benutzung

```
python geotiff_to_xyz.py <ordner_oder_tif> --step 5 --out gelaende_5m.xyz
```

| Option    | Bedeutung                                                    |
|-----------|--------------------------------------------------------------|
| `--step`  | nur jede n-te Zelle nehmen (1 = 1 m, 5 = 5 m Raster, …)      |
| `--out`   | Name der Ausgabedatei (Standard: `terrain.xyz`)              |
| `--local` | Ursprung abziehen, damit die Koordinaten klein sind          |

Ausgabe: eine Zeile pro Punkt, `X Y Z` mit Leerzeichen getrennt, zwei Nachkommastellen.

## Getestet mit

Sechs DGM1-Kacheln aus Niedersachsen (LGLN, 1-m-Raster, ETRS89 / UTM 32N, EPSG:25832), ca. 2 × 3 km. Bei 5 m Abstand entstehen rund 240.000 Punkte, die sich gut in Vectorworks 2025 importieren lassen.

## Import in Vectorworks

1. Georeferenzierung des Dokuments auf das Koordinatensystem der Daten setzen (z. B. EPSG:25832).
2. Datei › Import › Vermessungsdatei importieren, Reihenfolge X, Y, Z, Trennzeichen Leerzeichen.
3. Punkte auswählen und daraus ein Geländemodell erstellen.

## Entstehung

Mein erstes eigenes Python-Projekt, entwickelt mit Claude als Programmierhilfe.
