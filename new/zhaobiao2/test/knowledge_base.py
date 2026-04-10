from multiprocessing import Queue, Process
import time
from utils import run_script


class KnowledgeBase:
    def __init__(self, script_path='F:\\Ubuntu\\Graphrag0.3.0\\LightRAG-main\\zhaobiao2\\test\\lightrag_api_zhaobiao.py'):
        self.script_path = script_path
        self.chapter_structure = None

    def get_chapter_structure(self):
        """从知识库获取招标文件结构"""
        if self.chapter_structure is None:
            category_queue = Queue()
            category_process = Process(target=run_script, args=(self.script_path, "--get-structure", category_queue))
            start_time = time.time()
            category_process.start()
            category_process.join()
            execution_time = time.time() - start_time
            result = category_queue.get()
            print('chapter_structure=======', result)
            print(f'获取结构耗时: {execution_time:.2f} 秒')
            if result and 'result' in result:
                self.chapter_structure = result['result'].split('\n')
            else:
                print("⚠️ 未能获取知识库结构！")
                self.chapter_structure = [
                    "1. 投标承诺书",
                    "2. 项目概况与招标范围",
                    "3. 法定代表人身份证明书",
                    "4. 法定代表人授权委托书",
                    "5. 联合体协议书",
                    "6. 联合体主办方证明书",
                    "7.投标人概况"
                    "8.投标人近年财务状况表"
                    "9.投标人类似业绩表"
                    "10.投标人近年发生的诉讼及仲裁情况"
                    "11.项目负责人"
                    "12.主要专业设计负责人（适用于设计团队招标）"
                    "13.其他人员汇总表"
                    "14.设计质量、进度、后期服务保证措施"
                    "15.其他相关资料"
                ]
        return self.chapter_structure

    def query(self, query, section_title=None):
        """通过外部脚本查询知识库，带小标题上下文"""
        category_queue = Queue()
        full_query = f"{section_title} {query}" if section_title else query
        category_process = Process(target=run_script, args=(self.script_path, f"--query {full_query}", category_queue))

        start_time = time.time()
        category_process.start()
        category_process.join()
        execution_time = time.time() - start_time

        category_result = category_queue.get()
        print('category_result=======', category_result)
        print(f'执行耗时: {execution_time:.2f} 秒')

        if not category_result:
            print("⚠️ 结果为空，请检查脚本或知识库！")
        return category_result