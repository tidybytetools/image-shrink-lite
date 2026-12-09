<p>
  <a href="https://github.com/tidybytetools">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/tidybytetools/base64-lite/main/assets/tidybytetools-lockup-dark.png">
      <img alt="Tidy Byte Tools" src="https://raw.githubusercontent.com/tidybytetools/base64-lite/main/assets/tidybytetools-lockup-light.png" height="44">
    </picture>
  </a>
</p>

# image-shrink-lite

[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](https://github.com/tidybytetools/image-shrink-lite/blob/main/LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/)
[![Tests](https://github.com/tidybytetools/image-shrink-lite/actions/workflows/tests.yml/badge.svg)](https://github.com/tidybytetools/image-shrink-lite/actions/workflows/tests.yml)

Free tool that converts and compresses images on your computer to WebP, JPEG or PNG. It can shrink big photos, turns phone photos the right way up, and removes hidden photo data (EXIF and GPS) by default.

Need it at scale in the cloud? The pay-per-use [Image Converter: WebP, JPEG, PNG](https://apify.com/tidybytetools/image-converter-compressor?utm_source=github&utm_medium=readme&utm_campaign=image-shrink-lite) on Apify costs $0.002 per image up to 500 KB, $0.003 per larger image, failed images free. It takes image links, base64 images or a scraper's dataset, reads HEIC, and gives one zip of all files in the cloud.

Plain code, not AI, so the same input always gives the same output. Runs on your own computer. Your files are never changed. MIT license. Python 3.10 and newer, on Windows, Mac and Linux.

Also searched as: ES: comprimir imágenes, convertir a WebP / PT: comprimir imagens / DE: Bilder komprimieren / FR: compresser des images / JA: 画像圧縮 WebP変換

## Install

```
pip install git+https://github.com/tidybytetools/image-shrink-lite
```

Or use pipx, which keeps it in its own space: `pipx install git+https://github.com/tidybytetools/image-shrink-lite`

## Example

A real run on the sample file in this repo:

```
$ image-shrink-lite samples/photo.jpg -o small --max-width 1200
OK   samples/photo.jpg -> small/photo.webp (247.9 KB -> 7.4 KB, 97% smaller, 1200x750)
1 done, 0 skipped, 0 failed. 247.9 KB -> 7.4 KB
```

## Use it

```
image-shrink-lite photo.jpg                   # writes photo.webp next to it
image-shrink-lite photos/ -o small/ --to jpeg --quality 75
image-shrink-lite banner.png --max-width 1200 --to webp
image-shrink-lite photo.jpg --keep-exif       # keep camera and GPS data
```

Run `image-shrink-lite --help` to see every option.

## Good to know

- It never changes your input. It writes a new file, and it will not replace a file that is already there unless you add `--overwrite`.
- New files are written to a temporary name first and then moved into place, so a crash never leaves a half-written file.
- Exit codes: `0` all good, `1` some items failed or need a look, `2` bad input or options. Handy in scripts and CI.
- Add `-v` to see what it is doing.

## Honest limits (this is the free version)

- Files on your computer only. No links and no zip output.
- No HEIC/HEIF (iPhone) photos.
- One picture at a time, one after another (no parallel work).

Need more? The [Image Converter: WebP, JPEG, PNG](https://apify.com/tidybytetools/image-converter-compressor?utm_source=github&utm_medium=readme&utm_campaign=image-shrink-lite) actor on Apify takes image links, base64 images or a scraper's dataset, reads HEIC, and gives one zip of all files in the cloud.

## Tests

```
python -m unittest discover -s tests -v
```

## Links

- [Apify cloud version](https://apify.com/tidybytetools/image-converter-compressor?utm_source=github&utm_medium=readme&utm_campaign=image-shrink-lite)
- [Tidy Byte Tools](https://tidybytetools.com/?utm_source=github&utm_medium=readme&utm_campaign=image-shrink-lite): more free and paid developer tools

Made by Tidy Byte Tools. If this helped, a star helps others find it.
