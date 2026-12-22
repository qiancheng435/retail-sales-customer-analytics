from xml.etree import ElementTree
from zipfile import ZipFile


def test_tableau_package():
    with ZipFile("tableau/Retail_Analytics.twbx") as book:
        assert book.testzip() is None
        root = ElementTree.fromstring(book.read("Retail_Analytics.twb"))
        paths = {c.get("dbname") for c in root.findall("./datasources/datasource/connection/named-connections/named-connection/connection")}
        assert len(paths) == 5
        assert paths | {"Retail_Analytics.twb"} == set(book.namelist())
        assert all(p.startswith("Data/") and p.endswith(".hyper") for p in paths)
    sheets = {w.get("name") for w in root.findall("./worksheets/worksheet")}
    assert len(sheets) == 12
    boards = {b.get("name"): {z.get("name") for z in b.findall("./zones/zone[@name]")}
              for b in root.findall("./dashboards/dashboard")}
    assert len(boards) == 3 and all(len(v) == 4 for v in boards.values())
    assert set.union(*boards.values()) == sheets
    actions = root.findall("./actions/action")
    assert len(actions) == 10
    for a in actions:
        s = a.find("source")
        assert s.get("worksheet") in boards[s.get("dashboard")]
        assert a.find("command/param[@name='target']").get("value") == s.get("dashboard")
        assert a.find("activation").get("auto-clear") == "true"
