from cnki.parser import parse_rows, parse_total_pages

HTML = """
<html><body>
<span class="countPageMark">1/12</span>
<table class="GridTableContent">
<TR><td>h</td><td>h</td><td>h</td><td>h</td><td>h</td></TR>
<TR><td>1</td><td>  东盟 研究\r\n 综述 </td><td class="author_flag">张三; 李四</td><td>国际问题研究</td><td>2020-05-01</td></TR>
</table></body></html>
"""


def test_parse_rows():
    rows = parse_rows(HTML)
    assert rows == [["东盟 研究 综述", "张三; 李四", "国际问题研究", "2020-05-01"]]


def test_parse_total_pages():
    assert parse_total_pages(HTML) == 12
    assert parse_total_pages("<html></html>") is None


def test_parse_empty():
    assert parse_rows("") == []
