from app import App

class Scene:
  ACTION_NAME = 0
  ACTION_ROTATION = 1
  ACTION_FN = 2
  def __init__(self, app):
    self.app = app
  # When this function returns it is assumed the Scene is over
  async def background_task(self):
    pass

  def update(self, delta):
    pass

  def draw(self, ctx):
    pass

  def draw_actions(self, ctx):
    
    for _, action in self.actions.items():
      ctx.save()
      ctx.rgb(1,1,1)
      rot = action[self.ACTION_ROTATION]
      msg = action[self.ACTION_NAME]
      text_scale = 0.8
      text_width = ctx.text_width(msg)
      text_height = 20*text_scale
      display_w = 140

      import math
      if rot > math.pi/2:
        off = -display_w
        rot -= math.pi
      else:
        off = display_w-text_width
      ctx.rotate(rot)
      ctx.move_to(off,text_height/2)
      ctx.scale(text_scale, text_scale)
      ctx.text(msg)
      ctx.restore()


