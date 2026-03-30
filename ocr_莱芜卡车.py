from rapidocr_onnxruntime import RapidOCR
import time


# =======================================莱芜工厂 start=======================================================
def get_double_axle_param_laiwu(res_list):
    # res_list = ['平行度', '3.51', '[mm/m]', 'F1-F2平行度', '-1.40', '[mm/m]', 'Tol-', '-2.0', 'Nom', '0.0']
    # res_list = ['平行度', '-6.21', '[mm/m]', 'F1-F2', '平行度', '19.50', '[mm/m]', 'Tol-', '-1.5', 'Nom', '0.0']
    # 发现有时识别'F1-F2', '平行度'，有时识别成'F1-F2平行度'，统一化使用for循环遍历列表
    for i in range(len(res_list)):
        if res_list[i] == 'F1-F2平行度':
            res_list[i] = '平行度'

    # 车辆识别号
    vin = res_list[res_list.index('Vin') + 1]
    # 车桥偏移
    S = res_list[res_list.index('方向盘水平仪') + 1].split('[')[0]
    if S.startswith('Tol'):
        S = '0'
    S = S.replace("'", '.')
    S = S[:-1] if S[-1] == '-' else S
    # 一桥前束和
    T1 = res_list[res_list.index('前束和') + 1].split('[')[0].replace(' ', '')
    # 二桥前束和
    first_position = res_list.index('前束和')
    second_position = res_list.index('前束和', first_position + 1)
    T2 = res_list[second_position + 1].split('[')[0].replace(' ', '')
    # 一桥平行度
    P13 = res_list[res_list.index('平行度') + 1].split('[')[0].replace(' ', '')
    # 相对一桥平行度
    first_position = res_list.index('平行度')
    second_position = res_list.index('平行度', first_position + 1)
    P12 = res_list[second_position + 1].split('[')[0].replace(' ', '')
    axle_param = {'axle_type': '双桥', 'vin': vin, 'S': S, 'T1': T1, 'T2': T2, 'P13': P13, 'P12': P12}
    return axle_param


def get_single_axle_param_laiwu(res_list):
    # 车辆识别号
    vin = res_list[res_list.index('Vin') + 1]
    # 车桥偏移
    S = res_list[res_list.index('方向盘水平仪') + 1].split('[')[0].replace(' ', '')
    if S.startswith('Tol'):
        S = '0'
    S = S.replace("'", '.')
    S = S[:-1] if S[-1] == '-' else S
    # 一桥前束和
    T1 = res_list[res_list.index('前束和') + 1].split('[')[0].replace(' ', '')
    # 一桥平行度
    P13 = res_list[res_list.index('行驶角') + 1].split('[')[0].replace(' ', '')
    axle_param = {'axle_type': '单桥', 'vin': vin, 'S': S, 'T1': T1, 'P13': P13}
    return axle_param


def get_result_laiwu(res_list):
    # 双桥
    if 'F2轴' in res_list:
        axle_param = get_double_axle_param_laiwu(res_list)
    # 单桥
    else:
        axle_param = get_single_axle_param_laiwu(res_list)
    print(f'axle_param: {axle_param}')
    return axle_param


def run():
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
    get_result_laiwu(res_list)


if __name__ == '__main__':
    run()
