import time, runpy
while not any(k in open("data/alias.log").read() for k in ("ALIASDONE",)) and not open("data/alias.err").read().strip(): time.sleep(5)
time.sleep(5); runpy.run_path("bustest.py",run_name="__main__")
