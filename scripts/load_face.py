"""命令行录入人脸。
用法：python scripts/load_face.py P001 photos/P001.jpg
"""
import os, sys, django

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "simpleface.settings")
django.setup()

from django.core.files import File as DjangoFile
from faceapp.models import FaceFeature, Person
from faceapp.utils.face import analyze

def main():
    if len(sys.argv) < 3:
        print("用法：python scripts/load_face.py 人员编号 照片路径"); return
    code, path = sys.argv[1], sys.argv[2]
    person = Person.objects.filter(code=code).first()
    if not person:
        print(f"人员 {code} 不存在"); return
    with open(path, "rb") as f:
        a = analyze(f)
    if a["result"] != "ok":
        print("❌ 录入失败：", a["message"]); return
    FaceFeature.objects.filter(person=person).delete()
    feat = FaceFeature(person=person, embedding=a["embedding"])
    with open(path, "rb") as f:
        feat.image.save(os.path.basename(path), DjangoFile(f), save=True)
    print(f"✅ 录入成功：{person.name}，特征维度 {len(a['embedding'])}")

if __name__ == "__main__":
    main()
