"""The changes that add batch delete to the Library in MLX-Serve's web page."""

from urllib.parse import urlsplit

DEFAULT_SERVER = "http://127.0.0.1:11234"

# The state and actions, added to the page's Library component. The one- and two-letter
# names are the page's own; the "batch" names are new. A selected item that stops being shown is
# dropped from the selection. The confirmation gets the list of items as it was at the click, and
# all of them are deleted in one transaction. Chats still being saved are waited for first, because
# saving one later would bring it back.
BATCH_CODE = """
batchIds=j(new Set),
batchPicked=A(()=>z(y).filter(e=>z(batchIds).has(e.id))),
batchPick=e=>M(batchIds,new Set(e)),
batchToggle=e=>{let t=new Set(z(batchIds));t.delete(e)||t.add(e),batchPick(t)},
batchCount=e=>e===1?`1 item`:`${e} items`,
batchTitle=e=>`Delete ${batchCount(e.length)}?`,
batchText=e=>{
let t={};
for(let n of e)t[n.type]=(t[n.type]??0)+1;
let n=z(a).length-e.length,
i=Object.keys(r).filter(e=>t[e]).map(e=>`${Z(r[e])}: ${t[e]}`).join(`, `);
return `${i}. ${n>0?`${batchCount(n)} will stay in the Library.`:`This is everything in the Library.`} `
+`This can't be undone. Use Export JSON first if you want a backup.`
},
batchDelete=e=>b(async()=>{
let r=new Set(e.map(e=>e.id)),i=t.app.chat.c;
await i.flush();
await z(n).transaction(`readwrite`,e=>{let t;for(let n of r)t=e.delete(n);return t});
i.sessions=i.sessions.filter(e=>!r.has(e.id));
r.has(i.active.id)&&i.create(t.app.connection.active.url,``);
await x();
return `${batchCount(r.size)} deleted.`
});""".replace("\n", "")

BATCH_BAR = (
    '<div id="library-batch" class="library-batch">'
    '<label class="check-label"><input id="library-select-all" type="checkbox"/> Select all</label>'
    '<button id="library-delete-selected"></button><button id="library-delete-all"></button></div>'
)

BATCH_BAR_CODE = """
[batchAll,batchSelectedButton,batchAllButton]=batchBar.querySelectorAll(`input,button`);
B(`change`,batchAll,()=>batchPick(z(batchPicked).length<z(y).length?z(y).map(e=>e.id):[])),
B(`click`,batchSelectedButton,()=>M(g,z(batchPicked))),
B(`click`,batchAllButton,()=>M(g,z(y))),
R(()=>{
let e=z(y).length,t=z(batchPicked).length;
t<z(batchIds).size&&batchPick(z(batchPicked).map(e=>e.id));
batchBar.hidden=!e;
batchAll.checked=e>0&&t===e;
batchAll.indeterminate=t>0&&t<e;
batchAll.disabled=batchAllButton.disabled=z(l);
batchSelectedButton.disabled=z(l)||!t;
batchSelectedButton.textContent=`Delete selected (${t})\u2026`;
batchAllButton.textContent=`Delete all${e<z(a).length?` shown`:``} (${e})\u2026`
});""".replace("\n", "")

BATCH_STYLE = (
    ".library-batch{flex-wrap:wrap;align-items:center;gap:8px;margin-top:14px;font-size:.8125rem;display:flex}"
    ".library-batch .check-label{margin-right:8px}"
    ".library-pick{float:right;margin:-10px;padding:10px;line-height:0}"
    ".library-item:has(.library-pick input:checked){border-color:var(--accent)}"
)

# Page code that the changes use but leave alone. If an update renames any of it, the original page
# is served, instead of a changed page that fails in the browser.
BATCH_NEEDS = [
    # The items, the filters, and the ones shown
    "g=j(``),_=!0,v=A(()=>[...new Set(z(a).map(e=>e.server))]),"
    "y=A(()=>z(a).filter(e=>(!z(s)||e.type===z(s))&&(!z(c)||e.server===z(c))"
    "&&`${e.prompt||``} ${e.model}`.toLowerCase().includes(z(o).toLowerCase())))",
    # Click handlers, and opening the confirmation
    "B(`click`,_,()=>M(g,z(t).id,!0))",
    # Database transactions
    "async transaction(e,t){let n=await this.open();return new Promise((r,i)=>{"
    "let a=n.transaction(`items`,e),o=t(a.objectStore(`items`));a.oncomplete=()=>r(o.result)",
    # Open chats
    "async deleteSession(e){this.run?.session.id===e&&this.stop(),await this.flush(),"
    "await this.store.delete(e),this.sessions=this.sessions.filter(t=>t.id!==e)}",
]


class PageMismatchError(Exception):
    """The page's code is not what the changes were written for."""


def normalize_server(url):
    """Return the server's base URL without a trailing slash, or raise ValueError."""
    parts = urlsplit(url.strip())
    if parts.scheme not in ("http", "https") or not parts.hostname:
        raise ValueError(f"not an http or https address: {url}")
    if parts.username or parts.password or parts.query or parts.fragment:
        raise ValueError("use only the address and port, for example http://127.0.0.1:11234")
    return f"{parts.scheme}://{parts.netloc}{parts.path.rstrip('/')}"


def build_changes():
    """Return (old, new) pairs. Each old text must appear in the page exactly once."""
    delete_one = (
        "let re=e=>b(async()=>(await t.app.chat.c.flush(),await z(n).delete(e),await S(),await x(),"
        "Z(`Item deleted.`)));"
    )
    delete_question = "[()=>Z(`Delete this item?`),"
    delete_warning = (
        "()=>Z(`This removes the saved copy from this browser. Download it first if you want to keep it.`),"
    )
    return [
        *((needed, needed) for needed in BATCH_NEEDS),
        (delete_one, delete_one + "let " + BATCH_CODE),
        (
            '<div id="library-items" class="library-items">',
            BATCH_BAR + '<div id="library-items" class="library-items">',
        ),
        (
            "je=L(ke,2);K(je,21,()=>z(y),",
            "batchBar=L(ke,2)," + BATCH_BAR_CODE + "var je=L(batchBar);K(je,21,()=>z(y),",
        ),
        # Add a checkbox to each item.
        (
            '<article class="library-item">',
            '<article class="library-item"><label class="library-pick"><input type="checkbox"/></label>',
        ),
        (
            "var n=hg(),i=P(n),a=I(i,!0),",
            "var n=hg(),batchLabel=P(n),batchBox=P(batchLabel),i=L(batchLabel),a=I(i,!0),",
        ),
        (
            "k(p),k(n),R((e,n,r,i,c)=>{U(a,e),o.disabled=z(l),U(s,n),",
            "k(p),k(n),B(`change`,batchBox,()=>batchToggle(z(t).id)),R((e,n,r,i,c)=>{"
            "batchBox.checked=z(batchIds).has(z(t).id),batchBox.disabled=z(l),batchBox.ariaLabel=`Select ${n}`,"
            "U(a,e),o.disabled=z(l),U(s,n),",
        ),
        # Use the page's own confirmation for one item or a list of them.
        (delete_question, "[()=>Array.isArray(z(g))?batchTitle(z(g)):Z(`Delete this item?`),"),
        (delete_warning, delete_warning.replace("()=>", "()=>Array.isArray(z(g))?batchText(z(g)):")),
        ("let e=z(g);t()(),re(e)", "let e=z(g);t()(),Array.isArray(e)?batchDelete(e):re(e)"),
        (
            ".library-actions{gap:6px;margin-top:12px;display:flex}",
            ".library-actions{gap:6px;margin-top:12px;display:flex}" + BATCH_STYLE,
        ),
    ]


def patch_page(page):
    """Return the changed page, or raise PageMismatchError if any change doesn't fit."""
    for old, new in build_changes():
        count = page.count(old)
        if count != 1:
            raise PageMismatchError(f"expected 1 match but found {count} for: {old[:60]}")
        page = page.replace(old, new)
    return page
