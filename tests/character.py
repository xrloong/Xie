import unittest

from xie.graphics.factory import StrokeSpec, StrokeFactory, ComponentFactory
from xie.graphics.character import Character
from xie.graphics.canvas import BaseTextCanvasController
from xie.graphics.drawing import DrawingSystem

class CharacterTestCase(unittest.TestCase):
	def setUp(self):
		strokeFactory = StrokeFactory()
		componentFactory = ComponentFactory()

		# 十
		stroke_橫 = strokeFactory.generateStrokeBySpec(StrokeSpec("橫", [222]), startPoint=(20, 123))
		stroke_豎 = strokeFactory.generateStrokeBySpec(StrokeSpec("豎", [211]), startPoint=(124, 27))
		self.component = componentFactory.generateComponentByStrokes([stroke_橫, stroke_豎])

	def tearDown(self):
		pass

	def test_accessors(self):
		character = Character("十", self.component)
		self.assertEqual(character.getName(), "十")
		self.assertIs(character.getComponent(), self.component)
		self.assertIsNone(character.getTag())

		taggedCharacter = Character("十", self.component, tag="乙一")
		self.assertEqual(taggedCharacter.getTag(), "乙一")

	def test_draw(self):
		character = Character("十", self.component)

		controller = BaseTextCanvasController()
		drawingSystem = DrawingSystem(controller)
		character.draw(drawingSystem)

		self.assertEqual("0.20.123,1.242.123/0.124.27,1.124.238",
			controller.getCharacterExpression())

	def test_draw_clears_previous_drawing(self):
		character = Character("十", self.component)

		controller = BaseTextCanvasController()
		drawingSystem = DrawingSystem(controller)
		character.draw(drawingSystem)
		character.draw(drawingSystem)

		self.assertEqual("0.20.123,1.242.123/0.124.27,1.124.238",
			controller.getCharacterExpression())
