#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""src/stats.py 回归测试（纯标准库 unittest，零依赖）。

运行: python -m unittest discover -s tests -v
"""
import json
import os
import sys
import tempfile
import unittest
from datetime import datetime, timedelta

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import stats  # noqa: E402


def write_csv(rows):
    fd, path = tempfile.mkstemp(suffix=".csv")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        f.write("time,num\n")
        for t, num in rows:
            f.write(f"{t},{num}\n")
    return path


class ParseRecordsTest(unittest.TestCase):
    def test_mixed_timezone_rows_do_not_crash_and_convert_to_bjt(self):
        # 手工补数据时混入带时区的时间不应让排序崩溃，
        # 且 13:00Z 应归属北京时间 21:00 当天
        path = write_csv([
            ("2026-12-28T21:00:00", 100),
            ("2026-12-29T13:00:00+00:00", 90),
            ("2026-12-30T21:00:00+08:00", 80),
        ])
        self.addCleanup(os.unlink, path)
        records = stats.parse_records(path)
        self.assertEqual(
            records,
            [
                (datetime(2026, 12, 28, 21, 0), 100.0),
                (datetime(2026, 12, 29, 21, 0), 90.0),
                (datetime(2026, 12, 30, 21, 0), 80.0),
            ],
        )

    def test_non_finite_balance_rows_are_skipped(self):
        # nan/inf 若进入统计会让 stats.json 变成非法 JSON（Infinity/NaN）
        path = write_csv([
            ("2026-12-28T21:00:00", "nan"),
            ("2026-12-29T21:00:00", "inf"),
            ("2026-12-30T21:00:00", 80),
        ])
        self.addCleanup(os.unlink, path)
        records = stats.parse_records(path)
        self.assertEqual(records, [(datetime(2026, 12, 30, 21, 0), 80.0)])
        payload = json.dumps(stats.build_stats(records, stats.DEFAULT_THRESHOLDS))
        self.assertNotIn("Infinity", payload)
        self.assertNotIn("NaN", payload)


    def test_timezone_overflow_row_does_not_truncate_csv(self):
        path = write_csv([
            ("9999-12-31T23:00:00+00:00", 100),
            ("2026-12-30T21:00:00", 80),
        ])
        self.addCleanup(os.unlink, path)
        self.assertEqual(
            stats.parse_records(path), [(datetime(2026, 12, 30, 21, 0), 80.0)]
        )


class BuildStatsTest(unittest.TestCase):
    def _records(self, balances, end_offset_days=0):
        end = datetime.now(stats.BJT).date() - timedelta(days=end_offset_days)
        start = end - timedelta(days=len(balances) - 1)
        return [
            (datetime.combine(start + timedelta(days=i), datetime.min.time()).replace(hour=21), float(b))
            for i, b in enumerate(balances)
        ]

    def test_avg_daily_uses_known_days_not_always_seven(self):
        # 新部署只有 3 天数据、每天耗 10 度：日均应为 10 而非 20/7≈2.86，
        # 预计可用应为 80/10=8 天而非 27 天
        result = stats.build_stats(self._records([100, 90, 80]), stats.DEFAULT_THRESHOLDS)
        self.assertEqual(result["stats"]["avg_daily_7d"], 10.0)
        self.assertEqual(result["stats"]["week_consumption"], 20.0)
        self.assertEqual(result["stats"]["days_remaining"], 8)

    def test_window_anchors_to_last_record_date(self):
        # 采集中断 10 天后打开面板：近 7 日窗口应锚定最后一条数据，
        # 而不是被空的今天推走导致日均变 0、预计可用变 null
        result = stats.build_stats(
            self._records([100, 90, 80], end_offset_days=10), stats.DEFAULT_THRESHOLDS
        )
        self.assertEqual(result["stats"]["avg_daily_7d"], 10.0)
        self.assertEqual(result["stats"]["days_remaining"], 8)

    def test_future_record_does_not_empty_window(self):
        # 混入一条远期未来记录时，近 7 日窗口仍按今天算，不被排空
        records = self._records([100, 90, 80])
        future = records[-1][0] + timedelta(days=30)
        result = stats.build_stats(records + [(future, 70.0)], stats.DEFAULT_THRESHOLDS)
        self.assertEqual(result["stats"]["avg_daily_7d"], 10.0)

    def test_full_week_unchanged(self):
        # 满 8 天数据（7 天消耗各 10 度）时与旧口径一致
        result = stats.build_stats(
            self._records([150, 140, 130, 120, 110, 100, 90, 80]),
            stats.DEFAULT_THRESHOLDS,
        )
        self.assertEqual(result["stats"]["avg_daily_7d"], 10.0)
        self.assertEqual(result["stats"]["week_consumption"], 70.0)


if __name__ == "__main__":
    unittest.main()
