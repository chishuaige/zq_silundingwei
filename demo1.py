import ocr_莱芜卡车
from rapidocr_onnxruntime import RapidOCR

engine = RapidOCR()
image_path = r"E:\重汽代码\2024四轮定位项目\imgs\new.png"
with open(image_path, "rb") as f:
    img = f.read()

result, elapse_list = engine(img)
res_list = []
for line in result:
    res = line[1]
    res_list.append(res)
print('res_list', res_list)

