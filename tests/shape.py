import unittest
import copy
import numpy

from xie.graphics.shape import Pane
from xie.graphics.shape import Rectangle
from xie.graphics.shape import offsetBoundary, mergeBoundary, mergePanes

class PaneTestCase(unittest.TestCase):
	def setUp(self):
		self.generateTestData()

	def tearDown(self):
		pass

	def generateTestData(self):
		self.pane_1=Pane(38, 32, 101, 50)
		self.pane_2=Pane(22, 50, 122, 89)
		self.pane_3=Pane(5, 20, 31, 32)
		self.pane_4=Pane(2, 1, 5, 88)

		self.point_1=(47, 51)
		self.point_2=(77, 43)

	def testPaneEquality(self):
		self.assertEqual(self.pane_1, copy.deepcopy(self.pane_1))
		self.assertEqual(self.pane_2, copy.deepcopy(self.pane_2))
		self.assertEqual(self.pane_3, copy.deepcopy(self.pane_3))
		self.assertEqual(self.pane_4, copy.deepcopy(self.pane_4))

	def test_transformRelativePointByTargetPane(self):
		transformedPoint_1=self.pane_1.transformRelativePointByTargetPane(self.point_1, self.pane_4)
		self.assertTrue(all(numpy.isclose(transformedPoint_1, (2.4285714285714284, 92.83333333333333))))

		transformedPoint_2=self.pane_1.transformRelativePointByTargetPane(self.point_2, self.pane_4)
		self.assertTrue(all(numpy.isclose(transformedPoint_2, (3.8571428571428568, 54.166666666666664))))

	def test_transformRelativePaneByTargetPane(self):
		transformedPane_1=self.pane_1.transformRelativePaneByTargetPane(self.pane_2, self.pane_4)
		self.assertEqual(transformedPane_1, Pane(1.2380952380952381, 88.0, 6.0, 276.5))

		transformedPane_2=self.pane_1.transformRelativePaneByTargetPane(self.pane_3, self.pane_4)
		self.assertEqual(transformedPane_2, Pane(0.4285714285714286, -57.0, 1.6666666666666667, 1.0))

	def test_transformRelativePointByTargetPane_degeneratePane(self):
		# 寬度為 0 的 pane 不縮放 x，高度照常縮放
		degeneratePane=Pane(10, 20, 10, 60)
		targetPane=Pane(0, 0, 100, 100)

		transformedPoint=degeneratePane.transformRelativePointByTargetPane((10, 30), targetPane)
		self.assertTrue(all(numpy.isclose(transformedPoint, (50, 25))))

	def testPaneInequality(self):
		self.assertNotEqual(self.pane_1, self.pane_2)
		self.assertNotEqual(self.pane_1, (38, 32, 101, 50))

	def testPaneProperties(self):
		self.assertEqual(self.pane_1.width, 63)
		self.assertEqual(self.pane_1.height, 18)
		self.assertEqual(self.pane_1.centerX, 69.5)
		self.assertEqual(self.pane_1.centerY, 41)
		self.assertEqual(self.pane_1.center, (69.5, 41))
		self.assertEqual(self.pane_1.leftTop, (38, 32))
		self.assertEqual(self.pane_1.rightBottom, (101, 50))
		self.assertEqual(self.pane_1.boundary, (38, 32, 101, 50))

	def testPaneStr(self):
		self.assertEqual(str(self.pane_1), "(38, 32, 101, 50)")

	def testPaneClone(self):
		clonedPane=self.pane_1.clone()
		self.assertEqual(clonedPane, self.pane_1)
		self.assertIsNot(clonedPane, self.pane_1)

		clonedPane._offsetLeftAndRight(10)
		clonedPane._offsetTopAndBottom(-5)
		self.assertEqual(clonedPane.boundary, (48, 27, 111, 45))
		self.assertEqual(self.pane_1.boundary, (38, 32, 101, 50))

class BoundaryTestCase(unittest.TestCase):
	def test_offsetBoundary(self):
		self.assertEqual(offsetBoundary((38, 32, 101, 50), (10, -5)), (48, 27, 111, 45))
		self.assertEqual(offsetBoundary((0, 0, 0, 0), (7, 9)), (7, 9, 7, 9))

	def test_mergeBoundary(self):
		self.assertEqual(mergeBoundary((38, 32, 101, 50), (22, 50, 122, 89)), (22, 32, 122, 89))
		self.assertEqual(mergeBoundary((5, 20, 31, 32), (5, 20, 31, 32)), (5, 20, 31, 32))

	def test_mergePanes(self):
		pane_1=Pane(38, 32, 101, 50)
		pane_2=Pane(22, 50, 122, 89)
		pane_3=Pane(5, 20, 31, 32)

		self.assertEqual(mergePanes([pane_1]), pane_1)
		self.assertEqual(mergePanes([pane_1, pane_2]), Pane(22, 32, 122, 89))
		self.assertEqual(mergePanes([pane_1, pane_2, pane_3]), Pane(5, 20, 122, 89))

class RectangleTestCase(unittest.TestCase):
	def test_geometry(self):
		rectangle=Rectangle()
		self.assertEqual(rectangle.getGeometry(), [0, 0, 0, 0])

		rectangle.setGeometry(1, 2, 3, 4)
		self.assertEqual(rectangle.getGeometry(), [1, 2, 3, 4])
		self.assertEqual(str(rectangle), "(1, 2, 3, 4)")

		rectangle=Rectangle(5, 6, 7, 8)
		self.assertEqual(rectangle.getGeometry(), [5, 6, 7, 8])

	def test_draw(self):
		from xie.graphics.canvas import EncodedTextCanvasController
		from xie.graphics.drawing import DrawingSystem

		controller=EncodedTextCanvasController()
		ds=DrawingSystem(controller)

		ds.draw(Rectangle(0, 0, 50, 40))
		self.assertEqual("0.0.0,1.50.0,1.50.40,1.0.40,1.0.0", controller.getStrokeExpression())


class ShapeTestCase(unittest.TestCase):
	def test_draw_is_noop(self):
		from xie.graphics.shape import Shape
		self.assertIsNone(Shape().draw(None))
