from pathlib import Path
import sys

p = Path(sys.argv[1])
h = p.read_text(encoding="utf-8")

old = '<div class="profileicon">♙</div>'
new = """<div class="profile-edit-row">
  <div class="profile-avatar" id="profileAvatar"><span id="profileAvatarInitials">CD</span></div>
  <div class="profile-avatar-tools">
    <strong>Foto de perfil</strong>
    <p>Escolha uma foto para aparecer na comunidade.</p>
    <div class="profile-avatar-actions">
      <label class="avatar-upload-button" for="avatarInput">Escolher foto</label>
      <input id="avatarInput" type="file" accept="image/jpeg,image/png,image/webp" hidden>
      <label class="avatar-crop-label" for="avatarCropPosition">Posição</label>
      <select id="avatarCropPosition" class="avatar-crop-select" aria-label="Posição do enquadramento da foto">
        <option value="center">Centralizar</option>
        <option value="top">Mais para cima</option>
        <option value="bottom">Mais para baixo</option>
        <option value="left">Mais à esquerda</option>
        <option value="right">Mais à direita</option>
      </select>
      <label class="avatar-crop-label" for="avatarZoom">Zoom <span id="avatarZoomValue">1×</span></label>
      <input id="avatarZoom" class="avatar-zoom" type="range" min="1" max="2.5" step="0.1" value="1" aria-label="Zoom do enquadramento da foto">
      <button id="removeAvatarBtn" class="avatar-remove-button" type="button" style="display:none">Remover</button>
    </div>
  </div>
</div>
<div id="avatarMessage" class="avatar-message" role="status" aria-live="polite"></div>"""
if old not in h:
    raise SystemExit("Ícone antigo do perfil não encontrado.")
h = h.replace(old, new, 1)

css = """
.profile-edit-row{display:flex;align-items:center;gap:15px;margin:0 0 18px}
.profile-avatar{width:88px;height:88px;flex:0 0 88px;border-radius:50%;overflow:hidden;display:grid;place-items:center;background:linear-gradient(145deg,#f3e3dc,#e8cbc2);border:3px solid #fff;box-shadow:0 0 0 1px #dfc8c0,0 7px 18px #6d29301a;color:var(--wine);font:600 24px Georgia,serif}
.profile-avatar img,.member-avatar img{width:100%;height:100%;object-fit:cover;display:block}
.profile-avatar-tools{min-width:0;flex:1}
.profile-avatar-tools strong{display:block;font-size:13px;color:#4f3734}
.profile-avatar-tools p{font-size:10px;color:var(--muted);line-height:1.4;margin:4px 0 9px}
.profile-avatar-actions{display:flex;align-items:center;gap:8px;flex-wrap:wrap}
.avatar-upload-button,.avatar-remove-button{display:inline-flex;align-items:center;justify-content:center;border-radius:9px;padding:9px 12px;font-size:10px;font-weight:850;cursor:pointer}
.avatar-upload-button{background:var(--wine);color:white}
.avatar-remove-button{border:1px solid #eadfdb;background:#fff;color:#876f6c}
.avatar-crop-label{font-size:10px;color:#806d68;font-weight:700;margin-left:2px}
.avatar-crop-select{max-width:100%;border:1px solid #e5d8d2;border-radius:8px;padding:8px;background:#fffdfa;color:#503b37;font-size:10px}
.avatar-zoom{width:100%;max-width:150px;accent-color:var(--wine);vertical-align:middle}
.avatar-message{display:none;margin:-5px 0 12px;padding:9px 11px;border-radius:9px;font-size:10px;line-height:1.45}
.avatar-message.show{display:block}.avatar-message.error{background:#fff0ef;color:#9a302d}.avatar-message.success{background:#edf5ee;color:#315d3b}
.member-avatar{overflow:hidden}
.medal-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:11px}
.medal-card{display:grid;grid-template-columns:66px minmax(0,1fr);gap:10px;align-items:center;padding:11px;border:1px solid #e9ddd5;border-radius:15px;background:linear-gradient(145deg,#fffefa,#fbf6f0);min-width:0;box-shadow:0 5px 15px #4b292908;opacity:1}
.medal-card.earned{border-color:#ddc59c;background:linear-gradient(145deg,#fffdf6,#f8f0e2);box-shadow:0 6px 17px #a17b3517}
.medal-card.locked{opacity:.72;background:#f8f5f2;box-shadow:none}
.medal-art{height:72px;width:66px;position:relative;display:grid;place-items:start center;padding-top:1px}
.medal-coin{width:54px;height:54px;border-radius:50%;display:grid;place-items:center;position:relative;z-index:1;border:2px solid #fff8e8;box-shadow:0 0 0 2px var(--medal-edge),inset 0 0 0 3px #ffffff70,0 4px 8px #3b252022;background:radial-gradient(circle at 35% 25%,#fff9d9,var(--medal-mid) 48%,var(--medal-dark));color:#fff;text-shadow:0 1px 3px #4a2c2c66;font-size:21px}
.medal-coin:before{content:'✦';position:absolute;inset:5px;border:1px solid #ffffff80;border-radius:50%;display:grid;place-items:start center;padding-top:2px;font-size:7px;color:#fff9}
.medal-ribbon{position:absolute;z-index:0;top:43px;width:25px;height:27px;background:linear-gradient(90deg,var(--medal-dark),var(--medal-mid));clip-path:polygon(0 0,100% 0,100% 100%,50% 77%,0 100%);filter:drop-shadow(0 2px 1px #0002)}
.medal-copy{min-width:0}
.medal-copy strong{display:block;font:700 10px/1.25 Inter,system-ui,sans-serif;color:#503b37}
.medal-copy small{display:block;font-size:8px;line-height:1.35;color:var(--muted);margin-top:3px}
.medal-progress{height:5px;background:#ece5de;border-radius:20px;overflow:hidden;margin-top:7px}
.medal-progress span{display:block;height:100%;border-radius:20px;background:linear-gradient(90deg,var(--medal-mid),var(--medal-dark))}
.medal-meta{font-size:8px;color:#8b7777;margin-top:4px}
.medal-tier-1{--medal-edge:#9a9d73;--medal-mid:#a4b17d;--medal-dark:#68784c}
.medal-tier-10{--medal-edge:#bb8d68;--medal-mid:#d9ac80;--medal-dark:#9b604c}
.medal-tier-30{--medal-edge:#9b9da8;--medal-mid:#c9cbd1;--medal-dark:#777e90}
.medal-tier-50{--medal-edge:#b58e4d;--medal-mid:#e5c274;--medal-dark:#a46d30}
.medal-tier-100{--medal-edge:#b28e54;--medal-mid:#efd28b;--medal-dark:#b28238}
.medal-tier-200{--medal-edge:#8e779e;--medal-mid:#b59acb;--medal-dark:#705488}
.medal-tier-365{--medal-edge:#9b6d47;--medal-mid:#d9a66b;--medal-dark:#76232d}
@media(max-width:360px){.medal-grid{grid-template-columns:1fr}.profile-edit-row{gap:11px}.profile-avatar{width:78px;height:78px;flex-basis:78px}}
"""
if "</style>" not in h:
    raise SystemExit("Fechamento do CSS não encontrado.")
h = h.replace("</style>", css + "\n</style>", 1)

# Include avatar_url in profile fetch and community list.
h = h.replace(".select('id,full_name,created_at,is_admin').eq('id',user.id).maybeSingle()", ".select('id,full_name,created_at,is_admin,avatar_url').eq('id',user.id).maybeSingle()", 1)
h = h.replace(".select('id,full_name,created_at').order('full_name',{ascending:true})", ".select('id,full_name,created_at,avatar_url').order('full_name',{ascending:true})", 1)
h = h.replace("codes:badgeMap.get(p.id)||[]}))", "codes:badgeMap.get(p.id)||[],avatar:p.avatar_url||null}))", 1)
h = h.replace("m.days,m.id===currentUser.id,m.codes)).join('')", "m.days,m.id===currentUser.id,m.codes,m.avatar)).join('')", 1)

# Replace memberCard through the next named function.
new_card = """function memberCard(name,role,total,isYou=false,codes=[],avatarUrl=null){
 const earned=BADGES.filter(b=>codes.includes(b.code));
 const initials=name.trim().split(/\\s+/).slice(0,2).map(x=>x[0]).join('').toUpperCase();
 const avatar=avatarUrl?'<img src="'+escapeHTML(avatarUrl)+'" alt="Foto de '+escapeHTML(name)+'" loading="lazy">':escapeHTML(initials);
 return '<article class="member-card"><div class="member-avatar">'+avatar+'</div><div class="member-main"><div class="member-top"><strong>'+escapeHTML(name)+'</strong><span class="member-role">'+(isYou?'Você':role)+'</span></div><div class="member-meta">'+total+' '+(total===1?'dia concluído':'dias concluídos')+' · '+earned.length+' '+(earned.length===1?'medalha':'medalhas')+'</div><div class="member-medals">'+(earned.length?earned.map(b=>'<span class="mini-medal">'+b.icon+' '+b.name+'</span>').join(''):'<span class="mini-medal">🌱 Primeira medalha no primeiro dia</span>')+'</div></div></article>';
}
"""
start = h.find("function memberCard(")
end = h.find("async function renderCommunity()", start)
if start < 0 or end < 0:
    raise SystemExit("Função memberCard não encontrada.")
h = h[:start] + new_card + h[end:]

profile_renderer = """function renderProfileAvatar(){
 const host=$('profileAvatar');if(!host)return;
 const name=$('name')?.value?.trim()||currentProfile?.full_name||'Coram Deo';
 const initials=name.split(/\\s+/).slice(0,2).map(x=>x[0]).join('').toUpperCase();
 const url=currentProfile?.avatar_url;
 host.innerHTML=url?'<img src="'+escapeHTML(url)+'" alt="Foto de perfil de '+escapeHTML(name)+'">':'<span>'+escapeHTML(initials||'CD')+'</span>';
 const remove=$('removeAvatarBtn');if(remove)remove.style.display=url?'inline-flex':'none';
}
"""
h = h.replace("function renderStats(){", profile_renderer + "function renderStats(){", 1)
h = h.replace("function renderStats(){", "function renderStats(){\n renderProfileAvatar();", 1)

avatar_functions = """function showAvatarMessage(message,type='success'){
 const box=$('avatarMessage');if(!box)return;box.textContent=message;box.className='avatar-message show '+type;
}
async function makeAvatarBlob(file,position='center'){
 if(!file||!['image/jpeg','image/png','image/webp'].includes(file.type))throw new Error('Use uma imagem JPG, PNG ou WEBP.');
 if(file.size>8*1024*1024)throw new Error('A imagem original deve ter no máximo 8 MB.');
 let bitmap;
 if(window.createImageBitmap){bitmap=await createImageBitmap(file);}
 else{
  const url=URL.createObjectURL(file);const image=new Image();image.src=url;
  try{await image.decode();bitmap=image;}finally{URL.revokeObjectURL(url);}
 }
 const zoom=Math.max(1,Math.min(2.5,Number($('avatarZoom')?.value||1)));
 const side=Math.min(bitmap.width,bitmap.height)/zoom;
 let sx=(bitmap.width-side)/2,sy=(bitmap.height-side)/2;
 if(position==='top')sy=0;
 if(position==='bottom')sy=bitmap.height-side;
 if(position==='left')sx=0;
 if(position==='right')sx=bitmap.width-side;
 const canvas=document.createElement('canvas');canvas.width=512;canvas.height=512;
 const ctx=canvas.getContext('2d');if(!ctx)throw new Error('Não foi possível preparar a imagem neste aparelho.');
 ctx.drawImage(bitmap,sx,sy,side,side,0,0,512,512);
 if(bitmap.close)bitmap.close();
 const blob=await new Promise(resolve=>canvas.toBlob(resolve,'image/webp',0.86));
 if(!blob)throw new Error('Não foi possível converter a foto. Tente outra imagem.');
 return blob;
}
async function uploadProfileAvatar(file){
 if(!currentUser||!supabase)throw new Error('Entre no aplicativo antes de escolher uma foto.');
 const position=$('avatarCropPosition')?.value||'center';
 const blob=await makeAvatarBlob(file,position),path=currentUser.id+'/avatar.webp';
 const {error:uploadError}=await supabase.storage.from('coram-avatars').upload(path,blob,{upsert:true,contentType:'image/webp',cacheControl:'3600'});
 if(uploadError)throw uploadError;
 const {data}=supabase.storage.from('coram-avatars').getPublicUrl(path);
 const avatarUrl=data.publicUrl+'?v='+Date.now();
 const {data:profile,error}=await supabase.from('profiles').update({avatar_url:avatarUrl}).eq('id',currentUser.id).select('id,full_name,created_at,is_admin,avatar_url').single();
 if(error)throw error;
 currentProfile=profile;renderProfileAvatar();await renderCommunity();
 showAvatarMessage('Foto de perfil atualizada. Ela já aparece na comunidade.','success');
}
async function removeProfileAvatar(){
 if(!currentUser||!supabase)return;
 const path=currentUser.id+'/avatar.webp';
 const {data:profile,error}=await supabase.from('profiles').update({avatar_url:null}).eq('id',currentUser.id).select('id,full_name,created_at,is_admin,avatar_url').single();
 if(error)throw error;
 currentProfile=profile;renderProfileAvatar();
 const {error:removeError}=await supabase.storage.from('coram-avatars').remove([path]);
 if(removeError)console.warn('A referência da foto foi removida, mas o arquivo antigo não foi excluído:',removeError.message);
 await renderCommunity();showAvatarMessage('Foto removida do perfil.','success');
}
"""
anchor = "function showAdminMessage(message,type='success')"
if anchor not in h:
    raise SystemExit("Funções administrativas não encontradas.")
h = h.replace(anchor, avatar_functions + anchor, 1)

new_medals = """function renderMedals(){
 const total=done.length;
 $('profilemedals').innerHTML=BADGES.map(b=>{
  const got=earnedBadgeCodes.includes(b.code),progress=Math.min(100,Math.round(total/b.days*100)),remaining=Math.max(0,b.days-total);
  return '<article class="medal-card '+(got?'earned':'locked')+'"><div class="medal-art medal-tier-'+b.days+'"><div class="medal-ribbon"></div><div class="medal-coin">'+b.icon+'</div></div><div class="medal-copy"><strong>'+escapeHTML(b.name)+'</strong><small>'+(got?'Conquista desbloqueada':b.detail)+'</small><div class="medal-progress"><span style="width:'+progress+'%"></span></div><small class="medal-meta">'+(got?'Conquistada':'Faltam '+remaining+' '+(remaining===1?'dia':'dias'))+'</small></div></article>';
 }).join('');
}
"""
start = h.find("function renderMedals()")
end = h.find("function renderReadingHistory()", start)
if start < 0 or end < 0:
    raise SystemExit("Função renderMedals não encontrada.")
h = h[:start] + new_medals + h[end:]

# Keep avatar URL when saving the existing profile.
h = h.replace(".select('id,full_name,created_at,is_admin').single()", ".select('id,full_name,created_at,is_admin,avatar_url').single()", 1)

handlers = """  const zoomControl=$('avatarZoom');
  if(zoomControl)zoomControl.addEventListener('input',()=>{const value=$('avatarZoomValue');if(value)value.textContent=Number(zoomControl.value).toFixed(1).replace('.0','')+'×';});
  const avatarInput=$('avatarInput');
  if(avatarInput)avatarInput.addEventListener('change',async()=>{
   const file=avatarInput.files?.[0];if(!file)return;
   const button=$('removeAvatarBtn');if(button)button.disabled=true;
   showAvatarMessage('Preparando e enviando sua foto…','success');
   try{await uploadProfileAvatar(file);}
   catch(error){showAvatarMessage(error?.message||'Não foi possível enviar a foto. Tente novamente.','error');}
   finally{avatarInput.value='';if(button)button.disabled=false;const zoom=$('avatarZoom');if(zoom){zoom.value='1';const label=$('avatarZoomValue');if(label)label.textContent='1×';}}
  });
  const removeAvatar=$('removeAvatarBtn');
  if(removeAvatar)removeAvatar.addEventListener('click',async()=>{
   if(!confirm('Remover sua foto de perfil?'))return;
   removeAvatar.disabled=true;
   try{await removeProfileAvatar();}
   catch(error){showAvatarMessage(error?.message||'Não foi possível remover a foto.','error');}
   finally{removeAvatar.disabled=false;}
  });
"""
needle = "  const saveProfile=$('saveprofile');if(saveProfile)saveProfile.onclick=async()=>{"
if needle not in h:
    raise SystemExit("Evento de salvar perfil não encontrado.")
h = h.replace(needle, handlers + needle, 1)

# The app already selects the date using America/Sao_Paulo; also refresh on resume/focus.
h = h.replace(
    "window.coramDayTicker=setInterval(refreshBrazilDay,60000);document.addEventListener('visibilitychange',()=>{if(!document.hidden)refreshBrazilDay();});",
    "window.coramDayTicker=setInterval(refreshBrazilDay,30000);document.addEventListener('visibilitychange',()=>{if(!document.hidden)refreshBrazilDay();});window.addEventListener('pageshow',refreshBrazilDay);window.addEventListener('focus',refreshBrazilDay);",
    1
)

for token in ["coram-avatars","avatar_url","uploadProfileAvatar","removeProfileAvatar","medal-tier-365","pageshow"]:
    if token not in h:
        raise SystemExit("Validação de integração falhou: "+token)


# Simplify the mobile hero: one readable message, without the duplicate 365-day block.
hero_script = """
<script>
document.addEventListener('DOMContentLoaded',()=>{
 const clean=t=>(t||'').replace(/\\s+/g,' ').trim();
 const nodes=[...document.querySelectorAll('h1,h2,h3,p,div,span')];
 const duplicate=nodes.find(el=>el.children.length===0&&clean(el.textContent)==='Sua caminhada na Palavra.');
 if(duplicate){
  let block=duplicate;
  for(let i=0;i<7&&block.parentElement;i++){
   block=block.parentElement;
   if(/365\\s*DIAS/i.test(block.innerText||block.textContent||'')){block.remove();break;}
  }
 }
 const tagline=nodes.find(el=>el.children.length===0&&clean(el.textContent)==='Um dia de cada vez. Juntos na Palavra.')
  ||nodes.find(el=>el.children.length===0&&clean(el.textContent)==='Um dia de cada vez.');
 if(tagline){
  tagline.textContent='Uma jornada diária pelas Escrituras: cresça no conhecimento de Deus e permaneça na Palavra durante todo o ano.';
  tagline.classList.add('hero-subtitle-readable');
 }
});
</script>
"""
h = h.replace("</body>", hero_script + "\n</body>", 1)
h = h.replace("</style>", ".hero-subtitle-readable{font-size:clamp(15px,4vw,18px)!important;line-height:1.55!important;max-width:42rem!important;margin-top:14px!important;color:#786b66!important}\n</style>", 1)
if "hero-subtitle-readable" not in h:
    raise SystemExit("Ajuste da apresentação inicial não foi aplicado.")

p.write_text(h, encoding="utf-8")
print("Personalização de perfil, medalhas e virada automática do dia integrada.")
