import json, os, shutil, subprocess, tempfile, threading, webbrowser, mimetypes, sys
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit, parse_qs, quote
import base64

ROOT=Path(__file__).resolve().parent
LIMIT=250*1024*1024
AUDIO={'.mp3','.wav','.flac','.ogg','.oga','.opus','.m4a','.aac','.aif','.aiff','.wma','.mka','.ac3','.alac','.amr','.caf','.m4b','.mp2'}
VIDEO={'.mp4','.mov','.mkv','.webm','.avi','.m4v','.mpg','.mpeg','.ts','.mts','.3gp','.wmv','.flv'}
IMAGES={'.jpg','.jpeg','.png','.webp','.tiff','.tif','.heic','.heif','.gif','.avif','.bmp','.dng'}

def cmd(args):
    p=subprocess.run(args,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=180)
    if p.returncode: raise ValueError(p.stderr.decode('utf-8','replace')[-1000:] or 'No se pudo procesar el formato.')
    return p.stdout

def probe(p):
    return json.loads(cmd(['ffprobe','-v','error','-show_format','-show_streams','-show_chapters','-of','json',str(p)]))

def tags(probed):
    found=[]
    for k in (probed.get('format',{}).get('tags') or {}): found.append('archivo: '+k)
    for s in probed.get('streams',[]):
        for k in (s.get('tags') or {}): found.append('pista '+str(s['index'])+': '+k)
    for c in probed.get('chapters',[]):
        for k in (c.get('tags') or {}): found.append('capítulo: '+k)
    return found

def audio_hash(p):
    try:
        return cmd(['ffmpeg','-nostdin','-v','error','-i',str(p),'-map','0:a','-c','copy','-f','streamhash','-hash','sha256','-']).decode().strip() or None
    except Exception: return None

def technical_markers(path):
    # Informe indicativo de cadenas de codificador, no modifica las tramas.
    markers={b'Lavf',b'Lavc',b'LAME',b'Xing',b'Info',b'VBRI'}
    found=set()
    with path.open('rb') as f:
        tail=b''
        while True:
            chunk=f.read(1024*1024)
            if not chunk: break
            data=tail+chunk
            found.update(m for m in markers if m in data)
            tail=data[-8:]
    return sorted(m.decode('ascii') for m in found)

def clean(src,out,ext):
    if ext in AUDIO|VIDEO:
        if not shutil.which('ffmpeg') or not shutil.which('ffprobe'): raise ValueError('Instala FFmpeg y FFprobe para procesar audio o video.')
        before=probe(src)
        maps=['-map','0:a'] if ext in AUDIO else ['-map','0:V?','-map','0:a?','-map','0:s?']
        opts=['-map_metadata','-1','-map_metadata:s','-1','-map_chapters','-1','-c','copy','-fflags','+bitexact']
        if ext=='.mp3': opts+=['-id3v2_version','0','-write_id3v1','0']
        cmd(['ffmpeg','-nostdin','-v','error','-y','-i',str(src),*maps,*opts,str(out)])
        after=probe(out)
        h1,h2=audio_hash(src),audio_hash(out)
        return {'before':tags(before),'after':tags(after),'audio':('identical' if h1==h2 else 'different') if h1 and h2 else 'unavailable','method':'Copia directa de pistas, sin recodificación','technical':technical_markers(out) if ext=='.mp3' else None,'note':'Las etiquetas técnicas generadas por el contenedor pueden permanecer. No se conservan portadas adjuntas ni capítulos; en video se excluyen adjuntos y pistas de datos.'}
    if ext in IMAGES:
        if not shutil.which('exiftool'): raise ValueError('Instala ExifTool para habilitar imágenes.')
        def image_tags(p):
            d=json.loads(cmd(['exiftool','-G1','-s','-j',str(p)]))[0]
            return [k for k in d if k!='SourceFile' and not k.startswith(('File:','System:','ExifTool:','Composite:','JPEG:','PNG:','RIFF:','GIF:','BMP:'))]
        before=image_tags(src)
        shutil.copyfile(src,out)
        cmd(['exiftool','-overwrite_original','-all=',str(out)])
        return {'before':before,'after':image_tags(out),'audio':'unavailable','method':'Eliminación de etiquetas con ExifTool','note':'Algunos datos técnicos o propietarios pueden permanecer. Al eliminar perfiles de color u orientación, la apariencia podría cambiar.'}
    if ext=='.pdf':
        try: import pikepdf
        except ImportError: raise ValueError('Para PDF instala pikepdf: python -m pip install pikepdf')
        with pikepdf.open(src) as pdf:
            before=[str(k) for k in pdf.docinfo.keys()]
            if '/Metadata' in pdf.Root: before.append('XMP del documento')
            if '/Info' in pdf.trailer: del pdf.trailer['/Info']
            if '/Metadata' in pdf.Root: del pdf.Root['/Metadata']
            pdf.save(out)
        with pikepdf.open(out) as pdf:
            after=[str(k) for k in pdf.docinfo.keys()]
            if '/Metadata' in pdf.Root: after.append('XMP del documento')
        return {'before':before,'after':after,'audio':'unavailable','method':'Reescritura de metadatos principales del PDF','note':'No elimina texto, firmas, anotaciones, adjuntos ni metadatos de objetos internos. Puede invalidar firmas digitales.'}
    raise ValueError('Formato no compatible. No se devolverá una copia sin limpiar.')

class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args): pass
    def send_json(self,obj,status=200):
        b=json.dumps(obj,ensure_ascii=False).encode(); self.send_response(status); self.send_header('Content-Type','application/json; charset=utf-8'); self.send_header('Content-Length',str(len(b))); self.end_headers(); self.wfile.write(b)
    def do_GET(self):
        if self.path=='/':
            b=(ROOT/'index.html').read_bytes(); self.send_response(200); self.send_header('Content-Type','text/html; charset=utf-8'); self.send_header('Content-Length',str(len(b))); self.end_headers(); self.wfile.write(b)
        elif self.path=='/status':
            self.send_json({'ffmpeg':bool(shutil.which('ffmpeg') and shutil.which('ffprobe')),'exiftool':bool(shutil.which('exiftool'))})
        else: self.send_error(404)
    def do_POST(self):
        if urlsplit(self.path).path!='/clean': return self.send_error(404)
        if self.headers.get('X-Local-Cleaner')!='1': return self.send_json({'error':'Solicitud no válida.'},403)
        try:
            length=int(self.headers.get('Content-Length','0'))
            if not 0<length<=LIMIT: raise ValueError('Tamaño inválido. Máximo 250 MiB por archivo.')
            name=parse_qs(urlsplit(self.path).query).get('name',['archivo'])[0]
            ext=Path(name).suffix.lower()
            if ext not in AUDIO|VIDEO|IMAGES|{'.pdf'}: raise ValueError('Formato no compatible.')
            with tempfile.TemporaryDirectory(prefix='clean-local-') as tmp:
                src=Path(tmp)/('input'+ext); out=Path(tmp)/('output'+ext)
                with src.open('wb') as f:
                    remaining=length
                    while remaining:
                        b=self.rfile.read(min(remaining,1024*1024))
                        if not b: raise ValueError('Carga incompleta.')
                        f.write(b); remaining-=len(b)
                report=clean(src,out,ext)
                if not out.exists() or not out.stat().st_size: raise ValueError('Salida vacía.')
                report['beforeBytes']=length; report['afterBytes']=out.stat().st_size
                header=base64.b64encode(json.dumps(report,ensure_ascii=False).encode()).decode()
                self.send_response(200); self.send_header('Content-Type','application/octet-stream'); self.send_header('X-Clean-Report',header); self.send_header('Content-Length',str(out.stat().st_size)); self.end_headers()
                with out.open('rb') as f: shutil.copyfileobj(f,self.wfile)
        except (BrokenPipeError,ConnectionResetError): pass
        except Exception as e: self.send_json({'error':str(e)},400)

if __name__=='__main__':
    server=ThreadingHTTPServer(('127.0.0.1',0),Handler)
    url=f'http://127.0.0.1:{server.server_port}/'
    print('Limpiador de metadatos:',url,'\nPresiona Ctrl+C para cerrar.',flush=True)
    if '--no-browser' not in sys.argv: threading.Timer(.3,lambda:webbrowser.open(url)).start()
    try: server.serve_forever()
    except KeyboardInterrupt: pass
    finally: server.server_close()
