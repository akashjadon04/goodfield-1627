import json, sys, unittest, xml.etree.ElementTree as ET
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import build

class BuildTests(unittest.TestCase):
    def test_source_validation(self):
        self.assertTrue(build.allowed_url("https://www.goodnewsnetwork.org/story/","goodnewsnetwork.org"))
        self.assertFalse(build.allowed_url("https://goodnewsnetwork.org.example.com/","goodnewsnetwork.org"))
        self.assertFalse(build.allowed_url("http://goodnewsnetwork.org/","goodnewsnetwork.org"))
    def test_filters(self):
        self.assertEqual(build.lens_for("Solar energy powers a village"),"Planet")
        self.assertIsNone(build.lens_for("A deadly shooting in the city"))
    def test_published_files(self):
        data=json.loads((build.ROOT/"data/stories.json").read_text())
        self.assertGreater(len(data["stories"]),5)
        ids=set()
        for s in data["stories"]:
            self.assertNotIn(s["id"],ids); ids.add(s["id"])
            ET.parse(build.ROOT/"assets"/(s["id"]+".svg"))
            self.assertTrue((build.ROOT/"stories"/(s["id"]+".html")).is_file())
            self.assertIn(s["lens"],build.LENSES)
        self.assertTrue((build.ROOT/"index.html").is_file())

if __name__ == "__main__": unittest.main()
