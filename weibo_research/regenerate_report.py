"""重新生成报告"""
import logging, os
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
os.chdir(os.path.dirname(os.path.abspath(__file__)))
from report.report_generator import generate_report
output_path = generate_report(data_dir="data", output_dir="output")
print(f"Report: {output_path}")
