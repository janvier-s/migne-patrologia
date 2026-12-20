import json, tempfile, unittest
from pathlib import Path
from assemble import assemble_leaf, column_index

def line(x, y, w, text, wc="0.9"):
    s = f'<String CONTENT="{text}" WC="{wc}"/>' if text else '<String CONTENT=""/>'
    return f'<TextLine HPOS="{x}" VPOS="{y}" WIDTH="{w}" HEIGHT="50">{s}</TextLine>'

ALTO = ('<alto xmlns="http://www.loc.gov/standards/alto/ns-v4#"><Layout><Page WIDTH="2000" HEIGHT="3000"><PrintSpace><TextBlock>'
        + line(205, 113, 80, "") + line(1850, 120, 75, "") + line(600, 118, 850, "CONTRA JULIANUM")
        + line(1050, 215, 700, "R1") + line(200, 215, 700, "L1") + line(200, 265, 700, "L2") + line(1050, 265, 700, "R2")
        + '</TextBlock></PrintSpace></Page></Layout></alto>')


class AssembleTest(unittest.TestCase):
    def test_assemble_leaf_columns_in_reading_order_with_header(self):
        r = assemble_leaf(7, ALTO, (191, 192))
        self.assertEqual(r["leaf"], 7)
        self.assertEqual(r["columns"], {"left": 191, "right": 192})
        self.assertEqual(r["header"], "CONTRA JULIANUM")
        self.assertEqual(r["text"]["left"], ["L1", "L2"])
        self.assertEqual(r["text"]["right"], ["R1", "R2"])

    def test_unknown_columns_stay_none(self):
        r = assemble_leaf(7, ALTO, None)
        self.assertEqual(r["columns"], {"left": None, "right": None})

    def test_column_index_maps_both_columns_to_their_leaf(self):
        pages = [{"leaf": 7, "columns": {"left": 191, "right": 192}}, {"leaf": 8, "columns": {"left": None, "right": None}}]
        self.assertEqual(column_index(pages), {191: 7, 192: 7})


if __name__ == "__main__":
    unittest.main()
