import asyncio,sys,base64,subprocess,time,json,numpy as np,cv2
sys.path.insert(0,'/home/claude/ep3/web'); import post
from playwright.async_api import async_playwright
ARGS=["--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist"]
async def main():
    port=sys.argv[1]; mode=sys.argv[2]
    srv=subprocess.Popen(["python3","-m","http.server",port],cwd="/home/claude/ep3/web",stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); time.sleep(1)
    async with async_playwright() as p:
        b=await p.chromium.launch(args=ARGS)
        pg=await b.new_page(viewport={"width":1920,"height":1080})
        pg.on("console",lambda m: print("JS:",m.text) if m.type in("error",) else None)
        pg.on("pageerror",lambda e: print("PAGEERR",e))
        t0=time.time(); await pg.goto(f"http://localhost:{port}/index.html"); await pg.wait_for_function("window.ready===true",timeout=240000); print("load",round(time.time()-t0,1),flush=True)
        if mode=="stills":
            for spec in sys.argv[3:]:
                name,u,T,t=spec.split(":"); t0=time.time()
                d=await pg.evaluate(f"renderShot('{name}',{u},{T},{t})")
                img=cv2.imdecode(np.frombuffer(base64.b64decode(d.split(',')[1]),np.uint8),1)
                cv2.imwrite(f"/home/claude/ep3/stills/{name}_{u}.jpg",img); print("still",spec,round(time.time()-t0,1),flush=True)
        else: # mode=shots jobs.json idx-list
            jobs=json.load(open(sys.argv[3])); sel=[int(x) for x in sys.argv[4].split(",")]
            for k in sel:
                j=jobs[k]; out=j.get('out') or f"/home/claude/ep3/shots/{k:03d}_{j['name']}.mp4"; tmp=out[:-4]+".tmp.mp4"
                n=int(round(j['T']*24))
                ff=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s","1920x1080","-r","24","-i","-","-c:v","libx264","-crf","17","-preset","veryfast","-pix_fmt","yuv420p",tmp],stdin=subprocess.PIPE)
                for i in range(n):
                    u=i/max(1,n-1); t=j['t0']+i/24
                    d=await pg.evaluate(f"renderShot('{j['name']}',{u},{j['T']},{t})")
                    img=cv2.imdecode(np.frombuffer(base64.b64decode(d.split(',')[1]),np.uint8),1)
                    ff.stdin.write(post.finish(img,j,u,t,i+int(j['t0']*24)).tobytes())
                ff.stdin.close(); ff.wait()
                if ff.returncode==0: import os; os.replace(tmp,out)
                print("done",k,j['name'],flush=True)
        await b.close()
    srv.kill()
asyncio.run(main())
