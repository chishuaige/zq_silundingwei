from rapidocr_onnxruntime import RapidOCR
import time


# =======================================党家庄卡车 start=======================================================
def get_double_axle_param_dangjiazhuang(res_list):
    # 一桥平行度
    P13 = res_list[res_list.index('总前束') + 1].replace(' ', '').replace('+', '')
    # 一桥前束和
    T1 = res_list[res_list.index('总前束') + 2].replace(' ', '').replace('+', '')
    # 二桥平行度
    P12 = res_list[res_list.index('相对于第一桥差值') + 2].replace(' ', '').replace('+', '')
    # 二桥前束和
    T2 = res_list[res_list.index('相对于第一桥差值') + 3].replace(' ', '').replace('+', '')
    axle_param = {'axle_type': '双桥', 'T1': T1, 'T2': T2, 'P13': P13, 'P12': P12}
    return axle_param


def get_single_axle_param_dangjiazhuang(res_list):
    # 一桥平行度
    P13 = res_list[res_list.index('总前束') + 1].replace(' ', '').replace('+', '')
    # 一桥前束和
    T1 = res_list[res_list.index('总前束') + 2].replace(' ', '').replace('+', '')
    axle_param = {'axle_type': '单桥', 'T1': T1, 'P13': P13}
    return axle_param


def get_result_dangjiazhuang(res_list):
    # 双桥
    if '相对于第一桥差值' in res_list:
        axle_param = get_double_axle_param_dangjiazhuang(res_list)
    # 单桥
    else:
        axle_param = get_single_axle_param_dangjiazhuang(res_list)
    print(f'axle_param: {axle_param}')
    return axle_param


# =======================================党家庄卡车 end=======================================================


def run():
    engine = RapidOCR()
    # image_path = "test1.png"
    # image_path = r"E:\重汽代码\2024四轮定位项目\imgs\test_dangjiazhuang_3lines.png"
    # image_path = r"E:\重汽代码\2024四轮定位项目\ScreenCaptur_dangjiazhuang\2024-08-19\20240819092311.png"
    image_path = r'E:\重汽代码\2024四轮定位项目\ScreenCaptur_dangjiazhuang\2024-08-15\20240815151531.png'
    with open(image_path, "rb") as f:
        img = f.read()

    result, elapse_list = engine(img)
    res_list = []
    for line in result:
        res = line[1]
        res_list.append(res)
    print('res_list', res_list)
    get_result_dangjiazhuang(res_list)


if __name__ == '__main__':
    run()
