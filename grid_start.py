import time, os, subprocess, sys
rd=lambda f: open(f).read() if os.path.exists(f) else ""
while "BUSDONE" not in rd("data/bus.log") and not rd("data/bus.err").strip(): time.sleep(5)
time.sleep(10)
with open("data/gridlive.log","w") as o, open("data/gridlive.err","w") as e: subprocess.run([sys.executable,"grid_live.py"],stdout=o,stderr=e)
time.sleep(5)
with open("data/check_live.log","w") as o: subprocess.run([sys.executable,"-u","qmx_birdie_check.py","--yes","--out","data/check_live.json"],stdout=o,stderr=subprocess.STDOUT); o.write("CHECKDONE\n")
