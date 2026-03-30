from flask import Flask, request
import os
import base64
import json
from rapidocr_onnxruntime import RapidOCR
import time
import logging
import ocr_商用车

base_path = os.path.abspath(os.path.dirname(__file__))
logging.basicConfig(level=logging.DEBUG,  # 控制台打印的日志级别
                    filename=os.path.join(base_path, 'info.log'),
                    filemode='a',
                    format='%(asctime)s - %(pathname)s[line:%(lineno)d] - %(levelname)s: %(message)s'  # 日志格式
                    )
logging.getLogger("PIL").setLevel(logging.WARNING)
app = Flask(__name__)


def run_ocr(base64_string):
    # 使用b64decode函数将其解码为二进制数据（字节串）
    # print(f'base64_string: {base64_string}')
    binary_img = base64.b64decode(base64_string)
    # 输出结果
    # print(binary_img)
    engine = RapidOCR()
    result, elapse_list = engine(binary_img)
    # print('result', result)
    res_list = []
    for line in result:
        res = line[1]
        res_list.append(res)
    return res_list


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

    # print(f'axle_param: {axle_param}')
    logging.info(f'axle_param: {axle_param}')
    return axle_param
# =======================================莱芜工厂 end=======================================================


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
        axle_param = get_single_axle_param_dangjiazhuang(res_list)
    # 单桥
    else:
        axle_param = get_single_axle_param_dangjiazhuang(res_list)
    # print(f'axle_param: {axle_param}')
    logging.info(f'axle_param: {axle_param}')
    return axle_param
# =======================================党家庄卡车 end=======================================================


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

    second_occurrence = find_second_occurrence()
    # 一桥平行度
    P13 = res_list[second_occurrence + 1]
    # 一桥前束和
    T1 = res_list[second_occurrence + 2]

    # 二桥平行度
    P12 = res_list[res_list.index('相对于第一桥差值') + 2].replace(' ', '').replace('+', '')
    # 二桥前束和
    T2 = res_list[res_list.index('相对于第一桥差值') + 3].replace(' ', '').replace('+', '')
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
    # print(f'axle_param: {axle_param}')
    logging.info(f'axle_param: {axle_param}')
    return axle_param
# =======================================商用车 end=======================================================


@app.route("/hello", methods=["post", "get"])
def hello():
    print('hello')
    logging.info('hello')
    return json.dumps('hello ok')


@app.route("/", methods=["post", "get"])
def run():
    #
    # 输入两个参数，工厂和base64图片
    params = request.get_json()
    # {'factory': 'laiwu', 'base64_string': 'iVBORw0KG'}
    factory = params['factory']
    base64_string = params['base64_string']
    # print(f'factory: {factory}')
    logging.info(f'factory: {factory}')
    start_t = time.time()
    res_list = run_ocr(base64_string)
    axle_param = {}
    # 莱芜卡车
    if factory == 'laiwu':
        try:
            axle_param = get_result_laiwu(res_list)
        except Exception as e:
            # print('res_list:', res_list)
            # print(e)
            logging.info(res_list)
            logging.info(e)
            with open('error_img_laiwu.txt', 'a', encoding='utf-8') as file:
                file.write(base64_string + '\n')
    # 党家庄卡车
    elif factory == 'dangjiazhuang':
        try:
            axle_param = get_result_dangjiazhuang(res_list)
        except Exception as e:
            # print('res_list:', res_list)
            # print(e)
            logging.info(res_list)
            logging.info(e)
            with open('error_img_dangjiazhuang.txt', 'a', encoding='utf-8') as file:
                file.write(base64_string + '\n')
    # 济南商用车、济宁商用车
    elif factory == 'shangyongche':
        try:
            axle_param = get_result_shangyongche(res_list)
        except Exception as e:
            # print('res_list:', res_list)
            # print(e)
            logging.info(res_list)
            logging.info(e)
            with open('error_img_shangyongche.txt', 'a', encoding='utf-8') as file:
                file.write(base64_string + '\n')
    end_t = time.time()
    # print('响应时间', end_t - start_t)
    res_t = end_t - start_t
    logging.info(f'响应时间 {res_t}')
    return json.dumps(axle_param)


if __name__ == '__main__':
    app.run(debug=True, host="0.0.0.0", port=5050)
    # app.run(host="0.0.0.0", port=5050)


