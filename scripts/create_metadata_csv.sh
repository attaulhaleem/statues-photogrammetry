#!/bin/bash
# Export selected EXIF tags of each dataset into CSV files
cd "$(dirname "$0")/.."
DATASETS_FOLDER="datasets"

for d in $DATASETS_FOLDER/*/; do
    dataset_name=$(basename "$d")
    output_file="$DATASETS_FOLDER/$dataset_name/metadata.csv"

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
        "$d" > "$output_file"
    echo "Metadata for '$dataset_name' saved to '$output_file'"
done

