#!/usr/bin/env python3
"""Select immutable generated output only when every generation input is unchanged."""
import subprocess,sys
INPUTS=["*.proto","codegen/","http/","buf.yaml","buf.lock","Makefile","release.sh"]
def reusable(source,code,ref):
 p=subprocess.run(["git","-C",source,"describe","--tags","--abbrev=0","--match","v[0-9]*-dev.*",ref],capture_output=True,text=True)
 if p.returncode:return None
 tag=p.stdout.strip()
 diff=subprocess.run(["git","-C",source,"diff","--quiet",tag,ref,"--",*INPUTS])
 if diff.returncode==1:return None
 diff.check_returncode()
 p=subprocess.run(["git","-C",code,"rev-parse","--verify","refs/tags/"+tag+"^{commit}"],capture_output=True,text=True)
 if p.returncode:return None
 return tag,p.stdout.strip()
if __name__=="__main__":
 if sys.argv[1:]==["--inputs"]:
  print("\n".join(INPUTS));raise SystemExit(0)
 result=reusable(*sys.argv[1:])
 if result:print(*result)
