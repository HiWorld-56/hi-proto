import importlib.util,pathlib,subprocess,tempfile,unittest
spec=importlib.util.spec_from_file_location("reuse",pathlib.Path(__file__).with_name("reusable-generated.py"));reuse=importlib.util.module_from_spec(spec);spec.loader.exec_module(reuse)
class Reuse(unittest.TestCase):
 def setUp(self):
  self.temp=tempfile.TemporaryDirectory();self.root=pathlib.Path(self.temp.name)
  self.source=self.root/"source";self.code=self.root/"code"
  for p in [self.source,self.code]:
   p.mkdir();self.git(p,"init","-q");self.git(p,"config","user.email","ci-test@example.invalid");self.git(p,"config","user.name","CI test")
  (self.source/"test.proto").write_text('syntax="proto3";');(self.source/"VERSION").write_text("1.2.3")
  (self.code/"generated").write_text("verified output")
  for p in [self.source,self.code]:self.commit(p);self.git(p,"tag","v1.2.3-dev.1")
 def tearDown(self):self.temp.cleanup()
 def git(self,p,*args):return subprocess.check_output(["git","-C",str(p),*args],text=True).strip()
 def commit(self,p):self.git(p,"add",".");self.git(p,"commit","-qm","test state")
 def choose(self):return reuse.reusable(str(self.source),str(self.code),"HEAD")
 def test_version_only_uses_exact_tagged_output(self):
  (self.source/"VERSION").write_text("1.2.4");self.commit(self.source)
  self.assertEqual(self.choose(),("v1.2.3-dev.1",self.git(self.code,"rev-parse","HEAD")))
 def test_changed_contract_is_not_reused(self):
  (self.source/"test.proto").write_text('syntax="proto3";message Added {}');self.commit(self.source);self.assertIsNone(self.choose())
 def test_changed_gateway_is_not_reused(self):
  (self.source/"http").mkdir();(self.source/"http/ai.yaml").write_text("changed");self.commit(self.source);self.assertIsNone(self.choose())
 def test_missing_output_tag_is_not_reused(self):
  self.git(self.code,"tag","-d","v1.2.3-dev.1");self.assertIsNone(self.choose())
if __name__=="__main__":unittest.main()
