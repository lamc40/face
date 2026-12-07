"""命令行验证 1:N 比对。
用法：python scripts/verify_match.py photos/test.jpg
"""
import os, sys, django

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "simpleface.settings")
django.setup()

from faceapp.utils.face import RESULT_MESSAGES, analyze, match

def main():
    if len(sys.argv) < 2:
        print("用法：python scripts/verify_match.py 图片路径"); return
    with open(sys.argv[1], "rb") as f:
        a = analyze(f)
    if a["result"] != "ok":
        print("❌ 检测失败：", RESULT_MESSAGES[a["result"]]); return
    r = match(a["embedding"])
    print(f"判定：{RESULT_MESSAGES[r['result']]}")
    print(f"距离：{r['distance']:.4f}" if r["distance"] is not None else "底库为空")
    if r["person"]:
        print(f"候选：{r['person'].code} {r['person'].name}")

if __name__ == "__main__":
    main()
