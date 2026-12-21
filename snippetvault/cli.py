import argparse, json, sys, os, sqlite3
from . import __version__
from .db import Store
from .service import add_snippet, export_json, export_markdown, import_json
def db_path(args): return args.db or os.environ.get("SNIPPETVAULT_DB") or os.path.expanduser("~/.snippetvault.db")
def fmt(s): return f"#{s['id']} [{s['language']}] {s['title']}" + (" *" if s["favorite"] else "") + (f"  tags={','.join(s['tags'])}" if s["tags"] else "")
def main(argv=None):
    p=argparse.ArgumentParser(prog="snippetvault",description="Local code snippet manager (SQLite + full-text search)")
    p.add_argument("--db"); p.add_argument("--version",action="version",version=__version__)
    sub=p.add_subparsers(dest="cmd",required=True)
    a=sub.add_parser("add"); a.add_argument("title"); src=a.add_mutually_exclusive_group(); src.add_argument("--code"); src.add_argument("--file"); a.add_argument("--language",default="python"); a.add_argument("--description",default=""); a.add_argument("--tags",default=""); a.add_argument("--favorite",action="store_true")
    g=sub.add_parser("get"); g.add_argument("id",type=int)
    l=sub.add_parser("list"); l.add_argument("--language"); l.add_argument("--tag"); l.add_argument("--favorites",action="store_true"); l.add_argument("--limit",type=int,default=100)
    s=sub.add_parser("search"); s.add_argument("query")
    u=sub.add_parser("update"); u.add_argument("id",type=int); u.add_argument("--title"); u.add_argument("--code"); u.add_argument("--language"); u.add_argument("--description"); u.add_argument("--tags"); fav=u.add_mutually_exclusive_group(); fav.add_argument("--favorite",action="store_true"); fav.add_argument("--no-favorite",action="store_true")
    d=sub.add_parser("delete"); d.add_argument("id",type=int)
    sub.add_parser("stats")
    e=sub.add_parser("export"); e.add_argument("--format",choices=["json","md"],default="json")
    im=sub.add_parser("import"); im.add_argument("file")
    args=p.parse_args(argv)
    store=None
    try:
        store=Store(db_path(args))
        if args.cmd=="add":
            code=args.code
            if args.file:
                with open(args.file,encoding="utf-8") as f: code=f.read()
            if code is None: code=sys.stdin.read()
            s=add_snippet(store,title=args.title,code=code,language=args.language,description=args.description,tags=[t for t in args.tags.split(",") if t.strip()],favorite=args.favorite); print(f"Added {fmt(s)}")
        elif args.cmd=="get":
            s=store.get(args.id)
            if not s: print("error: snippet not found",file=sys.stderr); return 2
            print(fmt(s)); print(s["description"]); print("---"); print(s["code"])
        elif args.cmd=="list":
            rows=store.list(language=args.language,tag=args.tag,favorites=args.favorites,limit=args.limit)
            [print(fmt(r)) for r in rows]; print(f"({len(rows)} snippet(s))")
        elif args.cmd=="search":
            rows=store.search(args.query); [print(fmt(r)) for r in rows]; print(f"({len(rows)} result(s))")
        elif args.cmd=="update":
            kw={}
            for k in ("title","code","language","description"):
                v=getattr(args,k)
                if v is not None: kw[k]=v
            if args.tags is not None: kw["tags"]=[t for t in args.tags.split(",") if t.strip()]
            if args.favorite: kw["favorite"]=True
            if args.no_favorite: kw["favorite"]=False
            s=store.update(args.id,**kw)
            if not s: print("error: snippet not found",file=sys.stderr); return 2
            print(f"Updated {fmt(s)}")
        elif args.cmd=="delete":
            if not store.delete(args.id): print("error: snippet not found",file=sys.stderr); return 2
            print(f"Deleted #{args.id}")
        elif args.cmd=="stats":
            st=store.stats(); print(f"Total: {st['total']}"); print(f"Favorites: {st['favorites']}"); print("Languages:",json.dumps(st["languages"])); print("Tags:",json.dumps(st["tags"]))
        elif args.cmd=="export":
            print(export_markdown(store) if args.format=="md" else export_json(store))
        elif args.cmd=="import":
            with open(args.file,encoding="utf-8") as f: items=import_json(store,f.read())
            print(f"Imported {len(items)} snippet(s)")
        return 0
    except (ValueError,OSError,OverflowError,sqlite3.Error) as e:
        print(f"error: {e}",file=sys.stderr); return 2
    finally:
        if store is not None: store.close()
if __name__=="__main__": raise SystemExit(main())
