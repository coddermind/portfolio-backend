"""Extract displayable WhatsApp message content from WAHA payloads."""
import re

def _walk(v):
    if isinstance(v,dict):
        yield v
        for x in v.values(): yield from _walk(x)
    elif isinstance(v,list):
        for x in v: yield from _walk(x)

def extract_message_content(payload):
    p=payload if isinstance(payload,dict) else {}
    media=p.get("media") if isinstance(p.get("media"),dict) else {}
    mime=str(media.get("mimetype") or media.get("mimeType") or "")
    raw_type=str(p.get("type") or "").lower()
    # infer from nested WA message keys / mime
    nested=""
    for d in _walk(p.get("_data") or {}):
        for k in d:
            if k.endswith("Message") and k not in ("message","protocolMessage"):
                nested=k[:-7].lower(); break
        if nested: break
    kind=raw_type or nested
    if mime.startswith("image/"): kind="sticker" if "sticker" in kind or mime=="image/webp" and "sticker" in str(p) else "image"
    elif mime.startswith("video/"): kind="video"
    elif mime.startswith("audio/"): kind="audio"
    elif media or p.get("hasMedia"): kind="document"
    if kind in ("chat","text","conversation","extendedtext",""): kind="text"
    if kind in ("ptt","voice"): kind="audio"
    if kind in ("image","video","audio","document","sticker"): pass
    elif "location" in kind: kind="location"
    elif "contact" in kind or "vcard" in kind: kind="contact"
    # caption/body full, no strip internal
    caption=""
    for src in (p,media):
        for k in ("caption","body","text"):
            if isinstance(src.get(k),str) and src[k].strip(): caption=src[k]; break
        if caption: break
    if not caption:
        for d in _walk(p.get("_data") or {}):
            if isinstance(d.get("caption"),str) and d["caption"].strip(): caption=d["caption"]; break
    location=None
    for d in _walk(p):
        lat=d.get("latitude",d.get("lat")); lng=d.get("longitude",d.get("lng",d.get("lon")))
        if lat is not None and lng is not None:
            try: location={"latitude":float(lat),"longitude":float(lng),"name":str(d.get("name") or ""),"address":str(d.get("address") or "")}
            except: pass
            break
    if location: kind="location"
    contact=None
    vcard=""
    for d in _walk(p):
        if isinstance(d.get("vcard"),str): vcard=d["vcard"]; break
        if isinstance(d.get("displayName"),str) and (d.get("vcard") or "contact" in kind):
            contact={"name":d["displayName"],"phone":""}; break
    if vcard:
        kind="contact"
        name=re.search(r"^FN:(.+)$",vcard,re.M); tel=re.search(r"TEL[^:]*:(.+)$",vcard,re.M)
        contact={"name":name.group(1).strip() if name else "Contact","phone":tel.group(1).strip() if tel else ""}
    return {"message_type":kind,"caption":caption,"has_media":bool(p.get("hasMedia") or media),"media_url":str(media.get("url") or ""),"media_mimetype":mime,"media_filename":str(media.get("filename") or ""),"media_error":str(media.get("error") or ""),"location":location,"contact":contact}
