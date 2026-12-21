import re
from dataclasses import dataclass, field
LANGS={"python","javascript","typescript","bash","sql","go","rust","java","c","cpp","html","css","json","yaml","text"}
def clean_tags(tags):
    if tags is None: return []
    if not isinstance(tags,(list,tuple)): raise ValueError("tags must be a list of strings")
    out=[]
    for t in tags:
        if not isinstance(t,str): raise ValueError(f"tag must be a string: {t!r}")
        t=t.strip().lower()
        if not t: continue
        if not re.fullmatch(r"[a-z0-9][a-z0-9_-]{0,31}",t): raise ValueError(f"invalid tag: {t!r} (start with a letter/digit, then letters, digits, - or _, max 32 chars)")
        if t not in out: out.append(t)
    return out
@dataclass
class Snippet:
    title:str; code:str; language:str="python"; description:str=""; tags:list=field(default_factory=list); favorite:bool=False
    def validate(self):
        for name in ("title","code","language","description"):
            if not isinstance(getattr(self,name),str): raise ValueError(f"{name} must be a string")
        if not isinstance(self.favorite,bool): raise ValueError("favorite must be a boolean")
        self.title=self.title.strip()
        if not self.title or len(self.title)>200: raise ValueError("title must be 1-200 chars")
        if not self.code.strip(): raise ValueError("code must not be empty")
        if len(self.code)>100000: raise ValueError("code too large (max 100000 chars)")
        self.language=self.language.strip().lower()
        if self.language not in LANGS: raise ValueError(f"unsupported language: {self.language}")
        if len(self.description)>2000: raise ValueError("description too long (max 2000 chars)")
        self.tags=clean_tags(self.tags)
        return self
