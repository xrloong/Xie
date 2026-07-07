import unittest

from xie.graphics.segment import BeelineSegment
from xie.graphics.segment import QCurveSegment
from xie.graphics.segment import SegmentFactory
from xie.graphics.shape import Pane
from xie.graphics.stroke_path import StrokePath
import xie.graphics.stroke_path as stroke_path

class StrokePathTestCase(unittest.TestCase):
	def setUp(self):
		self.path_1=StrokePath([BeelineSegment((100, 0)), BeelineSegment((0, 50))])
		self.path_2=StrokePath([QCurveSegment((50, -50), (100, 0))])

	def tearDown(self):
		pass

	def test_equality(self):
		self.assertEqual(self.path_1, StrokePath([BeelineSegment((100, 0)), BeelineSegment((0, 50))]))
		self.assertNotEqual(self.path_1, self.path_2)
		self.assertNotEqual(self.path_1, StrokePath([BeelineSegment((100, 0))]))

	def test_str_repr(self):
		self.assertEqual(str(self.path_1), "Beeline((100, 0))-Beeline((0, 50))")
		self.assertEqual(repr(self.path_1), "StrokePath(Beeline((100, 0)),Beeline((0, 50)))")

	def test_getSegments(self):
		self.assertEqual(self.path_1.getSegments(), [BeelineSegment((100, 0)), BeelineSegment((0, 50))])

	def test_computeBoundary_beeline(self):
		self.assertEqual(self.path_1.computeBoundary(), (0, 0, 100, 50))
		self.assertEqual(StrokePath([BeelineSegment((-30, 40))]).computeBoundary(), (-30, 0, 0, 40))

	def test_computeBoundary_qcurve(self):
		# 二次貝茲曲線的極值在 t=0.5 時 y=-25
		self.assertEqual(self.path_2.computeBoundary(), (0, -25, 100, 0))

	def test_computeBoundaryWithStartPoint(self):
		self.assertEqual(self.path_1.computeBoundaryWithStartPoint((10, 20)), (10, 20, 110, 70))

	def test_getPane(self):
		self.assertEqual(self.path_1.getPane(), Pane(0, 0, 100, 50))

class StrokePathGeneratorTestCase(unittest.TestCase):
	"""測試各筆劃 generator 的 parseExpression：字串參數轉為整數串列。"""

	# (筆劃類型, 參數個數)
	STROKE_TYPE_PARAMETER_COUNTS = [
		("點", 2),
		("圈", 2),
		("橫", 1),
		("橫鉤", 3),
		("橫折", 2),
		("橫折折", 3),
		("橫折提", 4),
		("橫折折撇", 6),
		("橫折鉤", 5),
		("橫折彎", 4),
		("橫撇", 3),
		("橫斜彎鉤", 6),
		("橫折折折鉤", 8),
		("橫斜鉤", 4),
		("橫折折折", 4),
		("豎", 1),
		("豎折", 2),
		("豎彎左", 2),
		("豎提", 3),
		("豎折折", 3),
		("豎折彎鉤", 7),
		("豎彎鉤", 4),
		("豎彎", 3),
		("豎鉤", 3),
		("斜鉤", 3),
		("彎鉤", 4),
		("撇鉤", 4),
		("撇", 2),
		("撇點", 4),
		("撇橫", 4),
		("撇橫撇", 5),
		("豎撇", 2),
		("提", 2),
		("捺", 2),
		("臥捺", 2),
		("提捺", 4),
		("橫捺", 3),
		("橫撇彎鉤", 7),
		("豎彎折", 2),
	]

	def setUp(self):
		self.segmentFactory = SegmentFactory()

	def tearDown(self):
		pass

	def getGenerator(self, strokeTypeName):
		generatorClass = getattr(stroke_path, "StrokePathGenerator_" + strokeTypeName)
		return generatorClass(self.segmentFactory)

	def test_parseExpression(self):
		for strokeTypeName, parameterCount in self.STROKE_TYPE_PARAMETER_COUNTS:
			with self.subTest(strokeType=strokeTypeName):
				generator = self.getGenerator(strokeTypeName)

				parameters = list(range(1, parameterCount + 1))
				parameterExpressionList = [str(p) for p in parameters]
				self.assertEqual(generator.parseExpression(parameterExpressionList), parameters)

	def test_parseExpression_wrongParameterCount(self):
		for strokeTypeName, parameterCount in self.STROKE_TYPE_PARAMETER_COUNTS:
			with self.subTest(strokeType=strokeTypeName):
				generator = self.getGenerator(strokeTypeName)

				parameterExpressionList = [str(p) for p in range(1, parameterCount + 2)]
				with self.assertRaises(AssertionError):
					generator.parseExpression(parameterExpressionList)

	def test_parseExpression_rejectsNonPositiveParameter(self):
		generator = self.getGenerator("橫")
		with self.assertRaises(AssertionError):
			generator.parseExpression(["0"])

	def test_generate(self):
		generator = self.getGenerator("橫")
		strokePath = generator.generate([100])
		self.assertEqual(strokePath, StrokePath([BeelineSegment((100, 0))]))

		generator = self.getGenerator("橫折")
		strokePath = generator.generate([100, 50])
		self.assertEqual(strokePath, StrokePath([BeelineSegment((100, 0)), BeelineSegment((0, 50))]))

class StrokePathGeneratorBranchTestCase(unittest.TestCase):
	"""測試依參數走不同分支的 generator。"""

	def setUp(self):
		self.segmentFactory = SegmentFactory()

	def tearDown(self):
		pass

	def getGenerator(self, strokeTypeName):
		generatorClass = getattr(stroke_path, "StrokePathGenerator_" + strokeTypeName)
		return generatorClass(self.segmentFactory)

	def test_base_generator_defaults(self):
		generator = stroke_path.StrokePathGenerator(self.segmentFactory)
		self.assertEqual(generator.parseExpression(["1", "2"]), [])
		self.assertEqual(generator.computeStrokeSegments([1, 2]), [])
		self.assertEqual(generator.generate([]), StrokePath([]))

	def test_generate_豎折彎鉤_starts_with_豎_when_w1_is_zero(self):
		generator = self.getGenerator("豎折彎鉤")
		strokePath = generator.generate([0, 100, 50, 30, 40, 20, 25])

		self.assertEqual(strokePath, StrokePath([
			BeelineSegment((0, 100)),
			BeelineSegment((50, 0)),
			QCurveSegment((0, 40), (-30, 40)),
			BeelineSegment((-20, -25)),
		]))

	def test_generate_豎折彎鉤_starts_with_撇_when_w1_is_positive(self):
		generator = self.getGenerator("豎折彎鉤")
		strokePath = generator.generate([10, 100, 50, 30, 40, 20, 25])

		self.assertEqual(strokePath, StrokePath([
			BeelineSegment((-10, 100)),
			BeelineSegment((50, 0)),
			QCurveSegment((0, 40), (-30, 40)),
			BeelineSegment((-20, -25)),
		]))

	def test_generate_豎折彎鉤_rejects_negative_w1(self):
		generator = self.getGenerator("豎折彎鉤")
		with self.assertRaises(AssertionError):
			generator.generate([-1, 100, 50, 30, 40, 20, 25])

	def test_generate_撇橫_second_stroke_depends_on_h2(self):
		generator = self.getGenerator("撇橫")

		# h2>0 時為點
		self.assertEqual(generator.generate([30, 60, 40, 15]), StrokePath([
			BeelineSegment((-30, 60)),
			BeelineSegment((40, 15)),
		]))

		# h2<0 時為提
		self.assertEqual(generator.generate([30, 60, 40, -15]), StrokePath([
			BeelineSegment((-30, 60)),
			BeelineSegment((40, -15)),
		]))

		# h2=0 時為橫
		self.assertEqual(generator.generate([30, 60, 40, 0]), StrokePath([
			BeelineSegment((-30, 60)),
			BeelineSegment((40, 0)),
		]))

	def test_generate_豎彎折(self):
		generator = self.getGenerator("豎彎折")
		strokePath = generator.generate([100, 50])

		self.assertEqual(strokePath, StrokePath([
			BeelineSegment((0, 100)),
			BeelineSegment((-50, 0)),
		]))
