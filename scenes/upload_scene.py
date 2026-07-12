from .base.scene import Scene
from events.input import BUTTON_TYPES
import math

class UploadScene(Scene):
	ACTION_NAME = 0
	ACTION_ROTATION = 1
	ACTION_FN = 2
	actions = {
		BUTTON_TYPES["CANCEL"]: ("Menu", math.pi*7/6, lambda self: self.return_to_menu()), 
	}

	def __init__(self, *args, **kwargs):
		super().__init__(*args, **kwargs)
		self.app.background_submit_enabled = True

	async def background_task(self):
		return
	
	def update(self, delta):
		for button, action in self.actions.items():
			if self.app.button_states.get(button):
				action[self.ACTION_FN](self)
		self.app.button_states.clear()

	def draw(self, ctx):
		self.app.draw_background(ctx)
		self.draw_actions(ctx)
		

	def return_to_menu(self):
		self.app.background_submit_enabled = False
		from .menu_scene import GCHQMenuScene
		self.app.set_scene(GCHQMenuScene)


