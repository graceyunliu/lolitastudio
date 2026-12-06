import time, os, sys
sys.argv=["probe"]
import probe
ui=probe.ui
def t(fn,*a):
    s=time.perf_counter(); r=fn(*a); return (time.perf_counter()-s)*1000, r
ui.state("jiuweihu4"); ui.upcoming()
print("switch: state changfengyao after jiuweihu4 %.0f ms" % t(ui.state,"changfengyao")[0])
for pid in ("jiuweihu4","changfengyao"):
    sid=ui.state(pid)["shots"][0]["id"]
    print("open a shot %s %s warm %.0f ms" % (pid, sid, min(t(ui.shot_detail,pid,sid)[0] for _ in range(3))))
print("blocked:", len(probe.BLOCKED))
