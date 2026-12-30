from pathlib import Path
import sys

p = Path(sys.argv[1])
h = p.read_text(encoding="utf-8")

old = '''      <select id="avatarCropPosition" class="avatar-crop-select" aria-label="Posição do enquadramento da foto">
        <option value="center">Centralizado</option>
        <option value="top">Priorizar parte superior</option>
        <option value="bottom">Priorizar parte inferior</option>
        <option value="left">Priorizar lado esquerdo</option>
        <option value="right">Priorizar lado direito</option>
      </select>'''
new = old + '''
      <label class="avatar-crop-label" for="avatarZoom">Zoom <output id="avatarZoomValue">1,0×</output></label>
      <input id="avatarZoom" class="avatar-zoom" type="range" min="1" max="2.5" step="0.1" value="1" aria-label="Aproximar ou afastar o enquadramento da foto">'''
if old not in h:
    raise SystemExit("Controle de enquadramento não encontrado.")
h = h.replace(old, new, 1)

css = """
.avatar-zoom{width:100px;max-width:34vw;accent-color:var(--wine);vertical-align:middle}
#avatarZoomValue{display:inline-block;min-width:27px;color:var(--wine);font-weight:800}
.avatar-crop-select{min-width:145px}
@media(max-width:390px){.profile-edit-row{align-items:flex-start}.profile-avatar-actions{gap:7px}.avatar-crop-select{max-width:100%}.avatar-zoom{width:90px}}
"""
if "</style>" not in h:
    raise SystemExit("CSS principal não encontrado.")
h = h.replace("</style>", css + "\n</style>", 1)

old_crop = """ const side=Math.min(bitmap.width,bitmap.height);
 let sx=(bitmap.width-side)/2,sy=(bitmap.height-side)/2;
 if(position==='top')sy=0;
 if(position==='bottom')sy=bitmap.height-side;
 if(position==='left')sx=0;
 if(position==='right')sx=bitmap.width-side;
 const canvas=document.createElement('canvas');canvas.width=512;canvas.height=512;
 const ctx=canvas.getContext('2d');if(!ctx)throw new Error('Não foi possível preparar a imagem neste aparelho.');
 ctx.drawImage(bitmap,sx,sy,side,side,0,0,512,512);"""
new_crop = """ const zoom=Math.max(1,Math.min(2.5,Number($('avatarZoom')?.value||1)));
 const side=Math.min(bitmap.width,bitmap.height)/zoom;
 let sx=(bitmap.width-side)/2,sy=(bitmap.height-side)/2;
 if(position==='top')sy=0;
 if(position==='bottom')sy=bitmap.height-side;
 if(position==='left')sx=0;
 if(position==='right')sx=bitmap.width-side;
 sx=Math.max(0,Math.min(bitmap.width-side,sx));sy=Math.max(0,Math.min(bitmap.height-side,sy));
 const canvas=document.createElement('canvas');canvas.width=512;canvas.height=512;
 const ctx=canvas.getContext('2d');if(!ctx)throw new Error('Não foi possível preparar a imagem neste aparelho.');
 ctx.drawImage(bitmap,sx,sy,side,side,0,0,512,512);"""
if old_crop not in h:
    raise SystemExit("Rotina de recorte da foto não encontrada.")
h = h.replace(old_crop, new_crop, 1)

handlers = """
  const avatarZoom=$('avatarZoom'),avatarZoomValue=$('avatarZoomValue');
  if(avatarZoom&&avatarZoomValue)avatarZoom.addEventListener('input',()=>{avatarZoomValue.textContent=Number(avatarZoom.value).toFixed(1).replace('.',',')+'×';});
"""
needle = "  const avatarInput=$('avatarInput');"
if needle not in h:
    raise SystemExit("Ponto de integração do seletor de foto não encontrado.")
h = h.replace(needle, handlers + needle, 1)

for token in ["id=\"avatarZoom\"", "const zoom=", "avatarZoomValue"]:
    if token not in h:
        raise SystemExit("Teste do controle de zoom falhou: " + token)

p.write_text(h, encoding="utf-8")
print("Controle de zoom do enquadramento integrado.")
