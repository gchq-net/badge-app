

def roundtext(ctx, text, radius, on_top=False, text_scale=0.8):
	ctx.save()
	scale=text_scale
	char_height = 20*scale
	radius=(char_height-radius) if on_top else radius
	radius /= scale
	text_width=sum(map(ctx.text_width, text))
	ctx.rotate(text_width/2/radius)
	ctx.scale(scale, scale)
	for c in text:
		w=ctx.text_width(c)
		ctx.rotate(-w/2/radius)
		
		ctx.move_to(-w/2, radius)
		ctx.text(c)
		ctx.move_to(0,0)
		ctx.rotate(-w/2/radius)
	ctx.restore()