from rapidocr_onnxruntime import RapidOCR
import time


# =======================================商用车 start=======================================================
def get_double_axle_param_shangyongche(res_list):
    def find_second_occurrence():
        count = 0
        for i in range(len(res_list)):
            if res_list[i] == '总前束':
                count += 1
                if count == 2:
                    return i
        return -1

    def find_fourth_occurrence():
        count = 0
        for i in range(len(res_list)):
            if res_list[i] == '总前束':
                count += 1
                if count == 4:
                    return i
        return -1
    second_occurrence = find_second_occurrence()
    fourth_occurrence = find_fourth_occurrence()
    if second_occurrence == -1 or fourth_occurrence == -1:
        print('商用车双桥识别有问题！')

    # 一桥平行度
    P13 = res_list[second_occurrence + 1].replace(' ', '').replace('+', '')
    # 一桥前束和
    T1 = res_list[second_occurrence + 2].replace(' ', '').replace('+', '')

    # 二桥平行度
    P12 = res_list[fourth_occurrence + 1].replace(' ', '').replace('+', '')
    # 二桥前束和
    T2 = res_list[fourth_occurrence + 2].replace(' ', '').replace('+', '')
    axle_param = {'axle_type': '双桥', 'T1': T1, 'T2': T2, 'P13': P13, 'P12': P12}
    return axle_param


def get_single_axle_param_shangyongche(res_list):
    def find_second_occurrence():
        count = 0
        for i in range(len(res_list)):
            if res_list[i] == '总前束':
                count += 1
                if count == 2:
                    return i
        return -1

    second_occurrence = find_second_occurrence()
    if second_occurrence == -1:
        print('商用车单桥识别有问题！')
    # 一桥平行度
    P13 = res_list[second_occurrence + 1].replace(' ', '').replace('+', '')
    # 一桥前束和
    T1 = res_list[second_occurrence + 2].replace(' ', '').replace('+', '')
    axle_param = {'axle_type': '单桥', 'T1': T1, 'P13': P13}
    return axle_param


def get_result_shangyongche(res_list):
    # 双桥
    if '与第一桥差别' in res_list:
        axle_param = get_double_axle_param_shangyongche(res_list)
    # 单桥
    else:
        axle_param = get_single_axle_param_shangyongche(res_list)
    print(f'axle_param: {axle_param}')
    return axle_param


# =======================================商用车 end=======================================================


def run():
    engine = RapidOCR()
    image_path = r"E:\重汽代码\2024四轮定位项目\imgs\test_shangyongche_4lines.png"
    with open(image_path, "rb") as f:
        img = f.read()

    result, elapse_list = engine(img)
    res_list = []
    for line in result:
        res = line[1]
        res_list.append(res)
    print('res_list', res_list)
    get_result_shangyongche(res_list)


if __name__ == '__main__':
    run()
