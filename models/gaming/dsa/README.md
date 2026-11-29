# DSA – Das Schwarze Auge / Nordlandtrilogie

Vom Nutzer bereitgestelltes Gaming-Wandbild. `Nordlandtrilogie-V2-P2S.3mf` wurde am 29.11.2026 unverändert aus dem Downloads-Ordner übernommen. Der interne Objektname lautet „Das Schwarze Auge - Nordlandtrilogie“. Die ursprüngliche parametrische Quelle und die im Projekt erwähnte `Nordlandtrilogie-V2.stl` wurden nicht mitgeliefert; die Geometrie und Druckeinstellungen sind im 3MF enthalten.

## Modell und Druckvorbereitung

- Außenmaße: **165,982178 × 143,543884 × 2,55 mm**.
- Gespeicherte Position: X 45,008911–210,991089 mm, Y 56,228058–199,771942 mm, Z 0–2,55 mm. Keine Rotation oder Skalierung im Bauauftrag; Mittelpunkt X/Y jeweils 128 mm.
- Flache Unterseite auf das Druckbett, Motiv nach oben. Die gemessene Dreiecksfläche der Unterseite bei Z = 0 beträgt 17.869,295 mm². Stützen sind im Projekt ausgeschaltet; für das flache Relief voraussichtlich nicht erforderlich, eine Schichtprüfung steht aus.
- Enthaltenes Druckerprofil: `Bambu Lab P2S 0.4 nozzle`, Düse 0,4 mm. Das Projekt enthält einen Bauraum von 256 × 256 × 256 mm; dies entspricht dem [P2S-Datenblatt](https://store-test.bblcdn.com/s7/default/ce5ed546153740e5816c1aedd37da14a/spec.pdf). Die gespeicherte Modellposition liegt vollständig darin. Zusätzliche Slicerflächen, etwa Reinigungsturm oder Rand, wurden nicht geprüft.
- Der Prozessname lautet `0.20mm Standard @BBL P2S`, tatsächlich eingestellt sind **0,08 mm Schichthöhe** und **0,16 mm erste Schicht**. Der Name allein beschreibt die aktuellen Einstellungen daher nicht.
- Vier Filamentprofile `Bambu PLA Basic @BBL P2S`: Schwarz `#000000`, Blau `#7288B1`, Silber `#C0C0C0`, Weiß `#FFFFFF`. PLA ist der im Projekt vorgesehene Ausgangspunkt. Tatsächliche Filamente, Farbwirkung und AMS-Pro-Zuordnung vor dem Druck prüfen; diese Prüfung bestätigt keine konkrete Spulen- oder Materialkombination.
- Farbwechsel zu Blau bei etwa 0,96 mm, zu Silber bei 1,28 mm und zu Weiß bei 1,76 mm. Das sind gespeicherte Projektwerte, keine hier neu kalibrierten Empfehlungen.
- Kein geslicter Druckauftrag enthalten. Die Datei enthält übliche Druckerabläufe in den Profileinstellungen sowie Farbwechsel-Anweisungen; bei der Prüfung wurde kein G-Code erzeugt oder ausgeführt.

## Prüfung vom 29.11.2026

Die bereitgestellte Datei und die Repository-Kopie besitzen denselben SHA-256:

`d3f8edef4d603397bf0938512d4119495a54b8c22fd4dbadb17ef896bcfc9f63`

Geprüft mit `pruefe_modell.py` (Python-Standardbibliothek, rein lesend):

- ZIP vollständig gelesen und CRC-Prüfung bestanden; alle sechs XML-/Modell-/Verknüpfungsdateien sind syntaktisch lesbar. Archivverknüpfungen und die konkrete Objekt-/Komponentenreferenz sind vorhanden. Keine vollständige 3MF-Schemavalidierung.
- 526.338 Vertices mit endlichen Koordinaten und ohne doppelte Koordinaten; 1.052.672 Dreiecke mit gültigen Vertexindizes.
- Alle 1.579.008 indizierten Kanten gehören zu genau zwei Dreiecken; an gemeinsamen Kanten sind die Dreiecksrichtungen konsistent. Keine offenen oder mit mehr als zwei Dreiecken belegten Kanten.
- Keine entarteten Dreiecke (Quadrat des Kreuzproduktbetrags ≤ 10⁻²⁰ mm⁴), keine doppelten Dreiecke.
- Eine über Vertices verbundene Komponente, Euler-Charakteristik 2; positives orientiertes Volumen von etwa 30.962,984 mm³. Diese Werte sind mit einem geschlossenen Körper vereinbar.
- Abmessungen und Bauposition direkt aus den Meshkoordinaten und Projekttransformationen ermittelt; Bauraumvergleich bestanden.

Ergebnis: Bei diesen Struktur- und Netzprüfungen wurden keine Fehler gefunden. Nicht geprüft wurden Selbstüberschneidungen, lokale Wandstärken, Überhänge im Detail, die Lesbarkeit feiner Motive sowie die tatsächliche Farbwiedergabe. Kein erfolgreicher Slicerimport, keine Schichtvorschau und kein Drucktest wurden im Rahmen dieser Prüfung nachgewiesen. Vor dem Druck in Bambu Studio slicen und insbesondere feine Details sowie Farbwechsel kontrollieren; zur Farbabstimmung ist ein Probedruck sinnvoll.

Erneute Prüfung vom Repository-Stammverzeichnis aus:

```powershell
python models/gaming/dsa/pruefe_modell.py
```

Das Skript prüft gezielt den Aufbau dieser Datei und gibt die Messwerte als JSON aus; es verändert die 3MF nicht und benötigt keine zusätzlichen Python-Pakete.
