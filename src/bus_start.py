import time, runpy
while not any(k in open("data/work/alias.log").read() for k in ("ALIASDONE",)) and not open("data/work/alias.err").read().strip(): time.sleep(5)
time.sleep(5); runpy.run_path("src/bustest.py",run_name="__main__")
