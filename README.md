![Limpiador de metadatos: una prueba con MP3 pasó de cuatro etiquetas detectadas a cero](docs/portada-limpiador-terminal.webp)

# LIMPIADOR DE METADATOS

Hice esta app para quitar datos como el autor de un PDF o la ubicación guardada en una foto antes de compartir el archivo. Se abre en el navegador y trabaja en tu compu, sin subir nada. Te devuelve una copia y deja el original como estaba.

## Cómo usarlo

1. Instalá [Python 3](https://www.python.org/downloads/) y la herramienta que corresponda al archivo que querés limpiar.
2. En Windows, abrí `INICIAR_WINDOWS.bat`. En Linux, ejecutá `sh INICIAR_LINUX.sh` desde la carpeta del proyecto. También podés usar `python3 app.py`.
3. Agregá los archivos y descargá las copias por separado o en un ZIP. Podés procesar hasta 10 archivos a la vez, de hasta 250 MiB cada uno.

Si no se abre el navegador, usá el enlace que aparece en la terminal. Para cerrar la app, presioná Ctrl+C ahí mismo.

## Qué necesitás

- **Audio y video:** FFmpeg y FFprobe en el PATH.
- **Imágenes:** ExifTool en el PATH.
- **PDF:** pikepdf. Instalalo con `python -m pip install pikepdf`, de preferencia en un entorno virtual.

En Linux Mint podés instalar FFmpeg y ExifTool con `sudo apt install ffmpeg libimage-exiftool-perl`.

<details>
<summary>Ver todas las extensiones</summary>

| Tipo | Extensiones |
| --- | --- |
| Audio | MP3, WAV, FLAC, OGG, OGA, OPUS, M4A, AAC, AIF, AIFF, WMA, MKA, AC3, ALAC, AMR, CAF, M4B, MP2 |
| Video | MP4, MOV, MKV, WEBM, AVI, M4V, MPG, MPEG, TS, MTS, 3GP, WMV, FLV |
| Imagen | JPG, JPEG, PNG, WEBP, TIFF, TIF, HEIC, HEIF, GIF, AVIF, BMP, DNG |
| PDF | PDF |

</details>

## Qué revisar antes de compartir

- **Audio y video:** las pistas se copian sin recodificar. Se quitan capítulos, portadas y adjuntos; en video, también las pistas de datos. Pueden quedar etiquetas técnicas. El hash del informe compara las pistas de audio, no el archivo entero.
- **Imágenes:** al quitar datos de orientación o color, la copia puede verse distinta. Algunas etiquetas técnicas pueden seguir ahí.
- **PDF:** se limpian los metadatos principales. El texto, las notas y los adjuntos se quedan, y una firma digital puede dejar de ser válida.

El informe solo muestra las etiquetas que la app pudo leer. Si el dato aparece dentro de la foto, el video o el documento, vas a tener que quitarlo aparte.
