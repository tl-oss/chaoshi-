import random
import io
import base64
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import string


def generate_captcha(size=(120, 40), chars=string.ascii_uppercase + string.digits, mode='RGB', bg_color=(255, 255, 255), fg_color=(0, 0, 0), font_size=28, length=4):
    width, height = size
    img = Image.new(mode, size, bg_color)
    draw = ImageDraw.Draw(img)

    try:
        font = ImageFont.truetype('arial.ttf', font_size)
    except:
        try:
            font = ImageFont.truetype('c:/windows/fonts/arial.ttf', font_size)
        except:
            font = ImageFont.load_default()

    code = ''.join(random.choice(chars) for _ in range(length))

    for t in range(length):
        char = code[t]
        x = (width - 10) / length * t + random.randint(0, 10)
        y = random.randint(0, height - font_size)
        color = (random.randint(0, 200), random.randint(0, 200), random.randint(0, 200))
        draw.text((x, y), char, font=font, fill=color)

    for _ in range(random.randint(2, 5)):
        x1 = random.randint(0, width)
        y1 = random.randint(0, height)
        x2 = random.randint(0, width)
        y2 = random.randint(0, height)
        color = (random.randint(0, 255), random.randint(0, 255), random.randint(0, 255))
        draw.line([(x1, y1), (x2, y2)], fill=color)

    for _ in range(random.randint(50, 100)):
        x = random.randint(0, width)
        y = random.randint(0, height)
        color = (random.randint(0, 255), random.randint(0, 255), random.randint(0, 255))
        draw.point((x, y), fill=color)

    img = img.filter(ImageFilter.SMOOTH)

    buf = io.BytesIO()
    img.save(buf, format='PNG')
    buf.seek(0)
    image_base64 = base64.b64encode(buf.getvalue()).decode()

    return code, f'data:image/png;base64,{image_base64}'


def generate_order_no(prefix='SO'):
    from datetime import datetime
    now = datetime.now()
    timestamp = now.strftime('%Y%m%d%H%M%S')
    random_str = ''.join(random.choices(string.digits, k=4))
    return f'{prefix}{timestamp}{random_str}'


def generate_member_no(prefix='M'):
    from datetime import datetime
    now = datetime.now()
    timestamp = now.strftime('%Y%m')
    random_str = ''.join(random.choices(string.digits, k=6))
    return f'{prefix}{timestamp}{random_str}'


def generate_product_code(prefix='P'):
    from datetime import datetime
    now = datetime.now()
    timestamp = now.strftime('%Y')
    random_str = ''.join(random.choices(string.digits, k=6))
    return f'{prefix}{timestamp}{random_str}'
