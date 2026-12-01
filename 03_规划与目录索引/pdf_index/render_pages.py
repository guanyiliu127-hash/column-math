"""
按需将工作区中任意 PDF 的指定页码范围渲染为 PNG 图片，供视觉精读使用。

用法示例:
    python 03_规划与目录索引/pdf_index/render_pages.py "01_原书PDF资料/01_数学分析教材/华东师范大学数学分析+第5版+下+华东师范大学数学系.pdf" 9 12
    python 03_规划与目录索引/pdf_index/render_pages.py "01_原书PDF资料/02_数学分析习题与答案/【习题集】谢惠民第二版-上-加书签、颜色加深、清晰化.pdf" 18 22 --dpi 180 --out _rendered_pages
"""
import argparse
import os
import sys
import pymupdf


def main():
    parser = argparse.ArgumentParser(description="将 PDF 指定页码范围渲染为 PNG 图片（页码均为 1-indexed PDF 页码）")
    parser.add_argument("pdf", help="PDF 文件路径（相对工作区或绝对路径）")
    parser.add_argument("start_page", type=int, help="起始 PDF 页码（从 1 开始）")
    parser.add_argument("end_page", type=int, nargs="?", default=None, help="结束 PDF 页码（含，默认与起始页相同）")
    parser.add_argument("--dpi", type=int, default=160, help="渲染分辨率 DPI（默认 160）")
    parser.add_argument("--out", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "_rendered"), help="输出目录（默认 pdf_index/_rendered）")
    args = parser.parse_args()

    if not os.path.exists(args.pdf):
        print(f"错误：找不到文件 {args.pdf}", file=sys.stderr)
        sys.exit(1)

    doc = pymupdf.open(args.pdf)
    total = len(doc)
    start = max(1, args.start_page)
    end = min(total, args.end_page if args.end_page is not None else start)
    if start > end:
        print(f"错误：页码范围无效 ({start}..{end})，总页数 {total}", file=sys.stderr)
        sys.exit(1)

    base = os.path.splitext(os.path.basename(args.pdf))[0]
    out_dir = os.path.join(args.out, base)
    os.makedirs(out_dir, exist_ok=True)

    saved = []
    for p in range(start, end + 1):
        pix = doc[p - 1].get_pixmap(dpi=args.dpi)
        out_path = os.path.join(out_dir, f"p{p:04d}.png")
        pix.save(out_path)
        saved.append(out_path)

    doc.close()
    print(f"已渲染 {len(saved)} 页 (PDF 第 {start}-{end} 页 / 共 {total} 页):")
    for path in saved:
        print(os.path.abspath(path))


if __name__ == "__main__":
    main()
