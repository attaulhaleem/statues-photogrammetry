#!/bin/bash
# Export selected EXIF tags of the photos in a folder into a CSV file
# Usage: scripts/create_metadata_csv.sh <photo_folder> <output.csv>
set -e

if [ $# -ne 2 ]; then
    echo "Usage: $0 <photo_folder> <output.csv>" >&2
    exit 1
fi
photo_folder=$1
output_file=$2

exiftool -ext jpg -csv -n \
    -FileName -FileSize \
    -SubSecDateTimeOriginal \
    -Model -LensModel -FocalLength -FocalLengthIn35mmFormat -DigitalZoomRatio \
    -ImageWidth -ImageHeight -Orientation -FocusPosition \
    -ExposureTime -FNumber -ISO -BrightnessValue -LightValue \
    -ColorTemperature -SignalToNoiseRatio -CompositeImage -HDRGain \
    -GPSLatitude -GPSLongitude -GPSAltitude -GPSHPositioningError -GPSImgDirection \
    -AccelerationVector \
    -RegionType -RegionAreaX -RegionAreaY -RegionAreaW -RegionAreaH \
    "$photo_folder" > "$output_file"
echo "Metadata of '$photo_folder' saved to '$output_file'"
