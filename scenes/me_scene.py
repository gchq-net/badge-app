from .base.scene import Scene
from events.input import BUTTON_TYPES
from ..api_requests import post
import asyncio
import math

class MeScene(Scene):
	ACTION_NAME = 0
	ACTION_ROTATION = 1
	ACTION_FN = 2
	actions = {
		BUTTON_TYPES["CANCEL"]: ("Menu", math.pi*7/6, lambda self: self.return_to_menu()), 
		# BUTTON_TYPES["RIGHT"]: ("Update", -math.pi/6, lambda self: None),
		BUTTON_TYPES["LEFT"]: ("Refresh", math.pi*5/6, lambda self: asyncio.create_task(self.refresh())),
	}

	def __init__(self, *args, **kwargs):
		super().__init__(*args, **kwargs)
		self.status = "Loading..."
		self.b_msg = ""
		
	async def refresh(self):
		"""Refresh the status of the app."""
		try:
			response = await post("/api/badge/player/")
			if response.status_code == 200:
				data = response.json()
				print(data)
				self.status = data.get("display_name", "Unknown")
				username = data.get("username", "Unknown")
				score = data.get("current_score", 0)
				self.b_msg = f"{score} points | {username}"
			else:
				self.status = "Error: {}".format(response.status_code)
		except Exception as e:
			self.status = "Error: {}".format(e)

	async def background_task(self):
		await self.refresh()
		while True:
			
			await asyncio.sleep(2)

	def update(self, delta):
		for button, action in self.actions.items():
			if self.app.button_states.get(button):
				action[self.ACTION_FN](self)
		self.app.button_states.clear()

	def draw(self, ctx):
		self.app.draw_background(ctx, self.b_msg)
		self.draw_actions(ctx)
		ctx.save()
		ctx.rgb(1, 1, 1)
		w = ctx.text_width(self.status)
		ctx.move_to(-w / 2, 10)
		ctx.text(self.status)
		ctx.restore()

	def return_to_menu(self):
		from .menu_scene import GCHQMenuScene
		self.app.set_scene(GCHQMenuScene)
