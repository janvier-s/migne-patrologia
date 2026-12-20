import unittest
from ocrlib import Line, parse_alto, order_columns, infer_columns, corner_boxes, split_header

ALTO = """<?xml version="1.0"?><alto xmlns="http://www.loc.gov/standards/alto/ns-v4#"><Layout>
<Page WIDTH="2000" HEIGHT="3000"><PrintSpace>
<TextBlock><TextLine HPOS="200" VPOS="1000" WIDTH="700" HEIGHT="50"><String CONTENT="cui te" WC="0.9"/><String CONTENT="respondisse" WC="0.7"/></TextLine>
<TextLine HPOS="1050" VPOS="1000" WIDTH="700" HEIGHT="50"><String CONTENT="es neminem" WC="0.5"/></TextLine>
<TextLine HPOS="200" VPOS="100" WIDTH="80" HEIGHT="50"><String CONTENT=""/></TextLine>
</TextBlock></PrintSpace></Page></Layout></alto>"""


def L(x, y, w=700, text="t", conf=0.9):
    return Line(x=x, y=y, w=w, h=50, text=text, conf=conf)


class OcrLibTest(unittest.TestCase):
    def test_parse_alto_lines_text_and_confidence(self):
        page_w, page_h, lines = parse_alto(ALTO)
        self.assertEqual((page_w, page_h, len(lines)), (2000, 3000, 3))
        self.assertEqual(lines[0].text, "cui te respondisse")
        self.assertAlmostEqual(lines[0].conf, 0.8)
        self.assertEqual(lines[2].text, "")

    def test_columns_read_left_then_right_not_interleaved(self):
        lines = [L(1050, 1000, text="R1"), L(200, 1000, text="L1"), L(200, 1100, text="L2"), L(1050, 1100, text="R2")]
        pg = order_columns(lines, 2000, 3000)
        self.assertEqual([l.text for l in pg["left"]], ["L1", "L2"])
        self.assertEqual([l.text for l in pg["right"]], ["R1", "R2"])

    def test_header_is_top_band_and_empty_lines_dropped(self):
        lines = [L(200, 100, w=80, text="647"), L(600, 100, w=850, text="CONTRA"), L(1700, 100, w=80, text="648"), L(200, 1000, text="L1"), L(1050, 1000, text="", conf=0)]
        pg = order_columns(lines, 2000, 3000)
        self.assertEqual([l.text for l in pg["header"]], ["647", "CONTRA", "648"])
        self.assertEqual([l.text for l in pg["right"]], [])

    def test_full_width_body_line_is_not_split(self):
        lines = [L(200, 1000, w=1600, text="WIDE")]
        self.assertEqual([l.text for l in order_columns(lines, 2000, 3000)["full"]], ["WIDE"])

    def test_infer_columns_votes_through_ocr_errors(self):
        # true: leaf k has columns (2k+100, 2k+101); some observations are wrong or missing
        obs = {k: (2 * k + 100, 2 * k + 101) for k in range(20, 40)}
        obs[25] = (999, 1000)      # misread
        obs[26] = None             # unread
        obs[27] = (2 * 27 + 100, None)  # half read
        got = infer_columns(obs, leaves=range(20, 40))
        self.assertEqual(got[25], (150, 151))
        self.assertEqual(got[26], (152, 153))
        self.assertEqual(got[39], (178, 179))

    def test_infer_columns_uses_both_corners_as_votes(self):
        # left number always misread, right number correct: still resolves
        obs = {k: (7777, 2 * k + 101) for k in range(0, 8)}
        self.assertEqual(infer_columns(obs, leaves=range(0, 8))[3], (106, 107))

    def test_infer_columns_leaves_unsupported_pages_unknown(self):
        obs = {5: (12, 13)}
        self.assertIsNone(infer_columns(obs, leaves=range(0, 10))[0])

    def test_infer_columns_follows_a_jump_in_numbering(self):
        obs = {k: (2 * k, 2 * k + 1) for k in range(0, 30)}
        obs.update({k: (2 * k + 40, 2 * k + 41) for k in range(30, 60)})  # a plate pushed the numbering
        got = infer_columns(obs, leaves=range(0, 60))
        self.assertEqual(got[10], (20, 21))
        self.assertEqual(got[55], (150, 151))


    def test_corner_boxes_are_the_empty_narrow_lines_in_top_corners(self):
        lines = [L(205, 113, w=80, text="", conf=0), L(1850, 135, w=75, text="", conf=0), L(600, 113, w=850, text="TITLE"),
                 L(205, 600, w=80, text="", conf=0)]
        left, right = corner_boxes(lines, 2000, 3000)
        self.assertEqual((left.x, left.y), (205, 113))
        self.assertEqual((right.x, right.y), (1850, 135))

    def test_corner_boxes_missing_returns_none(self):
        self.assertEqual(corner_boxes([L(600, 100, w=800, text="T")], 2000, 3000), (None, None))

    def test_split_header_follows_a_tilted_header_row_and_keeps_first_body_line(self):
        lines = [L(205, 113, w=80, text="", conf=0), L(1850, 175, w=75, text="", conf=0),   # tilted: right corner 62px lower
                 L(600, 130, w=850, text="TITLE"),
                 L(200, 215, w=700, text="first body line L"), L(1050, 215, w=700, text="first body line R")]
        header, body = split_header(lines, 2000, 3000)
        self.assertEqual([l.text for l in header if l.text], ["TITLE"])
        self.assertEqual(sorted(l.text for l in body), ["first body line L", "first body line R"])

    def test_split_header_without_corners_treats_everything_as_body(self):
        lines = [L(600, 100, w=800, text="T")]
        self.assertEqual(split_header(lines, 2000, 3000), ([], lines))


if __name__ == "__main__":
    unittest.main()
