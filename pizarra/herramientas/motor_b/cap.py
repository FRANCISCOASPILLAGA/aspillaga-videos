"""Captura de la escena 3D de La Pizarra del Hincha.
python3 cap.py pagina.html tl.json video salida.mp4 [fps] [t0] [t1]
python3 cap.py pagina.html tl.json frames carpeta t1,t2,t3"""
import sys,json,asyncio,base64,os,subprocess,time
from playwright.async_api import async_playwright
pag,tlf,mode,out=sys.argv[1:5];TL=json.load(open(tlf))
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--allow-file-access-from-files','--disable-web-security'])
        pg=await b.new_page(viewport={'width':1080,'height':1920})
        pg.on('console',lambda m: print('JS:',m.text) if m.type in('error','warning') else None)
        pg.on('pageerror',lambda e: print('PAGEERR:',e))
        await pg.goto('file:///home/claude/sim3d/web/'+pag);await pg.wait_for_function('window.ready===true',timeout=120000)
        await pg.evaluate('(d)=>window.setup(d)',TL)
        if mode=='frames':
            os.makedirs(out,exist_ok=True)
            for ts in sys.argv[5].split(','):
                t=float(ts);d=await pg.evaluate(f'window.renderAt({t})')
                open(f'{out}/t{t:06.2f}.jpg','wb').write(base64.b64decode(d.split(',')[1]))
        else:
            fps=int(sys.argv[5]) if len(sys.argv)>5 else 30;t0=float(sys.argv[6]) if len(sys.argv)>6 else 0;t1=float(sys.argv[7]) if len(sys.argv)>7 else TL['total']
            ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','image2pipe','-framerate',str(fps),'-c:v','mjpeg','-i','-','-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p','-r',str(fps),out],stdin=subprocess.PIPE)
            n0=int(round(t0*fps));n1=int(round(t1*fps));st=time.time()
            for n in range(n0,n1):
                d=await pg.evaluate(f'window.renderAt({n/fps})');ff.stdin.write(base64.b64decode(d.split(',')[1]))
                if (n-n0)%150==0: print('cuadro',n,'de',n1,round(time.time()-st,1),'s',flush=True)
            ff.stdin.close();ff.wait()
        await b.close()
asyncio.run(main())
