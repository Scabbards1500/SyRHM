def clean_input(retrieved_list):
    cleaned = []
    for r in retrieved_list:
        r = dict(r)
        if "label" in r:
            del r["label"]
        if "image_path" in r:
            del r["image_path"]
        cleaned.append(r)
    return cleaned