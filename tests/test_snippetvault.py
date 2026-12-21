
import json, pytest
from snippetvault.db import Store
from snippetvault.models import Snippet
from snippetvault.service import add_snippet, export_json, export_markdown, import_json
from snippetvault.cli import main
@pytest.fixture()
def store(tmp_path): s=Store(str(tmp_path/"t.db")); yield s; s.close()
def add(store,**kw): return add_snippet(store,title=kw.get("title","Retry helper"),code=kw.get("code","def retry(): pass"),language=kw.get("language","python"),description=kw.get("description",""),tags=kw.get("tags",["utils"]),favorite=kw.get("favorite",False))
def test_add_get(store): s=add(store); assert store.get(s["id"])["title"]=="Retry helper"
def test_empty_title(store):
    with pytest.raises(ValueError): add(store,title="  ")
def test_empty_code(store):
    with pytest.raises(ValueError): add_snippet(store,title="x",code=" ")
def test_bad_language(store):
    with pytest.raises(ValueError): add(store,language="cobol")
def test_bad_tag(store):
    with pytest.raises(ValueError): add(store,tags=["bad tag!"])
def test_tags_normalised(store): assert add(store,tags=["Utils","UTILS"])["tags"]==["utils"]
def test_search_fts(store): add(store,title="HTTP retry",code="requests.get"); add(store,title="Other",code="print(1)"); assert [r["title"] for r in store.search("retry")]==["HTTP retry"]
def test_search_empty(store):
    with pytest.raises(ValueError): store.search(" ")
def test_list_filters(store): add(store,language="bash",tags=["ops"]); add(store); assert len(store.list(language="bash"))==1; assert len(store.list(tag="ops"))==1
def test_favorites(store): add(store,favorite=True); add(store); assert len(store.list(favorites=True))==1
def test_update(store): s=add(store); u=store.update(s["id"],title="New"); assert u["title"]=="New"
def test_update_invalid(store):
    s=add(store)
    with pytest.raises(ValueError): store.update(s["id"],language="cobol")
def test_update_missing(store): assert store.update(999,title="x") is None
def test_delete(store): s=add(store); assert store.delete(s["id"]); assert store.get(s["id"]) is None; assert not store.delete(999)
def test_delete_cascades_tags(store): s=add(store); store.delete(s["id"]); assert store.stats()["tags"]=={}
def test_stats(store): add(store); add(store,language="bash",tags=["ops"]); st=store.stats(); assert st["total"]==2 and st["languages"]=={"python":1,"bash":1}
def test_export_import_roundtrip(store,tmp_path):
    add(store); data=export_json(store); s2=Store(str(tmp_path/"2.db")); items=import_json(s2,data); assert len(items)==1; s2.close()
def test_export_markdown(store): add(store); md=export_markdown(store); assert "```python" in md and "Retry helper" in md
def test_import_invalid_json(store):
    with pytest.raises(ValueError): import_json(store,"{not json")
def test_import_not_list(store):
    with pytest.raises(ValueError): import_json(store,'{"a":1}')
def test_import_unknown_field_no_partial(store):
    add(store); before=store.stats()["total"]
    with pytest.raises(ValueError): import_json(store,json.dumps([{"title":"ok","code":"x"},{"title":"bad","code":"y","evil":1}]))
    assert store.stats()["total"]==before
def test_cli_flow(tmp_path,capsys):
    db=str(tmp_path/"c.db"); assert main(["--db",db,"add","Hello","--code","print(1)","--tags","demo"])==0
    assert main(["--db",db,"list"])==0; assert "Hello" in capsys.readouterr().out
    assert main(["--db",db,"search","Hello"])==0
    assert main(["--db",db,"stats"])==0
    assert main(["--db",db,"get","1"])==0
    assert main(["--db",db,"delete","1"])==0
def test_cli_missing_returns_2(tmp_path,capsys): assert main(["--db",str(tmp_path/"c.db"),"get","99"])==2
def test_cli_invalid_language_clean_error(tmp_path): assert main(["--db",str(tmp_path/"c.db"),"add","X","--code","y","--language","cobol"])==2
def test_duplicate_adds_allowed(store): add(store); add(store); assert store.stats()["total"]==2
def test_search_after_update_no_stale_terms(store):
    s=add(store,title="OriginalTitleXYZ",code="alphaomega123"); store.update(s["id"],title="RenamedTitleABC",code="changed999")
    assert store.search("alphaomega123")==[]; assert store.search("OriginalTitleXYZ")==[]; assert len(store.search("changed999"))==1
def test_cli_huge_id_clean_error(tmp_path): assert main(["--db",str(tmp_path/"c.db"),"get","999999999999999999999999"])==2
def test_import_wrong_types_rejected(store):
    for bad in ('[{"title":"t","code":123}]','[{"title":"t","code":null}]','[{"title":null,"code":"x"}]','[{"title":123,"code":"x"}]','[{"title":"t","code":"x","description":123}]','[{"title":"t","code":"x","tags":"notalist"}]','[{"title":"t","code":"x","tags":[123]}]','[{"title":"t","code":"x","favorite":"yes"}]'):
        with pytest.raises(ValueError): import_json(store,bad)
    assert store.stats()["total"]==0
def test_cli_corrupt_db_clean_error(tmp_path):
    p=tmp_path/"bad.db"; p.write_text("not sqlite"); assert main(["--db",str(p),"list"])==2
def test_cli_missing_dir_clean_error(tmp_path): assert main(["--db",str(tmp_path/"nope"/"x.db"),"list"])==2
