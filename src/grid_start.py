import time, os, subprocess, sys
rd=lambda f: open(f).read() if os.path.exists(f) else ""
while "BUSDONE" not in rd("data/work/bus.log") and not rd("data/work/bus.err").strip(): time.sleep(5)
time.sleep(10)
with open("data/work/gridlive.log","w") as o, open("data/work/gridlive.err","w") as e: subprocess.run([sys.executable,"src/grid_live.py"],stdout=o,stderr=e)
time.sleep(5)
with open("data/work/check_live.log","w") as o: subprocess.run([sys.executable,"-u","src/qmx_birdie_check.py","--yes","--out","data/check_dummy_load.json"],stdout=o,stderr=subprocess.STDOUT); o.write("CHECKDONE\n")
