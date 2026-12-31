from pathlib import Path
import json
import re
import sys

# Um catálogo de referências escolhidas por relevância bíblica e distribuídas
# pelos capítulos do plano. A seleção só considera referências contidas na leitura do dia.
CATALOG = {
    "Gênesis": "1:27 2:7 3:15 4:7 5:24 6:8 7:1 8:22 9:13 11:6 12:2 13:14 14:19 15:6 16:13 17:1 18:14 19:16 20:6 21:6 22:14 23:4 24:27 25:23 26:24 27:28 28:15 29:20 30:22 31:3 32:28 33:10 34:30 35:3 36:43 37:5 38:26 39:2 40:8 41:16 42:21 43:30 44:33 45:5 46:3 47:9 48:15 49:10 50:20",
    "Êxodo": "3:14 4:12 6:7 12:13 14:14 15:2 16:4 17:15 19:5 20:3 23:25 33:14 34:6",
    "Levítico": "11:44 16:30 19:2 19:18 20:7 26:12",
    "Números": "6:24 11:23 14:8 23:19 24:17",
    "Deuteronômio": "4:29 6:5 7:9 8:3 10:12 30:19 31:6 32:4",
    "Josué": "1:8 1:9 24:15",
    "Juízes": "2:18 6:12 10:16 21:25",
    "Rute": "1:16 2:12 4:14",
    "1 Samuel": "2:2 12:24 16:7 17:47 30:6",
    "2 Samuel": "7:22 22:31 22:33",
    "1 Reis": "8:61 18:21 19:12",
    "2 Reis": "6:16 19:19",
    "1 Crônicas": "16:11 29:11 29:14",
    "2 Crônicas": "7:14 20:12 20:15 30:9 32:8",
    "Esdras": "7:10 8:22",
    "Neemias": "2:18 8:10 9:17",
    "Ester": "4:14 8:16",
    "Jó": "19:25 23:10 42:2",
    "Salmos": "1:1 8:4 16:8 19:1 23:1 25:4 27:1 31:24 32:8 34:8 37:5 42:1 46:1 51:10 55:22 62:1 63:1 73:26 84:11 90:12 91:1 100:4 103:1 107:1 116:1 119:9 119:105 121:1 130:5 139:14 143:8 145:18 150:6",
    "Provérbios": "1:7 2:6 3:5 3:6 4:23 8:17 9:10 10:12 11:2 12:25 13:20 14:12 15:1 16:3 16:9 18:10 19:21 20:7 21:3 22:6 23:17 24:16 27:17 28:13 31:30",
    "Eclesiastes": "3:1 3:11 5:10 7:14 12:13",
    "Cânticos": "2:4 8:7",
    "Isaías": "6:8 9:6 26:3 30:15 40:31 41:10 43:2 53:5 55:8 55:9 61:1",
    "Jeremias": "1:5 17:7 17:8 29:11 31:3 33:3",
    "Lamentações": "3:22 3:23",
    "Ezequiel": "11:19 18:32 36:26 37:5",
    "Daniel": "3:17 3:18 6:22 12:3",
    "Oséias": "6:6 14:4",
    "Joel": "2:13 2:28",
    "Amós": "5:24",
    "Obadias": "1:3",
    "Jonas": "2:2 4:2",
    "Miqueias": "6:8 7:18",
    "Naum": "1:7",
    "Habacuque": "2:4 3:17",
    "Sofonias": "3:17",
    "Ageu": "2:9",
    "Zacarias": "4:6 9:9",
    "Malaquias": "3:6",
    "Mateus": "1:21 5:14 5:16 6:33 7:12 11:28 16:24 22:37 28:19",
    "Marcos": "8:34 10:45 12:30",
    "Lucas": "1:37 6:31 10:27 15:7 19:10 24:6",
    "João": "1:1 1:14 3:16 8:12 10:10 11:25 13:34 14:6 15:5 16:33 17:17 20:29",
    "Atos": "1:8 2:42 4:12 16:31 20:24",
    "Romanos": "1:16 5:8 8:1 8:28 12:2 12:21",
    "1 Coríntios": "10:13 13:4 15:58 16:14",
    "2 Coríntios": "4:16 5:17 12:9",
    "Gálatas": "2:20 5:22 6:9",
    "Efésios": "2:8 3:20 4:32 6:10",
    "Filipenses": "1:6 4:6 4:13",
    "Colossenses": "3:12 3:23",
    "1 Tessalonicenses": "5:16 5:18",
    "2 Tessalonicenses": "3:3",
    "1 Timóteo": "4:12 6:12",
    "2 Timóteo": "1:7 3:16 4:7",
    "Tito": "2:11",
    "Filemom": "1:6",
    "Hebreus": "4:12 11:1 12:1 13:8",
    "Tiago": "1:5 1:22 2:17 4:7",
    "1 Pedro": "1:3 5:7",
    "2 Pedro": "1:3 3:9",
    "1 João": "1:9 4:7 4:19",
    "2 João": "1:6",
    "3 João": "1:4",
    "Judas": "1:3",
    "Apocalipse": "21:4 22:13",
}

EXTRA_CATALOG = {
    "Êxodo": "7:5 8:19 9:16 11:7 22:22 25:8 28:2 29:45 30:22 36:5 37:1 38:8 40:34",
    "Levítico": "1:4 2:13 3:16 4:20 5:5 6:13 7:37 9:24 12:7 13:46 14:7 15:31 17:11 18:5 21:8 22:31 23:22 25:18",
    "Números": "1:53 2:34 7:2 8:2 16:5 17:8 18:20 20:12 21:8 22:38 26:65 27:18 31:23 32:23 33:14 34:2 35:34",
    "Deuteronômio": "1:31 2:7 11:26 12:28 13:4 18:15 19:15 20:4 21:23 22:5 24:19 26:18 27:26 28:2 29:9",
    "Josué": "4:24 5:14 6:20 10:25 14:12 15:19 18:3 21:45",
    "Juízes": "7:7 8:23 11:30 12:5 16:28 17:6 18:6",
    "1 Samuel": "4:3 5:3 6:12 7:12 8:7 9:6 13:14 14:6 20:42 21:6 23:16 24:17 25:32 26:23 28:15 29:4",
    "2 Samuel": "1:23 2:1 5:12 9:3 10:12 11:27 12:13 14:14 15:25 18:33 19:30",
    "1 Reis": "2:2 3:9 6:13 10:9 13:14 15:4 21:29 22:14",
    "2 Reis": "10:30 12:15 13:23 18:5 22:2 25:30",
    "1 Crônicas": "2:1 4:10 5:20 9:22 12:32 15:13 22:19 27:6",
    "2 Crônicas": "6:14 12:7 14:11 16:9 18:21 34:31",
    "Esdras": "1:5",
    "Neemias": "13:14",
    "Ester": "2:17 9:22",
    "Jó": "1:21 4:17 5:17 9:10 11:13 14:5 21:22 27:4 28:28 31:1 33:4 34:21 37:5 38:4",
    "Salmos": "4:8 11:7 15:1 22:24 29:11 35:27 45:1 57:7 66:20 76:7 78:4 80:19 82:3 87:3 96:1 99:9 106:1 112:1 113:3 126:5 133:1 136:1 141:3 146:2",
    "Provérbios": "6:23 25:11",
    "Cânticos": "4:7",
    "Isaías": "14:27 19:19 28:16 32:17 35:4 45:22 49:15 58:6 64:8 65:24",
    "Jeremias": "6:16 23:6 34:17 39:18 44:28 46:27 48:10 50:20 51:15",
    "Lamentações": "2:19",
    "Ezequiel": "3:17 17:24 20:19 24:16 28:26 32:7 45:1 47:9",
    "Oséias": "2:19 4:6 10:12",
    "Amós": "3:3 9:11",
    "Miqueias": "3:8 5:2",
    "Zacarias": "8:23",
}
for book, verses in EXTRA_CATALOG.items():
    CATALOG[book] = " ".join(filter(None, (CATALOG.get(book, ""), verses)))

ONE_CHAPTER_BOOKS = {"Obadias", "Filemom", "2 João", "3 João", "Judas"}

def parse_reading(ref):
    text = str(ref or "").strip()
    if text in ONE_CHAPTER_BOOKS:
        return {"book": text, "start": 1, "end": 1, "verse_start": 1, "verse_end": 10**9}
    m = re.match(r"^(.+?)\s+(\d+)(?:-(\d+))?(?::(\d+)(?:-(\d+))?)?$", text)
    if not m:
        return None
    return {
        "book": m.group(1),
        "start": int(m.group(2)),
        "end": int(m.group(3) or m.group(2)),
        "verse_start": int(m.group(4) or 1),
        "verse_end": int(m.group(5) or (m.group(4) or 10**9)),
        "ref": text,
    }

def choose(reading):
    if not reading:
        return None
    for candidate in CATALOG.get(reading["book"], "").split():
        chapter_s, verse_s = candidate.split(":")
        chapter, verse = int(chapter_s), int(verse_s)
        if reading["start"] <= chapter <= reading["end"]:
            if chapter == reading["start"] == reading["end"] and not (reading["verse_start"] <= verse <= reading["verse_end"]):
                continue
            return chapter, verse, True
    chapter = (reading["start"] + reading["end"]) // 2
    verse = max(2, reading["verse_start"]) if reading["start"] == reading["end"] else 2
    if reading["start"] == reading["end"]:
        verse = min(verse, reading["verse_end"])
    return chapter, verse, False

def build():
    p = Path(sys.argv[1])
    html = p.read_text(encoding="utf-8")
    start = html.find("const DATA=")
    if start < 0:
        raise SystemExit("Não encontrei a lista DATA do plano.")
    data_start = html.find("[", start)
    try:
        data, _ = json.JSONDecoder().raw_decode(html[data_start:])
    except Exception as exc:
        raise SystemExit("Não consegui interpretar os 365 dias do plano: " + str(exc))
    if len(data) != 365:
        raise SystemExit(f"Esperava 365 dias no plano; encontrei {len(data)}.")

    catalog_js = json.dumps(CATALOG, ensure_ascii=False, separators=(",", ":"))
    js = r'''
const KEY_VERSE_CATALOG = __CATALOG__;
function parseKeyVerseReading(ref){
  const text=String(ref||'').trim();
  if(ONE_CHAPTER_BOOKS.has(text))return {book:text,startChapter:1,endChapter:1,startVerse:1,endVerse:Number.MAX_SAFE_INTEGER,ref:text};
  const m=text.match(/^(.+?)\s+(\d+)(?:-(\d+))?(?::(\d+)(?:-(\d+))?)?$/);
  if(!m)return null;
  return {book:m[1],startChapter:Number(m[2]),endChapter:Number(m[3]||m[2]),startVerse:Number(m[4]||1),endVerse:Number(m[5]||(m[4]||Number.MAX_SAFE_INTEGER)),ref:text};
}
function keyVerseForDay(x){
  const readings=[
    {testament:'Antigo Testamento',ref:x?.ot},
    {testament:'Novo Testamento',ref:x?.nt}
  ].map(item=>({...item,range:parseKeyVerseReading(item.ref)})).filter(item=>item.range);
  for(const reading of readings){
    const range=reading.range;
    const candidates=(KEY_VERSE_CATALOG[range.book]||'').split(/\s+/).filter(Boolean);
    for(const candidate of candidates){
      const parts=candidate.split(':');
      const chapter=Number(parts[0]),verse=Number(parts[1]);
      if(chapter<range.startChapter||chapter>range.endChapter)continue;
      if(range.startChapter===range.endChapter&&(verse<range.startVerse||verse>range.endVerse))continue;
      const parsed=parseReference(range.book+' '+chapter+':'+verse,true);
      if(parsed)return {...parsed,reading:reading.ref,testament:reading.testament,isCurated:true};
    }
  }
  const reading=readings[0];
  if(!reading)return null;
  const range=reading.range;
  const chapter=Math.floor((range.startChapter+range.endChapter)/2);
  let verse=range.startChapter===range.endChapter?Math.max(2,range.startVerse):2;
  if(range.startChapter===range.endChapter)verse=Math.min(verse,range.endVerse);
  const parsed=parseReference(range.book+' '+chapter+':'+verse,true);
  return parsed?{...parsed,reading:reading.ref,testament:reading.testament,isCurated:false}:null;
}
'''.replace("__CATALOG__", catalog_js)
    js = js.replace(r"\\s", r"\s")
    marker_start = "/* CORAM DAILY KEY VERSE START */"
    marker_end = "/* CORAM DAILY KEY VERSE END */"
    wrapped = marker_start + "\n" + js + "\n" + marker_end
    pattern = re.compile(r"function keyVerseForDay\(x\)\s*\{.*?\n\}", re.S)
    html, count = pattern.subn(lambda _: wrapped, html, count=1)
    if count != 1:
        raise SystemExit("Não encontrei exatamente uma função keyVerseForDay para substituir.")
    html, note_count = re.subn(
        r"Referência selecionada da leitura do Antigo Testamento · Bíblia Online \(ACF\)\.",
        "Versículo escolhido dentro das leituras do dia · Bíblia Online (ACF).",
        html,
        count=1,
    )
    if note_count != 1:
        raise SystemExit("Não encontrei o texto de apoio do card do versículo-chave.")
    p.write_text(html, encoding="utf-8")

    curated = 0
    fallbacks = []
    for item in data:
        readings = [parse_reading(item.get("ot")), parse_reading(item.get("nt"))]
        selected = None
        source = None
        for reading in readings:
            if not reading:
                continue
            candidate = choose(reading)
            if candidate and candidate[2]:
                selected, source = candidate, reading
                break
        if not selected:
            source = next((reading for reading in readings if reading), None)
            selected = choose(source) if source else None
        if not selected or not source:
            raise SystemExit("Não foi possível selecionar versículo para " + item.get("date", "?"))
        chapter, verse, is_curated = selected
        if not (source["start"] <= chapter <= source["end"]):
            raise SystemExit("Capítulo fora da passagem no dia " + item.get("date", "?"))
        if chapter == source["start"] == source["end"] and not (source["verse_start"] <= verse <= source["verse_end"]):
            raise SystemExit("Versículo fora da passagem no dia " + item.get("date", "?"))
        if is_curated:
            curated += 1
        else:
            fallbacks.append((item.get("date"), item.get("ot"), item.get("nt")))
    if fallbacks:
        missing = "; ".join(f"{date}: {ot} / {nt}" for date, ot, nt in fallbacks)
        raise SystemExit("Faltam versículos curados para o plano: " + missing)
    if not html.count(marker_start) or not html.count(marker_end):
        raise SystemExit("A função final de versículo-chave não foi inserida.")
    if "Math.random" in html[html.index(marker_start):html.index(marker_end)]:
        raise SystemExit("A seleção não pode depender de aleatoriedade.")
    first = choose(parse_reading(data[0]["ot"]))
    if first != (1, 27, True):
        raise SystemExit("O primeiro dia deve destacar Gênesis 1:27.")
    print(f"Versículos curados e validados: {curated}/365 dias. Nenhum dia usa seleção de segurança.")
    print("Amostra: " + "; ".join(f"{d['date']}: {d['ot']} / {d['nt']}" for d in data[:3]))
    print("Versículo do dia 1: Gênesis 1:27. A seleção acompanha o dia exibido e não usa sorteio.")

if __name__ == "__main__":
    build()
