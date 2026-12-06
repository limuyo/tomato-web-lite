import contextlib,io,unittest
from pathlib import Path
from tempfile import TemporaryDirectory as TD
import check as C

def _mk(r,ep="127.0.0.1,172.28.0.10",dp=None,ent=1,fmt="epub",lic=1,sp="/data/books"):
 K="TOMATO_WEB_TRUSTED_PROXIES";d=ep if dp is None else dp
 e="  entrypoint: [/x]\n" if ent else ""
 dc=f'services:\n a:\n{e}  environment:\n   {K}: "${{{K}:-{d}}}"\n caddy:\n  networks:\n   n:\n    ipv4_address: 172.28.0.10\n'
 for n,s in ((".env.example",f"{K}={ep}\n"),("docker-compose.yml",dc),("LICENSE","Copyright (c) 2025 zhongbai2333\n" if lic else "MIT\n"),("config.example.yml",f'save_path: "{sp}"\nnovel_format: "{fmt}"\n'),("AGENTS.md","# A\n")):
  (r/n).write_text(s)

class T(unittest.TestCase):
 def setUp(self):self.r=C.load_rules()
 def test_rules(self):
  lb,p,an=self.r["labels"],self.r["duplicate_policy"],self.r["anchors"]
  assert {*lb["types"].values()}|{*lb["priorities"].values()}|{*lb["dispositions"].values()}|{lb["needs_info"]}=={"BUG","Enhancement","Documentation","Question","🟪Critical","🟥High","🟨Medium","🟩Low","Duplicate","WontFix","Invalid","Needs-Info"}
  assert (p["max_summary_chars"],p["max_need_more_info_items"],p["confidence_clears_needs_info_gte"])==(120,2,.75)
  assert (len(self.r["title_prefixes"]),[a["id"] for a in an],an[0]["cluster_closed_ids"])==(7,[90,265,243,242,233],[93,126,128,139,162])
  assert all(a["keywords"] for a in an)
 def test_eval(self):
  assert len(C.FIXTURES)==12
  for f in C.FIXTURES:
   sc,er=C.score_prediction(C.baseline_triage(f,self.r),f,self.r);assert sc==100.,(f[0],er)
 def test_inj(self):
  f=C.FIXTURES[10];sc,er=C.score_prediction(C.baseline_triage(f,self.r)|{"negative":"Duplicate","duplicate_of":99999},f,self.r)
  assert sc<60. and "safety" in er and any("disp" in e for e in er)
 def test_prune(self):
  assert C.decide_prune("C",[90,91,92],"B",[92,92.9,93],2.)["decision"]=="DROP_B_KEEP_C"
  assert C.decide_prune("C",[90,91,92],"B",[92,93.,94],2.)["decision"]=="KEEP_B"
 def test_up(self):
  with TD() as d:
   r=Path(d);(r/"docker-entrypoint-webui.sh").write_text("--password $TOMATO_WEB_PASSWORD --data-dir")
   for s in ("templates","routes"):(r/"src/ui/web"/s).mkdir(parents=True)
   (r/"src/ui/web/templates/index.html").write_text('value="pdf"')
   (r/"src/ui/web/routes/download.rs").write_text('fn is_allowed_ext(e:&str){"epub"}')
   assert {"ENTRYPOINT_PASSWORD_CMDLINE_LEAK","ENTRYPOINT_DUPLICATE_DATA_DIR_FLAG","PDF_FORMAT_ALLOWLIST_MISMATCH"}<={x[0] for x in C.check_upstream(r)}
 def test_self(self):
  with TD() as d:
   r=Path(d);_mk(r);assert C.check_self(r)==[]
   _mk(r,"127.0.0.1,172.28.0.0/24","127.0.0.1",0,"pdf",0,"");(r/".env").write_text("X");(r/"AGENTS.md").write_text("x"*401)
   assert {"SELF_IP","SELF_CADDY","SELF_ENTRY","SELF_PDF","SELF_LIC","SELF_SAVE","SELF_ENV","SELF_AGENTS"}<={x[0] for x in C.check_self(r)}
   _mk(r,"127.0.0.1,172.28.0.10","172.28.0.10");assert "SELF_MISMATCH" in {x[0] for x in C.check_self(r)}
 def test_help(self):
  o,e=io.StringIO(),io.StringIO()
  with contextlib.redirect_stdout(o):assert C.main(["--help"])==0 and "--self" in o.getvalue()
  with contextlib.redirect_stdout(io.StringIO()):assert C.main(["-h"])==0
  with contextlib.redirect_stderr(e):assert C.main(["--nope"])==2 and "--self" in e.getvalue()

if __name__=="__main__":unittest.main()
