import json, html
T = {1:"Deep learning-based automatic safety helmet detection system for construction safety",
2:"Deep learning-based workers safety helmet wearing detection on construction sites using multi-scale features",
3:"Personal protective equipment detection: A deep-learning-based sustainable approach",
4:"Real-time personal protective equipment non-compliance recognition on AI edge cameras",
5:"SC-YOLO: A real-time CSP-based YOLOv11n variant optimized with Sophia for accurate PPE detection on construction sites",
6:"Detecting safety helmet wearing on construction sites with bounding-box regression and deep transfer learning",
7:"The PRISMA 2020 statement: An updated guideline for reporting systematic reviews",
8:"Fast personal protective equipment detection for real construction sites using deep learning approaches",
9:"Real-time personal protective equipment compliance detection based on deep learning algorithm",
10:"A detailed comparative analysis of You Only Look Once-based architectures for the detection of personal protective equipment on construction sites",
11:"SHEL5K: An extended dataset and benchmarking for safety helmet detection",
12:"SH17: A dataset for human safety and personal protective equipment detection in manufacturing industry",
13:"CSOD-24: Construction site object detection dataset for safety monitoring at construction site using deep learning",
14:"SDCB-YOLO: A high-precision model for detecting safety helmets and reflective clothing in complex environments",
15:"DST-DETR: Image dehazing RT-DETR for safety helmet detection in foggy weather",
16:"ESPCN-YOLO: A high-accuracy framework for personal protective equipment detection under low-light and small object conditions",
17:"Enhanced YOLOv8n-based three-module lightweight helmet detection system",
18:"A deep learning-based algorithm for the detection of personal protective equipment",
19:"Automated non-PPE detection on construction sites using YOLOv10 and transformer architectures for surveillance and body worn cameras with benchmark datasets",
20:"YOLOv10-based multi-scale variant object detection for multi-category PPE non-compliance monitoring on construction sites",
21:"Comparative evaluation of YOLOv11n neck-level modifications for precast component and PPE object detection in construction environments",
22:"PPE-EYE: A deep learning approach to personal protective equipment compliance detection",
23:"Personal protective equipment detection for construction workers: A novel dataset and enhanced YOLOv5 approach",
24:"DAF-YOLO: Detection of unsafe behaviors on construction sites",
25:"Utilizing YOLOv11 for real-time construction PPE compliance detection",
26:"Deep learning for site safety: Real-time detection of personal protective equipment",
27:"Effectiveness of image augmentation techniques on non-protective personal equipment detection using YOLOv8"}
# índice CSL (orden de DOI) -> número de la referencia en la v2 (IEEE)
V2 = {i: i for i in range(1, 24)}; V2.update({24: 25, 25: 26, 26: 29, 27: 30})
items = []
for i in range(1, 28):
    j = json.load(open(f"csl_{i}.json"))
    it = {"id": f"r{V2[i]:02d}", "type": "article-journal", "title": T[i],
          "container-title": html.unescape(j["container-title"]),
          "author": [{"family": a["family"], "given": a.get("given", "")} for a in j["author"]],
          "issued": {"date-parts": [j["issued"]["date-parts"][0][:1]]},
          "DOI": j["DOI"].lower() if j["DOI"].startswith("10.1109") is False else j["DOI"]}
    for k in ("volume", "issue", "page"):
        if j.get(k): it[k] = j[k]
    if j.get("article-number"): it["page"] = j["article-number"]
    items.append(it)
def fix(id_, **kw):
    for it in items:
        if it["id"] == id_: it.update(kw)
fix("r23", author=[{"family": "Liu", "given": "Yipeng"}, {"family": "Wang", "given": "Junwu"}])
fix("r29", page="103085")
fix("r07", page="n71")
fix("r18", **{"container-title": "PLOS ONE"})
items += [
 {"id": "r24", "type": "webpage", "title": "Ultralytics YOLO26", "author": [{"literal": "Ultralytics"}],
  "container-title": "Ultralytics YOLO Docs", "issued": {"date-parts": [[2026]]},
  "accessed": {"date-parts": [[2026, 10, 9]]}, "URL": "https://docs.ultralytics.com/models/yolo26/"},
 {"id": "r31", "type": "webpage", "title": "Ultralytics YOLOv8", "author": [{"literal": "Ultralytics"}],
  "container-title": "Ultralytics YOLO Docs", "issued": {"date-parts": [[2023]]},
  "accessed": {"date-parts": [[2026, 11, 2]]}, "URL": "https://docs.ultralytics.com/models/yolov8/"},
 {"id": "r32", "type": "webpage", "title": "Ultralytics YOLO11", "author": [{"literal": "Ultralytics"}],
  "container-title": "Ultralytics YOLO Docs", "issued": {"date-parts": [[2024]]},
  "accessed": {"date-parts": [[2026, 11, 2]]}, "URL": "https://docs.ultralytics.com/models/yolo11/"},
 {"id": "r27", "type": "dataset", "title": "Personal Protective Equipment - Combined Model",
  "author": [{"literal": "Roboflow Universe Projects"}], "version": "8", "publisher": "Roboflow Universe",
  "issued": {"date-parts": [[2025]]}, "URL": "https://universe.roboflow.com/roboflow-universe-projects/personal-protective-equipment-combined-model/dataset/8"},
 {"id": "r28", "type": "dataset", "title": "Construction-PPE: Personal protective equipment detection dataset",
  "author": [{"family": "Dalvi", "given": "Mrunmayee"}, {"family": "Singh", "given": "Niyati"},
             {"family": "Bhingarde", "given": "Sahil"}, {"family": "Chalke", "given": "Ketaki"}],
  "version": "1.0.0", "publisher": "Ultralytics", "issued": {"date-parts": [[2025]]},
  "URL": "https://web.archive.org/web/20260727195003/https://docs.ultralytics.com/datasets/detect/construction-ppe/"},
]
for it in items:
    if "DOI" in it: it["DOI"] = it["DOI"]
json.dump(sorted(items, key=lambda x: x["id"]), open("biblioteca.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(items))
