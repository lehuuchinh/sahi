import pathlib, subprocess, sys
P = pathlib.Path("sahi/utils/coco.py")
SETS = {
 "valids": [
  ("train positions ignored", "names.index(name) for category_id, name in coco", "ind for ind, (category_id, name) in enumerate(coco"),
  ("new val names not added", "        names += val_only_names\n", ""),
  ("count of train only", '"nc": len(names)', '"nc": len(train_coco.category_mapping)'),
  ("val written without names", "        coco=val_coco,\n        ignore_negative_samples=val_coco.ignore_negative_samples,\n        mp=False,\n        disable_symlink=disable_symlink,\n        names=names,", "        coco=val_coco,\n        ignore_negative_samples=val_coco.ignore_negative_samples,\n        mp=False,\n        disable_symlink=disable_symlink,"),
 ],
 "stems": [
  ("label file not looked at", ' or Path(yolo_image_path).with_suffix(".txt").is_file()', ""),
  ("image file not looked at", 'Path(yolo_image_path).is_file() or ', ""),
 ],
 "vid": [
  ("id of the annotation changed", '                        annotation_json["instance_id"] = instance_id_to_global_id[instance_id]', '                        annotation_json["instance_id"] = cocovid_annotation.instance_id = instance_id_to_global_id[instance_id]'),
  ("one id for all", "                            global_instance_id += 1\n", ""),
  ("ids shared by videos", "            instance_id_to_global_id: dict[int, int] = {}\n", "            instance_id_to_global_id = globals().setdefault('_g', {})\n"),
  ("a missing id numbered", "                    if instance_id is not None:\n                        if instance_id not in instance_id_to_global_id", "                    if True:\n                        if instance_id not in instance_id_to_global_id"),
 ],
}
which = pathlib.Path("ci-check/which").read_text().strip()
missed = 0
src = P.read_text(encoding="utf-8")
for name, old, new in SETS[which]:
    s = src
    if name == "train positions ignored":
        s2 = s.replace("{category_id: names.index(name) for category_id, name in coco.category_mapping.items()}", "{category_id: ind for ind, category_id in enumerate(coco.category_mapping)}")
        assert s2 != s
    else:
        assert s.count(old) == 1, (name, s.count(old))
        s2 = s.replace(old, new)
    P.write_text(s2, encoding="utf-8")
    r = subprocess.run([sys.executable, "-m", "pytest", "-q", "--no-header", "--tb=no", "tests/test_coco_utils.py"], capture_output=True, text=True)
    P.write_text(src, encoding="utf-8")
    found = r.returncode == 1
    missed += not found
    print("found " if found else "MISSED", name, "|", r.stdout.strip().splitlines()[-1], flush=True)
sys.exit(missed)
