import unittest
from xie.graphics.canvas import CanvasController
from xie.graphics.canvas import EncodedTextCanvasController
from xie.graphics.canvas import BaseTextCanvasController
from xie.graphics.canvas import SvgCanvasController
from xie.graphics.canvas import TrueTypeGlyphCanvasController

class CanvasControllerTestCase(unittest.TestCase):
	def setUp(self):
		pass

	def tearDown(self):
		pass

	def test_size(self):
		canvasController = CanvasController()
		self.assertEqual(1000, canvasController.getWidth())
		self.assertEqual(1000, canvasController.getHeight())

		canvasController = CanvasController((800, 640))
		self.assertEqual(800, canvasController.getWidth())
		self.assertEqual(640, canvasController.getHeight())

class EncodedTextCanvasControllerTestCase(unittest.TestCase):
	def setUp(self):
		self.canvasController = EncodedTextCanvasController()

	def tearDown(self):
		pass

	def test_size(self):
		self.assertEqual(256, self.canvasController.getWidth())
		self.assertEqual(256, self.canvasController.getHeight())

	def test_init_getStrokeExpression(self):
		self.assertEqual("", self.canvasController.getStrokeExpression())

	def test_moveTo(self):
		self.canvasController.moveTo((20, 123))
		self.assertEqual("0.20.123", self.canvasController.getStrokeExpression())

		self.canvasController.moveTo((77, 169))
		self.assertEqual("0.77.169", self.canvasController.getStrokeExpression())

	def test_lineTo(self):
		self.canvasController.moveTo((20, 123))
		self.canvasController.lineTo((77, 169))
		self.assertEqual("0.20.123,1.77.169", self.canvasController.getStrokeExpression())

		self.canvasController.lineTo((153, 81))
		self.assertEqual("0.20.123,1.77.169,1.153.81", self.canvasController.getStrokeExpression())

	def test_qCurveTo(self):
		self.canvasController.moveTo((20, 123))
		self.canvasController.qCurveTo((77, 169), (243, 98))
		self.assertEqual("0.20.123,2.77.169,1.243.98", self.canvasController.getStrokeExpression())

		self.canvasController.qCurveTo((154, 77), (169, 88))
		self.assertEqual("0.20.123,2.77.169,1.243.98,2.154.77,1.169.88", self.canvasController.getStrokeExpression())

	def test_draw_stroke_1(self):
        # 橫
		self.canvasController.moveTo((20, 123))
		self.canvasController.lineTo((222, 123))
		self.assertEqual("0.20.123,1.222.123", self.canvasController.getStrokeExpression())

	def test_draw_stroke_2(self):
        # 豎
		self.canvasController.moveTo((124, 27))
		self.canvasController.lineTo((124, 238))
		self.assertEqual("0.124.27,1.124.238", self.canvasController.getStrokeExpression())

	def test_draw_stroke_3(self):
        # 豎彎
		self.canvasController.moveTo([43, 54])
		self.canvasController.lineTo([43, 200])
		self.canvasController.qCurveTo([75, 232], (195, 232))
		self.assertEqual("0.43.54,1.43.200,2.75.232,1.195.232", self.canvasController.getStrokeExpression())

class SvgCanvasControllerTestCase(unittest.TestCase):
	def setUp(self):
		self.canvasController = SvgCanvasController((512, 512))

	def tearDown(self):
		pass

	def test_size(self):
		self.assertEqual(512, self.canvasController.getWidth())
		self.assertEqual(512, self.canvasController.getHeight())

	def test_init_getExpression(self):
		self.assertEqual("", self.canvasController.getExpression())

	def test_moveTo_lineTo(self):
		self.canvasController.moveTo((20, 123))
		self.canvasController.lineTo((222, 123))
		self.assertEqual("M 20 123L 222 123", self.canvasController.getExpression())

	def test_qCurveTo(self):
		self.canvasController.moveTo((43, 54))
		self.canvasController.lineTo((43, 200))
		self.canvasController.qCurveTo((75, 232), (195, 232))
		self.assertEqual("M 43 54L 43 200Q 75 232 195 232", self.canvasController.getExpression())

	def test_clear(self):
		self.canvasController.moveTo((20, 123))
		self.canvasController.lineTo((222, 123))
		self.canvasController.clear()
		self.assertEqual("", self.canvasController.getExpression())

class BaseTextCanvasControllerTestCase(unittest.TestCase):
	def setUp(self):
		self.canvasController = BaseTextCanvasController()

	def tearDown(self):
		pass

	def test_init_getCharacterExpression(self):
		self.assertEqual("", self.canvasController.getCharacterExpression())

	def test_strokes_are_collected_on_post_draw(self):
		self.canvasController.onPreDrawStroke(None)
		self.canvasController.moveTo((20, 123))
		self.canvasController.lineTo((242, 123))
		self.canvasController.onPostDrawStroke(None)

		self.canvasController.onPreDrawStroke(None)
		self.canvasController.moveTo((124, 27))
		self.canvasController.lineTo((124, 238))
		self.canvasController.onPostDrawStroke(None)

		self.assertEqual("0.20.123,1.242.123/0.124.27,1.124.238",
			self.canvasController.getCharacterExpression())

	def test_empty_stroke_is_not_collected(self):
		self.canvasController.onPreDrawStroke(None)
		self.canvasController.onPostDrawStroke(None)

		self.assertEqual("", self.canvasController.getCharacterExpression())

	def test_clear(self):
		self.canvasController.onPreDrawStroke(None)
		self.canvasController.moveTo((20, 123))
		self.canvasController.lineTo((242, 123))
		self.canvasController.onPostDrawStroke(None)

		self.canvasController.clear()
		self.assertEqual("", self.canvasController.getCharacterExpression())

class FakeGlyphPen:
	def __init__(self):
		self.records = []

	def moveTo(self, p):
		self.records.append(("moveTo", p))

	def lineTo(self, p):
		self.records.append(("lineTo", p))

	def qCurveTo(self, cp, p):
		self.records.append(("qCurveTo", cp, p))

	def endPath(self):
		self.records.append(("endPath",))

class FakeGlyph:
	def __init__(self):
		self.pen = FakeGlyphPen()
		self.clearCount = 0

	def glyphPen(self):
		return self.pen

	def clear(self):
		self.clearCount += 1

class TrueTypeGlyphCanvasControllerTestCase(unittest.TestCase):
	def setUp(self):
		self.canvasController = TrueTypeGlyphCanvasController((256, 256))
		self.glyph = FakeGlyph()
		self.canvasController.changeGlyph(self.glyph)

	def tearDown(self):
		pass

	def test_changeGlyph_clears(self):
		self.assertEqual(1, self.glyph.clearCount)
		self.assertEqual([], self.glyph.pen.records)

	def test_coordinates_are_flipped_vertically(self):
		self.canvasController.moveTo((20, 123))
		self.canvasController.lineTo((222, 123))
		self.canvasController.qCurveTo((75, 232), (195, 232))

		self.assertEqual([
			("moveTo", (20, 133)),
			("lineTo", (222, 133)),
			("qCurveTo", (75, 24), (195, 24)),
		], self.glyph.pen.records)

	def test_second_moveTo_ends_previous_path(self):
		self.canvasController.moveTo((20, 123))
		self.canvasController.lineTo((222, 123))
		self.canvasController.moveTo((124, 27))
		self.canvasController.lineTo((124, 238))

		self.assertEqual([
			("moveTo", (20, 133)),
			("lineTo", (222, 133)),
			("endPath",),
			("moveTo", (124, 229)),
			("lineTo", (124, 18)),
		], self.glyph.pen.records)

class CanvasControllerHooksTestCase(unittest.TestCase):
	def test_base_methods_are_noops(self):
		canvasController = CanvasController()

		self.assertIsNone(canvasController.clear())
		self.assertIsNone(canvasController.moveTo((0, 0)))
		self.assertIsNone(canvasController.lineTo((1, 1)))
		self.assertIsNone(canvasController.qCurveTo((1, 1), (2, 2)))
		self.assertIsNone(canvasController.onPreDrawCharacter(None))
		self.assertIsNone(canvasController.onPostDrawCharacter(None))
		self.assertIsNone(canvasController.onPreDrawStroke(None))
		self.assertIsNone(canvasController.onPostDrawStroke(None))
