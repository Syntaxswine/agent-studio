from pathlib import Path
import subprocess,sys
root=Path(__file__).resolve().parent
for name in ["study.py","animation.py"]:
 subprocess.run([sys.executable,"-B",str(root/name)],cwd=root,check=True)
