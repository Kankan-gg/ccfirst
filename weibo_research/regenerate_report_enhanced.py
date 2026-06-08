"""生成增强版研究报告"""
import logging, os
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
os.chdir(os.path.dirname(os.path.abspath(__file__)))
from report.report_generator_enhanced import generate_report_enhanced
output_path = generate_report_enhanced(data_dir="data", output_dir="output")
print(f"Report: {output_path}")
