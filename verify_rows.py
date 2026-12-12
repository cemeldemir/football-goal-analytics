"""Disposable runner-only browser check. No screenshots or logs of match data."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile


def verify(rows):
    chrome = shutil.which("google-chrome") or shutil.which("chromium")
    if not chrome or not rows:
        raise ValueError
    with tempfile.TemporaryDirectory(dir="/dev/shm") as folder:
        dest = Path(folder)
        for name in ("index.html", "style.css", "app.js", "results.js", "counts.js"):
            shutil.copy(Path("uat") / name, dest)
        data = json.dumps(rows, ensure_ascii=True).replace("<", r"\u003c")
        script = dest / "results.js"
        script.write_text(script.read_text().replace("const snapshot = []", "const snapshot = "+data))
        with (dest / "index.html").open("a") as f:
            f.write("""<script>
function check(ok){ if(!ok) throw Error('check') }
check(kg(0,0)==='KG YOK' && kg(0,1)==='KG YOK' && kg(2,0)==='KG YOK' && kg(1,1)==='KG VAR')
for(let d=0;d<7;d++){
  day=d
  game()
  const rows=snapshot.filter(r=>r[0]===new Date(Date.UTC(2026,11,11-d)).toISOString().slice(0,10))
  const nodes=document.querySelectorAll('.fixture')
  check(nodes.length===rows.length)
  nodes.forEach((node,i)=>{
    const [,l,h,v,a,b]=rows[i]
    check(node.querySelector('small').textContent===leagues[l].name)
    check(node.querySelector('strong').textContent===a+' – '+b)
    check(node.querySelector('.tag').textContent===(Math.min(a,b)>0?'KG VAR':'KG YOK'))
    const names=node.querySelectorAll('span')
    check(names[0].textContent===h && names[1].textContent===v)
    check(node.scrollWidth<=node.clientWidth)
  })
  check(document.documentElement.scrollWidth<=innerWidth)
}
parent.postMessage('CHECKED-'+innerWidth,'*')
</script>""")
        for width in (390,1440):
            (dest/"test.html").write_text(
                f"""<body><script>onmessage=e=>document.body.dataset.checked=e.data.split('-')[1]</script><iframe width="{width}" height="950" src="index.html"></iframe></body>""")
            result = subprocess.run([chrome,"--headless","--disable-background-networking",
                "--disable-sync","--no-first-run","--disable-breakpad","--disable-gpu",
                "--disable-dev-shm-usage",f"--user-data-dir={dest}/profile",
                "--window-size=1600,1000","--virtual-time-budget=2500","--dump-dom",(dest/"test.html").as_uri()],
                env={"HOME":folder,"PATH":os.environ["PATH"],"TMPDIR":folder},
                stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,timeout=45,check=True)
            if f"data-checked=\"{width}\"".encode() not in result.stdout:
                raise ValueError
            print("CHECKED",width,len(rows))
