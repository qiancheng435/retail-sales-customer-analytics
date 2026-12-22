from xml.etree import ElementTree
from zipfile import ZipFile


def test_tableau_package():
    with ZipFile("tableau/Retail_Analytics.twbx") as book:
        assert book.testzip() is None
        root = ElementTree.fromstring(book.read("Retail_Analytics.twb"))
        paths = {
            c.get("dbname")
            for c in root.findall(
                "./datasources/datasource/connection/named-connections/named-connection/connection"
            )
        }
        assert len(paths) == 8
        assert paths | {"Retail_Analytics.twb"} == set(book.namelist())
        assert all(p.startswith("Data/") and p.endswith(".hyper") for p in paths)
    sheets = {w.get("name") for w in root.findall("./worksheets/worksheet")}
    assert len(sheets) == 24
    boards = {
        b.get("name"): {z.get("name") for z in b.findall("./zones/zone[@name]")}
        for b in root.findall("./dashboards/dashboard")
    }
    assert len(boards) == 6 and all(len(v) == 4 for v in boards.values())
    assert set.union(*boards.values()) == sheets
    hidden = root.findall("./windows/window[@hidden='true'][@class='worksheet']")
    assert {w.get("name") for w in hidden} == sheets
    assert all(w.find("cards") is not None for w in hidden)
    actions = root.findall("./actions/action")
    assert len(actions) == 22
    for a in actions:
        s = a.find("source")
        assert s.get("worksheet") in boards[s.get("dashboard")]
        assert a.find("command/param[@name='target']").get("value") == s.get(
            "dashboard"
        )
        assert a.find("activation").get("auto-clear") == "true"


def test_readme_tableau_links():
    import re
    from pathlib import Path
    from struct import unpack

    previews = re.findall(
        r"\[!\[[^\]]+\]\((tableau/screenshots/\w+\.png)\)\]\((https://public.tableau.com/[^)]+)\)",
        Path("README.md").read_text(),
    )
    assert len(previews) == 6
    assert {Path(image).stem for image, _ in previews} == {
        "SalesOverview",
        "CustomerInsights",
        "PromotionPerformance",
        "Targeting",
        "CampaignAudiences",
        "DisplayStudy",
    }
    for image, target in previews:
        assert target == (
            "https://public.tableau.com/views/Retail_Analytics_17979172058300/"
            + Path(image).stem
            + "?:showVizHome=no&:embed=yes&:tabs=yes&:toolbar=yes"
        )
        header = Path(image).read_bytes()[:24]
        assert header.startswith(b"\x89PNG\r\n\x1a\n")
        assert unpack(">II", header[16:24]) == (2400, 1616)


def test_visual_encodings():
    with ZipFile("tableau/Retail_Analytics.twbx") as book:
        root = ElementTree.fromstring(book.read("Retail_Analytics.twb"))
    marks = root.findall(".//pane/mark")
    assert {"Line", "Square", "Circle", "Bar", "GanttBar"} <= {
        m.get("class") for m in marks
    }
    ranges = [
        p for p in root.findall(".//pane") if p.find("mark").get("class") == "GanttBar"
    ]
    assert len(ranges) == 1
    assert "Span" in ranges[0].find("encodings/size").get("column")
    assert len(root.findall(".//encodings/lod")) == 2
