import json
from .models import Snippet
from .db import Store
def add_snippet(store,**kw): return store.add(Snippet(**kw).validate())
def export_json(store):
    items=[{k:s[k] for k in ("title","code","language","description","tags","favorite")} for s in store.all()]
    return json.dumps(items,indent=2,ensure_ascii=False)
def export_markdown(store):
    lines=["# SnippetVault export",""]
    for s in store.all():
        lines+=[f"## {s['title']}","",f"- Language: `{s['language']}`",f"- Tags: {', '.join(s['tags']) or '-'}","",s["description"] or "","```"+s["language"],s["code"],"```",""]
    return "\n".join(lines)
def import_json(store,text):
    try: data=json.loads(text)
    except json.JSONDecodeError as e: raise ValueError(f"invalid JSON: {e}") from e
    if not isinstance(data,list): raise ValueError("import file must be a JSON list")
    # validate everything before writing anything (no partial import)
    items=[]
    for i,item in enumerate(data):
        if not isinstance(item,dict): raise ValueError(f"item {i} is not an object")
        unknown=set(item)-{"title","code","language","description","tags","favorite"}
        if unknown: raise ValueError(f"item {i} has unknown fields: {sorted(unknown)}")
        items.append(Snippet(title=item.get("title",""),code=item.get("code",""),language=item.get("language","python"),description=item.get("description",""),tags=item.get("tags",[]),favorite=item.get("favorite",False)).validate())
    return [store.add(s) for s in items]
