import gc
import os

import json
import time
from wechat_ocr.ocr_manager import OcrManager, OCR_MAX_TASK_ID

weiXin_ocr_dir = "ocrTx"
weiXin_dir = "wx"


def get_base_dir():
    return os.path.dirname(os.path.abspath(__file__))


def get_json_directory():
    exe_dir = get_base_dir()

    json_dir = os.path.join(exe_dir, "json")

    os.makedirs(json_dir, exist_ok=True)
    return json_dir


def ocr_result_callback(img_path: str, results: dict):
    save_dir = get_json_directory()

    try:
        base_name = os.path.basename(img_path) + ".json"

        full_save_path = os.path.join(save_dir, base_name)

        if os.path.exists(full_save_path):
            timestamp = int(time.time() * 1000)
            backup_file = f"{base_name}_{timestamp}.json"
            backup_save_path = os.path.join(save_dir, backup_file)
            os.rename(full_save_path, backup_save_path)

        with open(full_save_path, 'w', encoding='utf-8') as f:
            f.write(json.dumps(results, ensure_ascii=False, indent=2))
    except Exception as e:
        print(f"Permission denied for directory {save_dir}: {e}")


class OCRService:
    def __init__(self, base_dir=None):
        self.base_dir = base_dir
        self.ocr_manager = None
        if self.base_dir is None:
            self.base_dir = get_base_dir()

    def initialize_ocr_manager(self):
        """初始化 OcrManager，只创建一次"""
        if self.ocr_manager is None:
            print("初始化 OCR 管理器")
            wei_xin = os.path.join(self.base_dir, weiXin_dir)
            ocr_dir = os.path.join(self.base_dir, weiXin_ocr_dir)
            self.ocr_manager = OcrManager(wei_xin)
            self.ocr_manager.SetExePath(ocr_dir)
            self.ocr_manager.SetUsrLibDir(wei_xin)
            self.ocr_manager.SetOcrResultCallback(ocr_result_callback)
            self.ocr_manager.StartWeChatOCR()

    def process_ocr(self, img_path: str):
        """进行 OCR 任务"""
        if self.ocr_manager is None:
            self.initialize_ocr_manager()

        try:
            self.ocr_manager.DoOCRTask(img_path)
            time.sleep(1)  # 等待OCR任务处理

            timeout = 30
            start_time = time.time()

            while self.ocr_manager.m_task_id.qsize() != OCR_MAX_TASK_ID:
                if time.time() - start_time > timeout:
                    print("OCR任务超时!")
                    break
                time.sleep(0.1)

            # print("停止 OCR 进程")
            # self.ocr_manager.KillWeChatOCR()

        except Exception as e:
            print(f"OCR请求失败: {e}")
        finally:
            gc.collect()

    def reset_ocr_manager(self):
        """如果需要，可以重置 OCR 管理器"""
        if self.ocr_manager is not None:
            print("重置 OCR 管理器")
            self.ocr_manager.KillWeChatOCR()
            self.ocr_manager = None  # 清理 OCR 管理器
            gc.collect()
