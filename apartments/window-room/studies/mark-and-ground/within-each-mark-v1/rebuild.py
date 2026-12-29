from pathlib import Path
import subprocess,sys
r=Path(__file__).resolve().parent
for f in ['study.py','animation.py','value_control.py']:subprocess.run([sys.executable,'-B',f],cwd=r,check=True)
