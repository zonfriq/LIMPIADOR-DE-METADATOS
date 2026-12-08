![Limpiador de metadatos](docs/cover.webp)

# LIMPIADOR DE METADATOS

Quita etiquetas de archivos antes de compartirlos. La aplicación se abre en el navegador, pero procesa todo en tu computadora: el servidor escucha solo en `127.0.0.1` y no envía archivos a servicios externos.

## Cómo usarlo

1. Instala [Python 3](https://www.python.org/downloads/) y las herramientas que necesites (ver abajo).
2. En Windows, abre `INICIAR_WINDOWS.bat`. En Linux, ejecuta `sh INICIAR_LINUX.sh` desde la carpeta del proyecto. También puedes iniciar con `python3 app.py`.
3. Agrega hasta 10 archivos por lote, de hasta 250 MiB cada uno. Procesa el lote y descarga las copias por separado o en un ZIP. La terminal muestra el enlace local; Ctrl+C detiene el servidor.

Los originales no se sobrescriben. Los archivos temporales de cada operación se limpian al finalizar normalmente. El informe compara las etiquetas que detectaron las herramientas; no garantiza que se haya quitado todo.

## Formatos

| Tipo | Herramienta | Extensiones admitidas por la app |
| --- | --- | --- |
| Audio | FFmpeg y FFprobe en el PATH | MP3, WAV, FLAC, OGG, OGA, OPUS, M4A, AAC, AIF, AIFF, WMA, MKA, AC3, ALAC, AMR, CAF, M4B, MP2 |
| Video | FFmpeg y FFprobe en el PATH | MP4, MOV, MKV, WEBM, AVI, M4V, MPG, MPEG, TS, MTS, 3GP, WMV, FLV |
| Imagen | ExifTool en el PATH | JPG, JPEG, PNG, WEBP, TIFF, TIF, HEIC, HEIF, GIF, AVIF, BMP, DNG |
| Documento | pikepdf (`python -m pip install pikepdf`) | PDF |

La compatibilidad final depende del archivo y de la versión de las herramientas instaladas. En Linux Mint puedes instalar FFmpeg y ExifTool con `sudo apt install ffmpeg libimage-exiftool-perl`. Para pikepdf, usa de preferencia un entorno virtual.

## Qué se conserva y qué no

- **Audio y video:** copia de pistas sin recodificar. Se quitan capítulos, portadas y adjuntos; en video, también las pistas de datos. Pueden quedar etiquetas técnicas del contenedor. El hash compara las pistas de audio, no el archivo completo.
- **Imágenes:** quitar perfiles de color u orientación puede cambiar cómo se ve el archivo. Algunos campos técnicos o propietarios pueden conservarse.
- **PDF:** se quitan los metadatos principales, no el texto, anotaciones, archivos adjuntos ni metadatos de objetos internos. Reescribir el documento puede invalidar firmas digitales.

No es una herramienta para censurar contenido o eliminar información visible dentro del archivo.
