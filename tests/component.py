import unittest

from xie.graphics.factory import StrokeSpec, StrokeFactory
from xie.graphics.component import ComponentInfo, Component
from xie.graphics.canvas import BaseTextCanvasController
from xie.graphics.drawing import DrawingSystem
from xie.graphics.shape import Pane

class ComponentTestCase(unittest.TestCase):
	def setUp(self):
		self.strokeFactory = StrokeFactory()

		# 十
		self.stroke_橫 = self.generateStroke("橫", [222], startPoint=(20, 123))
		self.stroke_豎 = self.generateStroke("豎", [211], startPoint=(124, 27))
		self.strokes = [self.stroke_橫, self.stroke_豎]

	def tearDown(self):
		pass

	def generateStroke(self, name, params, startPoint):
		strokeSpec = StrokeSpec(name, params)
		return self.strokeFactory.generateStrokeBySpec(strokeSpec, startPoint=startPoint)

	def test_componentInfo_getStrokeList(self):
		componentInfo = ComponentInfo(self.strokes)
		self.assertEqual(componentInfo.getStrokeList(), self.strokes)

	def test_componentInfo_getInfoPane_merges_stroke_panes(self):
		componentInfo = ComponentInfo(self.strokes)
		self.assertEqual(componentInfo.getInfoPane(), Pane(20, 27, 242, 238))

		# 第二次呼叫回傳快取的同一個 pane
		self.assertIs(componentInfo.getInfoPane(), componentInfo.getInfoPane())

	def test_component_accessors(self):
		componentInfo = ComponentInfo(self.strokes)
		statePane = componentInfo.getInfoPane()
		component = Component(componentInfo, statePane)

		self.assertEqual(component.getStatePane(), Pane(20, 27, 242, 238))
		self.assertEqual(component.getStrokeList(), self.strokes)
		self.assertEqual(component.getCount(), 2)
		self.assertIs(component.getStroke(0), self.stroke_橫)
		self.assertIs(component.getStroke(1), self.stroke_豎)

	def test_component_draw(self):
		componentInfo = ComponentInfo(self.strokes)
		component = Component(componentInfo, componentInfo.getInfoPane())

		controller = BaseTextCanvasController()
		drawingSystem = DrawingSystem(controller)
		component.draw(drawingSystem)

		self.assertEqual("0.20.123,1.242.123/0.124.27,1.124.238",
			controller.getCharacterExpression())
