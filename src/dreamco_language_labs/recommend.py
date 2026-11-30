import json
from pathlib import Path
def load_languages():
    path=Path(__file__).with_name("language_catalog.json")
    data=json.loads(path.read_text(encoding="utf-8"))
    if data.get("schema")!="dreamco.language_catalog.v1": raise ValueError("unsupported language catalog")
    return data["languages"]
def recommend_language(use_case, required_traits=(), limit=5):
    if limit < 1: raise ValueError("limit must be positive")
    query=use_case.lower()
    required={trait.lower() for trait in required_traits}
    ranked=[]
    for language in load_languages():
        tags={tag.lower() for tag in language["use_cases"]+language["strengths"]+language["paradigm"]}
        score=sum(2 for tag in language["use_cases"] if tag.lower() in query)
        score+=sum(1 for trait in required if trait in tags)
        if score: ranked.append((score,language["name"]))
    return [name for _,name in sorted(ranked,key=lambda row:(-row[0],row[1]))[:limit]]
