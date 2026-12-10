// Témoignages Escale (Cloudflare Worker, offre gratuite).
// À relier dans le tableau de bord :
//   - un espace KV, nom de variable TEMO
//   - un secret ADMIN_KEY (ton mot de passe de modération, choisi par toi)
const ORIGINS = ["https://goescale.com", "https://www.goescale.com", "https://alexandresalaun-web.github.io"];
const MAX_PAR_HEURE = 3;

const txt = (v, n) => String(v ?? "").replace(/[\u0000-\u001f]/g, " ").trim().slice(0, n);
const num = (v, lo, hi) => { const n = Math.round(Number(v)); return Number.isFinite(n) && n >= lo && n <= hi ? n : null; };

function json(body, status, h) {
  return new Response(JSON.stringify(body), { status, headers: { ...h, "Content-Type": "application/json; charset=utf-8" } });
}
async function sha(s) {
  const d = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(s));
  return [...new Uint8Array(d)].map(b => b.toString(16).padStart(2, "0")).join("").slice(0, 24);
}
function sameKey(a, b) {
  if (!a || !b || a.length !== b.length) return false;
  let r = 0; for (let i = 0; i < a.length; i++) r |= a.charCodeAt(i) ^ b.charCodeAt(i);
  return r === 0;
}

function clean(b) {
  const t = {
    c: txt(b.c, 40).toLowerCase().replace(/[^a-z]/g, ""),
    ville: txt(b.ville, 60),
    uni: txt(b.uni, 120),
    ecole: txt(b.ecole, 60),
    per: txt(b.per, 30),
    type: b.type === "dd" ? "dd" : "ech",
    log: ["coloc", "res", "studio", "famille", "autre"].includes(b.log) ? b.log : "",
    loyer: num(b.loyer, 50, 5000),
    budget: num(b.budget, 100, 10000),
    note: num(b.note, 1, 5),
    conseil: txt(b.conseil, 700),
    savoir: txt(b.savoir, 500),
    prenom: txt(b.prenom, 30),
  };
  if (!t.c || !t.ville || !t.note || t.conseil.length < 20) return null;
  return t;
}

const ADMIN = `<!doctype html><html lang="fr"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex">
<title>Modération des témoignages</title>
<style>body{font:16px/1.5 system-ui,sans-serif;margin:0;background:#0e1230;color:#eef1ff}main{max-width:760px;margin:auto;padding:20px}
input,button{font:inherit;border-radius:10px;border:1px solid #39407a;padding:10px 12px;background:#161c4a;color:inherit}button{cursor:pointer;font-weight:600}
.ok{background:#2bb886;border-color:#2bb886;color:#04231a}.no{background:#3a1a2a;border-color:#7a2a4a}.c{background:#161c4a;border-radius:14px;padding:14px 16px;margin:12px 0}
small{color:#aab1dd}.row{display:flex;gap:8px;flex-wrap:wrap;margin-top:10px}p{margin:6px 0}h1{font-size:22px}</style>
<main><h1>Témoignages à valider</h1>
<div class="row"><input id="k" type="password" placeholder="Ton mot de passe de modération" autocomplete="current-password"><button id="go">Afficher</button></div>
<div id="out"></div>
<h1 style="margin-top:32px">Retirer un témoignage publié</h1>
<div class="row"><input id="v" placeholder="Identifiant de ville, ex. lisbonne"><button id="pv">Voir</button></div><div id="pub"></div></main>
<script>
const $=id=>document.getElementById(id),k=$("k");k.value=localStorage.getItem("ek")||"";
const api=(p,b)=>fetch(p,{method:"POST",headers:{"Content-Type":"application/json","X-Key":k.value},body:JSON.stringify(b||{})}).then(r=>r.ok?r.json():r.json().then(e=>{throw e.err||r.status}));
const e=s=>String(s??"").replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"})[c]);
const card=(t,btns)=>'<div class="c"><b>'+e(t.ville)+'</b> · '+e(t.uni||"université non précisée")+' · '+"★".repeat(t.note)+'<br><small>'+e([t.ecole,t.per,t.type==="dd"?"double diplôme":"échange",t.loyer?t.loyer+" € de loyer":"",t.budget?t.budget+" € par mois":"",t.prenom].filter(Boolean).join(" · "))+'</small><p>'+e(t.conseil)+'</p>'+(t.savoir?'<p><small>Aurait aimé savoir :</small> '+e(t.savoir)+'</p>':"")+'<div class="row">'+btns+'</div></div>';
async function load(){localStorage.setItem("ek",k.value);$("out").textContent="Chargement…";
 try{const r=await api("/admin/liste");$("out").innerHTML=r.items.length?r.items.map(t=>card(t,'<button class="ok" data-a="valider" data-id="'+t.id+'">Publier</button><button class="no" data-a="refuser" data-id="'+t.id+'">Supprimer</button>')).join(""):"<p>Rien à valider pour le moment.</p>"}
 catch(x){$("out").textContent=x===401?"Mot de passe incorrect.":"Erreur : "+x}}
$("go").onclick=load;
$("out").onclick=async ev=>{const b=ev.target.closest("button[data-a]");if(!b)return;b.disabled=true;try{await api("/admin/"+b.dataset.a,{id:b.dataset.id});b.closest(".c").remove()}catch(x){b.disabled=false;alert("Erreur : "+x)}};
$("pv").onclick=async()=>{const c=$("v").value.trim().toLowerCase();try{const r=await api("/admin/publies",{c});$("pub").innerHTML=r.items.length?r.items.map(t=>card(t,'<button class="no" data-c="'+e(c)+'" data-id="'+t.id+'">Retirer</button>')).join(""):"<p>Aucun témoignage publié pour cette ville.</p>"}catch(x){$("pub").textContent="Erreur : "+x}};
$("pub").onclick=async ev=>{const b=ev.target.closest("button[data-id]");if(!b)return;b.disabled=true;try{await api("/admin/retirer",{c:b.dataset.c,id:b.dataset.id});b.closest(".c").remove()}catch(x){b.disabled=false;alert("Erreur : "+x)}};
if(k.value)load();
</script></html>`;

export default {
  async fetch(req, env) {
    const url = new URL(req.url), path = url.pathname;
    const origin = req.headers.get("Origin") || "";
    const ok = ORIGINS.includes(origin);
    const cors = { "Access-Control-Allow-Origin": ok ? origin : ORIGINS[0], "Access-Control-Allow-Methods": "GET, POST, OPTIONS", "Access-Control-Allow-Headers": "Content-Type", "Vary": "Origin" };
    if (req.method === "OPTIONS") return new Response(null, { status: 204, headers: cors });
    if (!env.TEMO) return json({ err: "stockage absent" }, 500, cors);

    // témoignages publiés d'une ville
    if (req.method === "GET" && path === "/ville") {
      const c = (url.searchParams.get("c") || "").replace(/[^a-z]/g, "").slice(0, 40);
      const items = c ? (await env.TEMO.get("c:" + c, "json")) || [] : [];
      return json({ items }, 200, { ...cors, "Cache-Control": "public, max-age=300" });
    }

    // derniers témoignages publiés, toutes villes
    if (req.method === "GET" && path === "/recents") {
      const items = (await env.TEMO.get("recent", "json")) || [];
      return json({ items, n: Number(await env.TEMO.get("n")) || items.length }, 200, { ...cors, "Cache-Control": "public, max-age=300" });
    }

    // envoi d'un témoignage depuis le site
    if (req.method === "POST" && path === "/envoyer") {
      if (!ok) return json({ err: "interdit" }, 403, cors);
      let b; try { b = await req.json(); } catch { return json({ err: "format" }, 400, cors); }
      if (b.site) return json({ ok: true }, 200, cors); // champ piège rempli par les robots
      const t = clean(b);
      if (!t) return json({ err: "incomplet" }, 400, cors);
      const rk = "r:" + await sha((req.headers.get("CF-Connecting-IP") || "x") + new Date().toISOString().slice(0, 13));
      const n = Number(await env.TEMO.get(rk)) || 0;
      if (n >= MAX_PAR_HEURE) return json({ err: "trop" }, 429, cors);
      await env.TEMO.put(rk, String(n + 1), { expirationTtl: 3600 });
      t.id = Date.now().toString(36) + Math.random().toString(36).slice(2, 7);
      t.date = new Date().toISOString().slice(0, 10);
      await env.TEMO.put("p:" + t.id, JSON.stringify(t));
      return json({ ok: true }, 200, cors);
    }

    // modération
    if (req.method === "GET" && path === "/admin") {
      return new Response(ADMIN, { headers: { "Content-Type": "text/html; charset=utf-8", "X-Robots-Tag": "noindex", "Content-Security-Policy": "default-src 'self'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; connect-src 'self'; frame-ancestors 'none'" } });
    }
    if (req.method === "POST" && path.startsWith("/admin/")) {
      if (!sameKey(req.headers.get("X-Key") || "", env.ADMIN_KEY || "")) return json({ err: 401 }, 401, {});
      let b = {}; try { b = await req.json(); } catch {}
      const id = txt(b.id, 30).replace(/[^a-z0-9]/g, "");
      const c = txt(b.c, 40).replace(/[^a-z]/g, "");
      if (path === "/admin/liste") {
        const l = await env.TEMO.list({ prefix: "p:", limit: 100 });
        const items = (await Promise.all(l.keys.map(k => env.TEMO.get(k.name, "json")))).filter(Boolean);
        return json({ items }, 200, {});
      }
      if (path === "/admin/valider" && id) {
        const t = await env.TEMO.get("p:" + id, "json");
        if (!t) return json({ err: "introuvable" }, 404, {});
        const L = (await env.TEMO.get("c:" + t.c, "json")) || [];
        L.unshift(t);
        await env.TEMO.put("c:" + t.c, JSON.stringify(L.slice(0, 200)));
        const R = (await env.TEMO.get("recent", "json")) || [];
        R.unshift(t);
        await env.TEMO.put("recent", JSON.stringify(R.slice(0, 60)));
        await env.TEMO.put("n", String((Number(await env.TEMO.get("n")) || 0) + 1));
        await env.TEMO.delete("p:" + id);
        return json({ ok: true }, 200, {});
      }
      if (path === "/admin/refuser" && id) { await env.TEMO.delete("p:" + id); return json({ ok: true }, 200, {}); }
      if (path === "/admin/publies" && c) return json({ items: (await env.TEMO.get("c:" + c, "json")) || [] }, 200, {});
      if (path === "/admin/retirer" && c && id) {
        const L = ((await env.TEMO.get("c:" + c, "json")) || []).filter(t => t.id !== id);
        await env.TEMO.put("c:" + c, JSON.stringify(L));
        const R = ((await env.TEMO.get("recent", "json")) || []).filter(t => t.id !== id);
        await env.TEMO.put("recent", JSON.stringify(R));
        await env.TEMO.put("n", String(Math.max(0, (Number(await env.TEMO.get("n")) || 1) - 1)));
        return json({ ok: true }, 200, {});
      }
      return json({ err: "inconnu" }, 404, {});
    }
    return json({ err: "inconnu" }, 404, cors);
  },
};
