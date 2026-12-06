# -*- coding: utf-8 -*-
"""传入 review_store 时的行为必须明确，不能抛裸的 ModuleNotFoundError。

回归：closure.py 在 review_store 分支里 import .substance_reconcile，
但该模块在本开源仓里根本不存在 —— 任何调用方一传 review_store 就
ModuleNotFoundError: No module named 'struct_audit.substance_reconcile'，
看不出是能力缺失还是用法错误。
"""
from __future__ import annotations

from decimal import Decimal

import pytest

from struct_audit import DAGRouter, WorkingPaper, close_run, node


def _run():
    paper = WorkingPaper()
    for key, value in {
        "营业收入": "1000.00",
        "营业成本": "600.00",
        "管理费用": "100.00",
        "所得税税率": "0.25",
    }.items():
        paper.commit_fact(key, Decimal(value))
    dag = {
        "毛利": node("SUB", "营业收入", "营业成本"),
        "利润总额": node("SUB", "毛利", "管理费用"),
        "当期所得税": node("TAX", "利润总额", "所得税税率"),
    }
    return paper, DAGRouter(paper).execute(dag)


def test_review_store_gives_an_actionable_error():
    """缺失的模块要说明白，并告诉调用方该怎么走。"""
    paper, report = _run()
    with pytest.raises(ModuleNotFoundError) as excinfo:
        close_run(paper, report, review_store=object())
    message = str(excinfo.value)
    assert "substance_reconcile" in message
    assert "review_store" in message


def test_closure_without_review_store_still_works():
    paper, report = _run()
    closure = close_run(paper, report)
    assert closure.closed is True
