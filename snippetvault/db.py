import sqlite3, json, time
class Store:
    def __init__(self,path):
        self.conn=sqlite3.connect(path); self.conn.row_factory=sqlite3.Row
        self.conn.execute("PRAGMA foreign_keys=ON")
        self.conn.executescript("""
        CREATE TABLE IF NOT EXISTS snippets(id INTEGER PRIMARY KEY AUTOINCREMENT,title TEXT NOT NULL,code TEXT NOT NULL,language TEXT NOT NULL,description TEXT NOT NULL DEFAULT '',favorite INTEGER NOT NULL DEFAULT 0,created_at REAL NOT NULL,updated_at REAL NOT NULL);
        CREATE TABLE IF NOT EXISTS tags(snippet_id INTEGER NOT NULL REFERENCES snippets(id) ON DELETE CASCADE,tag TEXT NOT NULL,PRIMARY KEY(snippet_id,tag));
        CREATE INDEX IF NOT EXISTS idx_lang ON snippets(language);
        """)
        try:
            self.conn.execute("CREATE VIRTUAL TABLE IF NOT EXISTS snippets_fts USING fts5(title,code,description,content='snippets',content_rowid='id')")
            self.fts=True
        except sqlite3.Error: self.fts=False
        self.conn.commit()
    def close(self): self.conn.close()
    def _row(self,r):
        if r is None: return None
        d=dict(r); d["favorite"]=bool(d["favorite"]); d["tags"]=[x[0] for x in self.conn.execute("SELECT tag FROM tags WHERE snippet_id=? ORDER BY tag",(d["id"],))]
        return d
    def add(self,s):
        now=time.time(); cur=self.conn.execute("INSERT INTO snippets(title,code,language,description,favorite,created_at,updated_at) VALUES(?,?,?,?,?,?,?)",(s.title,s.code,s.language,s.description,int(s.favorite),now,now))
        sid=cur.lastrowid
        for t in s.tags: self.conn.execute("INSERT INTO tags VALUES(?,?)",(sid,t))
        if self.fts: self.conn.execute("INSERT INTO snippets_fts(rowid,title,code,description) VALUES(?,?,?,?)",(sid,s.title,s.code,s.description))
        self.conn.commit(); return self.get(sid)
    def get(self,sid):
        return self._row(self.conn.execute("SELECT * FROM snippets WHERE id=?",(sid,)).fetchone())
    def list(self,language=None,tag=None,favorites=False,limit=100,offset=0):
        if limit<1 or limit>1000: raise ValueError("limit must be 1-1000")
        q="SELECT DISTINCT s.* FROM snippets s"; cond=[]; args=[]
        if tag: q+=" JOIN tags t ON t.snippet_id=s.id AND t.tag=?"; args.append(tag.lower())
        if language: cond.append("s.language=?"); args.append(language.lower())
        if favorites: cond.append("s.favorite=1")
        if cond: q+=" WHERE "+" AND ".join(cond)
        q+=" ORDER BY s.updated_at DESC LIMIT ? OFFSET ?"; args+=[limit,offset]
        return [self._row(r) for r in self.conn.execute(q,args)]
    def search(self,query,limit=50):
        query=str(query).strip()
        if not query: raise ValueError("search query must not be empty")
        if self.fts:
            try:
                rows=self.conn.execute("SELECT s.* FROM snippets_fts f JOIN snippets s ON s.id=f.rowid WHERE snippets_fts MATCH ? ORDER BY rank LIMIT ?",('"'+query.replace('"','""')+'"',limit)).fetchall()
                return [self._row(r) for r in rows]
            except sqlite3.Error: pass
        like=f"%{query}%"; return [self._row(r) for r in self.conn.execute("SELECT * FROM snippets WHERE title LIKE ? OR code LIKE ? OR description LIKE ? ORDER BY updated_at DESC LIMIT ?",(like,like,like,limit))]
    def update(self,sid,**kw):
        cur=self.get(sid)
        if not cur: return None
        from .models import Snippet
        s=Snippet(title=kw.get("title",cur["title"]),code=kw.get("code",cur["code"]),language=kw.get("language",cur["language"]),description=kw.get("description",cur["description"]),tags=kw.get("tags",cur["tags"]),favorite=kw.get("favorite",cur["favorite"])).validate()
        self.conn.execute("UPDATE snippets SET title=?,code=?,language=?,description=?,favorite=?,updated_at=? WHERE id=?",(s.title,s.code,s.language,s.description,int(s.favorite),time.time(),sid))
        self.conn.execute("DELETE FROM tags WHERE snippet_id=?",(sid,))
        for t in s.tags: self.conn.execute("INSERT INTO tags VALUES(?,?)",(sid,t))
        if self.fts:
            self.conn.execute("INSERT INTO snippets_fts(snippets_fts,rowid,title,code,description) VALUES('delete',?,?,?,?)",(sid,cur["title"],cur["code"],cur["description"])); self.conn.execute("INSERT INTO snippets_fts(rowid,title,code,description) VALUES(?,?,?,?)",(sid,s.title,s.code,s.description))
        self.conn.commit(); return self.get(sid)
    def delete(self,sid):
        cur=self.get(sid)
        if not cur: return False
        self.conn.execute("DELETE FROM tags WHERE snippet_id=?",(sid,))
        if self.fts: self.conn.execute("INSERT INTO snippets_fts(snippets_fts,rowid,title,code,description) VALUES('delete',?,?,?,?)",(sid,cur["title"],cur["code"],cur["description"]))
        self.conn.execute("DELETE FROM snippets WHERE id=?",(sid,)); self.conn.commit(); return True
    def stats(self):
        total=self.conn.execute("SELECT COUNT(*) FROM snippets").fetchone()[0]
        fav=self.conn.execute("SELECT COUNT(*) FROM snippets WHERE favorite=1").fetchone()[0]
        langs={r[0]:r[1] for r in self.conn.execute("SELECT language,COUNT(*) FROM snippets GROUP BY language ORDER BY COUNT(*) DESC")}
        tags={r[0]:r[1] for r in self.conn.execute("SELECT tag,COUNT(*) FROM tags GROUP BY tag ORDER BY COUNT(*) DESC,tag")}
        return {"total":total,"favorites":fav,"languages":langs,"tags":tags}
    def all(self): return self.list(limit=1000)
