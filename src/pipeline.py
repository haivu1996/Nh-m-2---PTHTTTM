"""Một lần cập nhật King County: lấy CSV, huấn luyện, kiểm tra và chuyển phiên bản."""
import argparse
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

import scrapy
from scrapy.crawler import CrawlerProcess

ROOT = Path(__file__).resolve().parents[1]
RUNS = ROOT / "runs"


class KingCountySpider(scrapy.Spider):
    name = "king_county"
    start_urls = ["https://raw.githubusercontent.com/jmatth11/King-County-House-Data-Set/master/kc_house_data.csv"]

    def parse(self, response):
        Path(self.destination).write_bytes(response.body)


def publish(folder):
    summary = json.loads((folder / "pipeline_summary.json").read_text())
    model = summary["modeling"]
    scores = model["model_results"][model["best_model_name"]]
    # Ngưỡng của nhóm ghi trong kế hoạch dự án.
    passed = scores["R2"] > 0.88 and scores["MAPE_pct"] < 15
    record = {"Phiên bản UTC": folder.name, "R²": scores["R2"], "MAPE (%)": scores["MAPE_pct"],
              "Số căn": summary["cleaning"]["clean_rows"], "Đạt": passed}
    (folder / "metrics.json").write_text(json.dumps(record, ensure_ascii=False), encoding="utf-8")
    if not passed:
        raise SystemExit("Mô hình chưa đạt ngưỡng. Website tiếp tục dùng phiên bản trước.")
    # Chỉ đổi con trỏ khi đã ghi xong toàn bộ tệp của phiên bản mới.
    pointer = folder / "current.tmp"
    pointer.write_text(folder.name)
    pointer.replace(RUNS / "current.txt")
    print("Đã cập nhật:", record)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--download", action="store_true", help="Dùng Scrapy tải lại CSV công khai")
    args = parser.parse_args()
    folder = RUNS / datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
    folder.mkdir(parents=True)
    data = ROOT / "kc_house_data.csv"
    if args.download:
        data = folder / "source.csv"
        crawler = CrawlerProcess({"LOG_LEVEL": "WARNING", "DOWNLOAD_TIMEOUT": 45})
        crawler.crawl(KingCountySpider, destination=data)
        crawler.start()
        if not data.exists():
            raise SystemExit("Không tải được CSV. Có thể chạy lại không dùng --download.")
    subprocess.run([sys.executable, ROOT / "src/train_and_eda.py",
                    "--data", data, "--output", folder], check=True)
    publish(folder)


if __name__ == "__main__":
    main()
