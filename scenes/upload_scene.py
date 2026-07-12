from .base.scene import Scene
from events.input import BUTTON_TYPES
from ..captures import captures_get_unsubmitted
import asyncio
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
		self.status = ""
		self._refresh_status()

	def _refresh_status(self):
		n = len(captures_get_unsubmitted())
		if n == 0:
			self.status = "Nothing to upload"
		elif n == 1:
			self.status = "1 capture left"
		else:
			self.status = f"{n} captures left"

	async def background_task(self):
		while True:
			self._refresh_status()
			await asyncio.sleep(2)

	def update(self, delta):
		for button, action in self.actions.items():
			if self.app.button_states.get(button):
				action[self.ACTION_FN](self)
		self.app.button_states.clear()

	def draw(self, ctx):
		self.app.draw_background(ctx)
		self.draw_actions(ctx)
		ctx.save()
		ctx.rgb(1, 1, 1)
		w = ctx.text_width(self.status)
		ctx.move_to(-w / 2, 10)
		ctx.text(self.status)
		ctx.restore()

	def return_to_menu(self):
		self.app.background_submit_enabled = False
		from .menu_scene import GCHQMenuScene
		self.app.set_scene(GCHQMenuScene)
