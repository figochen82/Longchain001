from PIL import Image, ImageDraw, ImageFont

# 创建一个简单的测试图片
img = Image.new('RGB', (200, 100), color=(255, 255, 255))
d = ImageDraw.Draw(img)
d.text((10, 10), "Test Image", fill=(0, 0, 0))
d.rectangle([(50, 50), (150, 80)], outline=(0, 0, 255), width=2)

# 保存图片
img.save('test_image.jpg')
print("测试图片已创建: test_image.jpg")
