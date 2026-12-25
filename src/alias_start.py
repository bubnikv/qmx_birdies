"""waits for longsweep.py to finish (LONGDONE), then runs alias_rec.py"""
import time, runpy
while True:
    s=open("data/work/longsweep.log").read()
    if "LONGDONE" in s: break
    if "Traceback" in s: print("longsweep failed, starting anyway",flush=True); break
    time.sleep(3)
time.sleep(5); print("start",time.strftime("%T"),flush=True)
runpy.run_path("src/alias_rec.py",run_name="__main__")
