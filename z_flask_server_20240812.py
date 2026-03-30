from flask import Flask, request
import os
import base64
import json
from rapidocr_onnxruntime import RapidOCR
import time
import logging
from ocr_商用车 import get_result_shangyongche
from ocr_莱芜卡车 import get_result_laiwu
from ocr_党家庄卡车 import get_result_dangjiazhuang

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
    logging.info(res_list)
    # 莱芜卡车
    if factory == 'laiwu':
        try:
            axle_param = get_result_laiwu(res_list)
            logging.info(f'axle_param: {axle_param}')
        except Exception as e:
            logging.info(e)
            with open('error_img_laiwu.txt', 'a', encoding='utf-8') as file:
                file.write(base64_string + '\n')
    # 党家庄卡车
    elif factory == 'dangjiazhuang':
        try:
            axle_param = get_result_dangjiazhuang(res_list)
            logging.info(f'axle_param: {axle_param}')
        except Exception as e:
            logging.info(res_list)
            logging.info(e)
            with open('error_img_dangjiazhuang.txt', 'a', encoding='utf-8') as file:
                file.write(base64_string + '\n')
    # 济南商用车
    elif factory == 'jinan':
        try:
            axle_param = get_result_shangyongche(res_list)
            logging.info(f'axle_param: {axle_param}')
        except Exception as e:
            logging.info(res_list)
            logging.info(e)
            with open('error_img_jinan.txt', 'a', encoding='utf-8') as file:
                file.write(base64_string + '\n')
    # 济宁商用车
    elif factory == 'jining':
        try:
            axle_param = get_result_shangyongche(res_list)
            logging.info(f'axle_param: {axle_param}')
        except Exception as e:
            logging.info(res_list)
            logging.info(e)
            with open('error_img_jining.txt', 'a', encoding='utf-8') as file:
                file.write(base64_string + '\n')

    end_t = time.time()
    # print('响应时间', end_t - start_t)
    res_t = end_t - start_t
    logging.info(f'响应时间 {res_t}')
    return json.dumps(axle_param)


if __name__ == '__main__':
    app.run(debug=True, host="0.0.0.0", port=5050)


