from pathlib import Path
import re, sys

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
async function makeAvatarBlob(file){
 if(!file||!['image/jpeg','image/png','image/webp'].includes(file.type))throw new Error('Use uma imagem JPG, PNG ou WEBP.');
 if(file.size>8*1024*1024)throw new Error('A imagem original deve ter no máximo 8 MB.');
 let bitmap;
 if(window.createImageBitmap){bitmap=await createImageBitmap(file);}
 else{
  const url=URL.createObjectURL(file);const image=new Image();image.src=url;
  try{await image.decode();bitmap=image;}finally{URL.revokeObjectURL(url);}
 }
 const side=Math.min(bitmap.width,bitmap.height);
 const sx=(bitmap.width-side)/2,sy=(bitmap.height-side)/2;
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
 const blob=await makeAvatarBlob(file),path=currentUser.id+'/avatar.webp';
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

handlers = """  const avatarInput=$('avatarInput');
  if(avatarInput)avatarInput.addEventListener('change',async()=>{
   const file=avatarInput.files?.[0];if(!file)return;
   const button=$('removeAvatarBtn');if(button)button.disabled=true;
   showAvatarMessage('Preparando e enviando sua foto…','success');
   try{await uploadProfileAvatar(file);}
   catch(error){showAvatarMessage(error?.message||'Não foi possível enviar a foto. Tente novamente.','error');}
   finally{if(button)button.disabled=false;avatarInput.value='';}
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
 const homeHeading=document.querySelector('#home > .page-heading');
 if(homeHeading)homeHeading.remove();
 const intro=document.querySelector('.sidebar-intro');
 const tagline=intro?.querySelector('p');
 if(tagline){
  tagline.textContent='Uma jornada diária pelas Escrituras: cresça no conhecimento de Deus e permaneça na Palavra durante todo o ano.';
  tagline.classList.add('hero-subtitle-readable');
 }
 const syncIntroVisibility=()=>{
  if(!intro)return;
  const home=document.querySelector('#home');
  const homeVisible=!!home&&getComputedStyle(home).display!=='none'&&!home.hidden;
  intro.hidden=!homeVisible;
  intro.setAttribute('aria-hidden',String(!homeVisible));
 };
 syncIntroVisibility();
 const home=document.querySelector('#home');
 if(home){
  new MutationObserver(syncIntroVisibility).observe(home,{attributes:true,attributeFilter:['class','style','hidden']});
 }
 document.querySelectorAll('.nav button').forEach(button=>{
  button.addEventListener('click',()=>requestAnimationFrame(syncIntroVisibility));
 });
});
</script>
"""
h = h.replace("</body>", hero_script + "\n</body>", 1)
h = h.replace("</style>", ".sidebar-intro[hidden]{display:none!important}.hero-subtitle-readable{font-size:clamp(15px,4vw,18px)!important;line-height:1.55!important;max-width:42rem!important;margin-top:14px!important;color:#786b66!important}\n</style>", 1)
if "hero-subtitle-readable" not in h:
    raise SystemExit("Ajuste da apresentação inicial não foi aplicado.")


# Apply final corrections after all build transformations.
schedule_fixes = [
 (r'("date": "2027-05-01", "month": "Maio", "day": 1, "nt": )"Lucas 21:20-38"', r'\1"Lucas 21:19-38"'),
 (r'("date": "2027-05-13", "month": "Maio", "day": 13, "nt": )"João 3:19-38"', r'\1"João 3:19-36"'),
 (r'("date": "2027-08-01", "month": "Agosto", "day": 1, "nt": "Romanos 4", "ot": )"Salmos 57-58"', r'\1"Salmos 57-59"')
]
for pattern, replacement in schedule_fixes:
 h, changed = re.subn(pattern, replacement, h, count=1)
 if changed != 1: raise SystemExit("Falha ao corrigir leitura: " + pattern)

community_function = """async function renderCommunity(){
 if(!supabase||!currentUser)return;
 const {data:summary,error:sErr}=await supabase.from('community_reading_summary').select('user_id,full_name,created_at,avatar_url,completed_days,badge_codes').order('completed_days',{ascending:false});
 if(sErr){$('memberlist').innerHTML='<p class="muted">Não foi possível carregar a comunidade agora.</p>';return;}
 const people=(summary||[]).map(p=>({id:p.user_id,name:p.full_name||'Membro da comunidade',days:Number(p.completed_days)||0,codes:p.badge_codes||[],avatar:p.avatar_url||null})).sort((a,b)=>b.days-a.days||a.name.localeCompare(b.name,'pt-BR'));
 $('communitycount').textContent=people.length;
 const countLabel=$('communitycount').nextElementSibling;
 if(countLabel)countLabel.textContent=people.length===1?'pessoa caminhando junta':'pessoas caminhando juntas';
 $('communityempty').style.display=people.length?'none':'block';
 $('memberlist').innerHTML=people.map(m=>memberCard(m.name,m.id===currentUser.id?'Você':'Membro',m.days,m.id===currentUser.id,m.codes,m.avatar)).join('');
}
"""
start = h.find("async function renderCommunity(){")
end = h.find("\nfunction readingCell(", start)
if start < 0 or end < 0: raise SystemExit("Não encontrei renderCommunity.")
h = h[:start] + community_function + h[end:]

button_html = """<button class="check ${done.includes(x.date)?'done':''}" onclick="toggle('${x.date}')">${done.includes(x.date)?'✓ Dia concluído':'Marcar o dia como concluído'}</button>"""
if button_html not in h: raise SystemExit("Botão duplicado não encontrado.")
h = h.replace(button_html, "", 1)
pattern = r"(\$\('todaycards'\)\.innerHTML=.*?\.join\(''\);)"
replacement = r"""\1
 const completionButton=document.createElement('button');
 completionButton.className='check'+(done.includes(x.date)?' done':'');
 completionButton.textContent=done.includes(x.date)?'✓ Dia concluído':'Marcar o dia como concluído';
 completionButton.onclick=()=>toggle(x.date);
 $('todaycards').append(completionButton);"""
h, count = re.subn(pattern, replacement, h, count=1)
if count != 1: raise SystemExit("Falha ao adicionar botão único.")

old_progress = """const percent=Math.round(done.length/365*100);
 $('percent').textContent=percent+'%';
 $('bar').style.width=percent+'%';
 $('progressdetail').textContent=`${done.length} de 365 dias concluídos na sua conta.`;"""
new_progress = """const percent=done.length===0?0:Math.max(0.1,Math.round(done.length/365*1000)/10);
 $('percent').textContent=done.length+' / 365 · '+percent.toLocaleString('pt-BR',{minimumFractionDigits:1,maximumFractionDigits:1})+'%';
 $('bar').style.width=percent+'%';
 $('progressdetail').textContent=`${done.length} de 365 dias concluídos na sua conta.`;"""
if old_progress not in h: raise SystemExit("Cálculo de progresso não encontrado.")
h = h.replace(old_progress, new_progress, 1)

old_toggle = """async function toggle(d){
 if(!currentUser||!supabase)return;"""
new_toggle = """async function toggle(d){
 if(!currentUser||!supabase)return;
 if(d>brazilTodayISO()){showAuthMessage('Essa leitura ficará disponível para conclusão a partir do dia indicado.','error');return;}"""
if old_toggle not in h: raise SystemExit("Função toggle não encontrada.")
h = h.replace(old_toggle, new_toggle, 1)

h = h.replace(
 "if(fullName.length<2||fullName.length>70){showAuthMessage('Digite seu nome completo (2 a 70 caracteres).','error');return;}",
 "if(fullName.length<2||fullName.length>70||!/[\\p{L}]/u.test(fullName)){showAuthMessage('Digite um nome válido, com pelo menos uma letra (2 a 70 caracteres).','error');return;}"
)
h = h.replace(
 "if(name.length<2||name.length>70){alert('Informe um nome entre 2 e 70 caracteres.');return;}",
 "if(name.length<2||name.length>70||!/[\\p{L}]/u.test(name)){alert('Informe um nome válido, com pelo menos uma letra (2 a 70 caracteres).');return;}"
)

ux_css = """
@media(max-width:760px){
 .top{padding:18px 20px 22px!important;border-radius:0 0 20px 20px!important;min-height:0!important}
 .brand{gap:13px!important}
 .brand-logo{width:120px!important;max-width:38vw!important;max-height:58px!important;object-fit:contain}
 .brand-caption{font-size:10px!important;line-height:1.45!important;letter-spacing:.12em!important;max-width:160px!important}
 .sidebar-intro{display:block!important;margin-top:19px!important}
 .top .eyebrow{font-size:10px!important;letter-spacing:.14em!important;margin-bottom:8px!important}
 .top h1{font-size:32px!important;line-height:1.1!important}
 .top p{font-size:13px!important;line-height:1.5!important;margin-top:8px!important}
 .nav button{min-height:66px!important;padding:9px 3px!important;gap:6px!important}
 .nav button .nav-icon{width:26px!important;height:25px!important;font-size:20px!important}
 .nav button svg{width:22px!important;height:22px!important}
 .nav button .nav-text{font-size:10px!important;line-height:1.2!important;max-width:100%;overflow-wrap:anywhere}
 .content{padding-top:28px!important}
 .page-heading h2{font-size:36px!important}.page-heading p{font-size:12px!important;line-height:1.5!important}.page-kicker{font-size:10px!important}
 .datebar{padding:12px 13px!important}.datebar strong{font-size:10px!important;letter-spacing:.07em!important}.datebar select{font-size:12px!important;min-height:42px!important}
 .label{font-size:10px!important;letter-spacing:.11em!important}.card h2{font-size:20px!important;line-height:1.25!important}.ref{font-size:17px!important}
 .check{font-size:13px!important;min-height:46px!important}.proghead{font-size:13px!important;gap:8px}.progress-link{padding:13px!important}
 .sectiontitle{font-size:26px!important}.monthrow button{font-size:11px!important;min-height:40px!important}.plan-header span{font-size:8px!important}
 .dayrow{grid-template-columns:34px minmax(0,1fr) minmax(0,1fr)!important;gap:6px!important;padding:8px 0!important}
 .daynum{min-height:70px!important;font-size:12px!important}.reading-cell{min-height:70px!important;padding:10px 7px 8px!important}
 .reading-kicker{font-size:8px!important;letter-spacing:.06em!important}.reading-cell .scripture-link{font-size:11.5px!important;line-height:1.3!important}
 .peek-btn{width:25px!important;height:25px!important;min-width:25px!important;min-height:25px!important;font-size:13px!important;margin-left:3px!important}
 .community-banner h2{font-size:28px!important}.community-banner p{font-size:12px!important;line-height:1.5!important}.member-meta{font-size:11px!important}
 .muted{font-size:13px!important;line-height:1.55!important}
}
@media(max-width:380px){
 .top{padding-left:16px!important;padding-right:16px!important}.brand-logo{width:108px!important;max-width:34vw!important}.brand-caption{font-size:9px!important}
 .nav button .nav-text{font-size:9.5px!important}.dayrow{grid-template-columns:32px minmax(0,1fr) minmax(0,1fr)!important;gap:4px!important}
 .reading-cell .scripture-link{font-size:10.5px!important}
}
.peek-btn{width:44px!important;height:44px!important;min-width:44px!important;min-height:44px!important;font-size:16px!important;margin-left:4px!important}
#todaycards>.check{grid-column:1/-1;margin:0 0 10px}
.profile-settings{margin:14px 0 20px}.nav.has-admin{grid-template-columns:repeat(5,minmax(0,1fr))}
.a11y-help{font-size:13px!important}.accessibility-panel .a11y-group legend{font-size:14px}.accessibility-panel .a11y-rate{font-size:13px}
"""
h = h.replace("</style>", ux_css + "\n</style>", 1)

h = re.sub(r"\s*<button class=\"auth-forgot\" id=\"authFirstAdmin\"[^>]*>.*?</button>", "", h, count=1, flags=re.S)
h = h.replace("$('authFirstAdmin').style.display=admin?'block':'none';", "$('authFirstAdmin')&&($('authFirstAdmin').style.display='none');")
h = h.replace("const firstAdmin=$('authFirstAdmin');if(firstAdmin)firstAdmin.addEventListener('click',()=>setAuthMode('admin_signup'));", "")

h = h.replace("const CORAM_ADMIN_EMAIL='andretakeo61@gmail.com';", "")
h = h.replace("if(admin||signup||link){$('authEmail').value='andretakeo61@gmail.com';$('authEmail').readOnly=true;}", "if(admin||signup||link){$('authEmail').value='';$('authEmail').readOnly=false;}")
h = h.replace("$('authEmail').value=user.email||'andretakeo61@gmail.com';", "$('authEmail').value=user.email||'';")
h = h.replace("$('authEmail').required=showEmail;$('authEmail').readOnly=link;", "$('authEmail').required=showEmail;$('authEmail').readOnly=false;")
h = h.replace("if(email!==CORAM_ADMIN_EMAIL){showAuthMessage('Somente o e-mail administrativo autorizado pode usar esse acesso.','error');return;}", "")
h = h.replace("if(email!==CORAM_ADMIN_EMAIL){showAuthMessage('A recuperação está disponível somente para o e-mail administrativo autorizado.','error');return;}", "")
h = h.replace("{email:CORAM_ADMIN_EMAIL,password}", "{email,password}")
h = h.replace("email:CORAM_ADMIN_EMAIL,password", "email,password")
h = h.replace("coram_pending_email:CORAM_ADMIN_EMAIL", "coram_pending_email:email")
h = h.replace("{email:CORAM_ADMIN_EMAIL,data:metadata}", "{email,data:metadata}")
h = h.replace("+CORAM_ADMIN_EMAIL+", "+email+")
if "andretakeo61@gmail.com" in h or "CORAM_ADMIN_EMAIL" in h: raise SystemExit("E-mail fixo ainda aparece no HTML.")

for token in ["community_reading_summary", "Lucas 21:19-38", "João 3:19-36", "Salmos 57-59", "finally{if(button)button.disabled=false;avatarInput.value='';}"]:
 if token not in h: raise SystemExit("Validação final falhou: " + token)

p.write_text(h, encoding="utf-8")
print("Personalização de perfil, medalhas e virada automática do dia integrada.")


# Visible feedback and reliable save handling for the daily completion button.
h = p.read_text(encoding='utf-8')
today_feedback = '<div class="today-action-message" id="todayActionMessage" role="status" aria-live="polite"></div>'
today_cards = '<div id="todaycards"></div>'
if today_feedback not in h:
    if today_cards not in h:
        raise SystemExit('Não encontrei o espaço das leituras para exibir o retorno do botão.')
    h = h.replace(today_cards, today_cards + today_feedback, 1)
feedback_css = """
.today-action-message{display:none;margin:10px 0 0;padding:10px 13px;border:1px solid #e8d8d1;border-radius:10px;background:#fffaf6;color:#72524d;font-size:11px;line-height:1.5}
.today-action-message.show{display:block}
.today-action-message.success{background:#edf5ee;border-color:#d3e5d5;color:#315d3b}
.today-action-message.error{background:#fff0ef;border-color:#f0d0cd;color:#963c37}
.today-action-message.info{background:#fff8e9;border-color:#ead9b8;color:#765a2c}
"""
if 'today-action-message{' not in h:
    h = h.replace('</style>', feedback_css + '</style>', 1)
old_click = 'completionButton.onclick=()=>toggle(x.date);'
if old_click not in h:
    raise SystemExit('Não encontrei o evento de clique do botão de conclusão.')
h = h.replace(old_click, 'completionButton.onclick=()=>toggle(x.date,completionButton);', 1)
start = h.find('async function toggle(d){')
end = h.find('\nfunction renderHome(){', start)
if start < 0 or end < 0:
    raise SystemExit('Não encontrei a função toggle no HTML gerado.')
new_toggle = """const pendingCompletionDates = new Set();
function showTodayActionMessage(message,type='info'){
 const box=$('todayActionMessage');if(!box)return;
 box.textContent=message;box.className='today-action-message show '+type;
}
async function toggle(d,sourceButton=null){
 if(!currentUser||!supabase){
  showTodayActionMessage('Sua conta ainda está carregando. Atualize a página e tente novamente.','error');return;
 }
 const today=brazilTodayISO();
 const latestAvailable=today<'2027-01-01'?'2027-01-01':today;
 if(d>latestAvailable){
  showTodayActionMessage('Essa leitura ainda é futura. Você poderá marcá-la a partir de '+fmt(d)+'.','info');return;
 }
 if(pendingCompletionDates.has(d))return;
 pendingCompletionDates.add(d);
 if(sourceButton){sourceButton.disabled=true;sourceButton.textContent='Salvando…';}
 const wasDone=done.includes(d);
 try{
  const result=wasDone
   ? await supabase.from('reading_completions').delete().eq('user_id',currentUser.id).eq('reading_date',d)
   : await supabase.from('reading_completions').insert({user_id:currentUser.id,reading_date:d});
  if(result.error)throw result.error;
  done=wasDone?done.filter(x=>x!==d):[...done,d];
  done.sort();
  await refreshOwnBadges();
  renderHome();renderStats();renderMonth();await renderCommunity();
  showTodayActionMessage(wasDone?'Leitura desmarcada.':'Dia marcado como concluído! Seu progresso foi salvo.','success');
 }catch(error){
  console.error('Falha ao salvar a leitura:',error);
  showTodayActionMessage('Não foi possível salvar sua leitura. Verifique sua conexão e tente novamente.','error');
  if(sourceButton){sourceButton.disabled=false;sourceButton.textContent=wasDone?'✓ Dia concluído':'Marcar o dia como concluído';}
 }finally{
  pendingCompletionDates.delete(d);
 }
}
"""
h = h[:start] + new_toggle + h[end:]
p.write_text(h, encoding='utf-8')



# Coram Deo accessibility panel: scalable text, screen-reader support and full Bible speech.
h = p.read_text(encoding="utf-8")

accessibility_css = """
.accessibility-toggle{display:flex;align-items:center;justify-content:space-between;gap:12px;width:100%;border:1px solid #d8c4b7;background:#fffdfa;color:#76232d;border-radius:13px;padding:14px 16px;min-height:54px;box-shadow:0 4px 14px #321d1b0c;font:800 14px/1.3 system-ui,sans-serif;cursor:pointer}
.accessibility-toggle:focus-visible,.accessibility-panel button:focus-visible,.accessibility-panel select:focus-visible{outline:3px solid #d5a64b;outline-offset:3px}
.accessibility-panel{position:relative;right:auto;bottom:auto;z-index:2;width:100%;max-height:none;overflow:visible;margin-top:10px;padding:17px;background:#fffdfa;border:2px solid #d8c4b7;border-radius:15px;box-shadow:0 8px 22px #26141212;color:#2b2020}
.accessibility-panel[hidden]{display:none!important}
.a11y-head{display:flex;align-items:center;justify-content:space-between;gap:12px;margin-bottom:12px}
.a11y-head h2{font:700 20px/1.2 system-ui,sans-serif;margin:0;color:#76232d}
.a11y-close{border:1px solid #d8c8bf;background:#fff;border-radius:9px;min-width:44px;min-height:44px;font-size:20px;cursor:pointer;color:#54242a}
.a11y-group{border:0;padding:0;margin:14px 0}
.a11y-group legend{font-weight:800;color:#553d39;margin-bottom:8px}
.a11y-font-options{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:7px}
.accessibility-panel button:not(.a11y-close){border:1px solid #c9aaa5;background:#fff;color:#76232d;border-radius:10px;padding:10px 9px;min-height:46px;font:750 12px/1.3 system-ui,sans-serif;cursor:pointer}
.accessibility-panel button[aria-pressed="true"]{background:#76232d;color:#fff;border-color:#76232d}
.a11y-audio-actions{display:grid;grid-template-columns:1fr 1fr;gap:8px}
.accessibility-panel .a11y-primary{background:#76232d!important;color:#fff!important;border-color:#76232d!important}
.accessibility-panel .a11y-stop{grid-column:1/-1;border-color:#806d69!important;color:#493c39!important}
.a11y-rate{display:flex;align-items:center;justify-content:space-between;gap:12px;margin-top:10px;font-size:13px}
.a11y-rate select{min-height:44px;border:1px solid #c9aaa5;border-radius:9px;background:#fff;padding:8px;color:#2b2020}
.a11y-status{min-height:24px;margin:10px 0 0;padding:9px 10px;border-radius:9px;background:#f5eee9;color:#4e3936;font-size:12px;line-height:1.5}
.a11y-help{margin:11px 0 0;color:#5d514e;font-size:12px;line-height:1.55}
.a11y-contrast-row{display:flex;align-items:center;gap:9px;min-height:44px}
.a11y-contrast-row input{width:20px;height:20px;accent-color:#76232d}
html[data-coram-a11y-scale] [data-coram-a11y-font-target]{font-size:max(11px,calc(var(--coram-a11y-base-size)*var(--coram-a11y-scale)))!important}
html[data-coram-a11y-scale] #todaycards{grid-template-columns:1fr!important}
html[data-coram-a11y-scale] .plan-header{display:none!important}
html[data-coram-a11y-scale] .dayrow{grid-template-columns:42px minmax(0,1fr)!important;gap:9px!important}
html[data-coram-a11y-scale] .dayrow .daynum{grid-column:1;grid-row:span 2;min-height:100%;height:auto}
html[data-coram-a11y-scale] .dayrow .reading-cell{grid-column:2;min-height:68px;padding:12px!important}
html[data-coram-a11y-scale] .datebar{flex-wrap:wrap;gap:9px}
html[data-coram-a11y-scale] .datebar select{max-width:100%;min-height:44px}
html[data-coram-a11y-scale] .nav button,html[data-coram-a11y-scale] .check,html[data-coram-a11y-scale] .peek-btn{min-height:44px}
html[data-coram-high-contrast]{--wine:#5b101b;--wine2:#681522;--cream:#fff;--paper:#fff;--ink:#100d0d;--muted:#3e3331;--line:#8b7771}
html[data-coram-high-contrast] .muted,html[data-coram-high-contrast] .note,html[data-coram-high-contrast] .a11y-help{color:#302725!important}
html[data-coram-high-contrast] .card,html[data-coram-high-contrast] .reading-cell,html[data-coram-high-contrast] .progress{border-color:#76615b!important}
@media(max-width:700px){
 .accessibility-panel{padding:14px}
}
@media(prefers-reduced-motion:reduce){*,*::before,*::after{scroll-behavior:auto!important;animation-duration:.01ms!important;animation-iteration-count:1!important;transition-duration:.01ms!important}}
"""
if "accessibility-toggle{" not in h:
    h = h.replace("</style>", accessibility_css + "\n</style>", 1)

accessibility_html = """
<div class="profile-settings">
 <button class="accessibility-toggle" id="accessibilityToggle" type="button" aria-controls="accessibilityPanel" aria-expanded="false"><span>Configurações de acessibilidade</span><span aria-hidden="true">＋</span></button>
 <aside class="accessibility-panel" id="accessibilityPanel" aria-label="Configurações de acessibilidade" hidden>
 <div class="a11y-head"><h2>Acessibilidade</h2><button class="a11y-close" id="accessibilityClose" type="button" aria-label="Fechar configurações de acessibilidade">×</button></div>
 <fieldset class="a11y-group"><legend>Tamanho do texto</legend>
  <div class="a11y-font-options" role="group" aria-label="Escolha o tamanho do texto">
   <button type="button" data-a11y-scale="1" aria-pressed="true">Padrão</button>
   <button type="button" data-a11y-scale="1.18" aria-pressed="false">Maior</button>
   <button type="button" data-a11y-scale="1.35" aria-pressed="false">Muito maior</button>
  </div>
 </fieldset>
 <label class="a11y-contrast-row"><input type="checkbox" id="accessibilityContrast"> Alto contraste</label>
 <fieldset class="a11y-group"><legend>Ouvir a Bíblia</legend>
  <div class="a11y-audio-actions">
   <button class="a11y-primary" id="accessibilitySpeakNt" type="button">Ouvir Novo Testamento</button>
   <button class="a11y-primary" id="accessibilitySpeakOt" type="button">Ouvir Antigo Testamento</button>
   <button class="a11y-stop" id="accessibilityStop" type="button" disabled>Parar áudio</button>
  </div>
  <label class="a11y-rate" for="accessibilityVoice"><span>Voz disponível</span><select id="accessibilityVoice"><option value="">Automática</option></select></label>
  <label class="a11y-rate" for="accessibilityRate"><span>Velocidade da voz</span><select id="accessibilityRate"><option value="0.8">Mais devagar</option><option value="0.95" selected>Normal</option><option value="1.1">Mais rápido</option></select></label>
  <p class="a11y-status" id="accessibilityStatus" role="status" aria-live="polite" aria-atomic="true">Escolha uma leitura para ouvir o texto completo do dia.</p>
 </fieldset>
 <p class="a11y-help"><strong>Para quem usa leitor de tela:</strong> os controles foram preparados para navegação por teclado, TalkBack (Android) e VoiceOver (iPhone). O áudio usa a tradução Almeida Corrigida Fiel (ACF) e precisa de internet.</p>
</aside>
</div>
"""
if 'id="accessibilityToggle"' not in h:
    profile_anchor = '</button></div><div class="medal-section">'
    if profile_anchor not in h:
        raise SystemExit("Não encontrei o final do cartão de perfil para inserir as configurações.")
    h = h.replace(profile_anchor, '</button></div>' + accessibility_html + '<div class="medal-section">', 1)

accessibility_script = r"""
<script>
(()=>{
 const root=document.documentElement;
 const toggle=document.getElementById('accessibilityToggle');
 const panel=document.getElementById('accessibilityPanel');
 const close=document.getElementById('accessibilityClose');
 const status=document.getElementById('accessibilityStatus');
 const stopButton=document.getElementById('accessibilityStop');
 const speakNt=document.getElementById('accessibilitySpeakNt');
 const speakOt=document.getElementById('accessibilitySpeakOt');
 if(!toggle||!panel)return;

 const setStatus=(message)=>{if(status)status.textContent=message;};
 const fontTargets=(node)=>{
  const elements=[];
  if(node&&node.nodeType===1)elements.push(node);
  if(node&&node.querySelectorAll)elements.push(...node.querySelectorAll('*'));
  return elements;
 };
 const isTextTarget=(el)=>{
  if(!el||!el.tagName||['SCRIPT','STYLE','SVG','PATH','META','LINK'].includes(el.tagName))return false;
  if(['INPUT','SELECT','TEXTAREA'].includes(el.tagName))return true;
  return Array.from(el.childNodes||[]).some(n=>n.nodeType===3&&n.textContent.trim().length>0);
 };
 const captureFontBases=(nodes)=>{
  const targets=new Set();
  nodes.forEach(node=>fontTargets(node).forEach(el=>{if(isTextTarget(el)&&!el.hasAttribute('data-coram-a11y-font-target'))targets.add(el);}));
  const measured=[...targets].map(el=>({el,size:window.getComputedStyle(el).fontSize}));
  measured.forEach(({el,size})=>{
   el.style.setProperty('--coram-a11y-base-size',size);
   el.setAttribute('data-coram-a11y-font-target','');
  });
 };
 captureFontBases([document.body]);
 let chosenScale='1';
 try{
  const saved=localStorage.getItem('coram-deo-a11y-scale');
  if(['1','1.18','1.35'].includes(saved))chosenScale=saved;
 }catch(e){}
 const applyScale=(scale,announce=true)=>{
  chosenScale=scale;
  if(scale==='1'){
   root.removeAttribute('data-coram-a11y-scale');
   root.style.removeProperty('--coram-a11y-scale');
  }else{
   root.style.setProperty('--coram-a11y-scale',scale);
   root.setAttribute('data-coram-a11y-scale','');
  }
  panel.querySelectorAll('[data-a11y-scale]').forEach(button=>{
   button.setAttribute('aria-pressed',String(button.dataset.a11yScale===scale));
  });
  try{localStorage.setItem('coram-deo-a11y-scale',scale);}catch(e){}
  if(announce)setStatus(scale==='1'?'Tamanho padrão ativado.':scale==='1.18'?'Texto maior ativado.':'Texto muito maior ativado.');
 };
 applyScale(chosenScale,false);

 const observer=new MutationObserver(records=>{
  const added=[];
  records.forEach(record=>{
   record.addedNodes.forEach(node=>{
    const candidate=node.nodeType===1?node:node.parentElement;
    if(candidate)added.push(candidate);
   });
  });
  if(!added.length)return;
  const active=root.hasAttribute('data-coram-a11y-scale');
  if(active)root.removeAttribute('data-coram-a11y-scale');
  captureFontBases(added);
  if(active)root.setAttribute('data-coram-a11y-scale','');
 });
 observer.observe(document.body,{childList:true,subtree:true});

 const openPanel=()=>{
  panel.hidden=false;toggle.setAttribute('aria-expanded','true');
  const first=panel.querySelector('[data-a11y-scale]');
  if(first)first.focus();
 };
 const closePanel=()=>{
  panel.hidden=true;toggle.setAttribute('aria-expanded','false');toggle.focus();
 };
 toggle.addEventListener('click',()=>panel.hidden?openPanel():closePanel());
 close.addEventListener('click',closePanel);
 document.addEventListener('keydown',event=>{
  if(event.key==='Escape'&&!panel.hidden)closePanel();
 });
 panel.querySelectorAll('[data-a11y-scale]').forEach(button=>{
  button.addEventListener('click',()=>applyScale(button.dataset.a11yScale));
 });

 const contrast=document.getElementById('accessibilityContrast');
 try{
  const savedContrast=localStorage.getItem('coram-deo-a11y-contrast')==='true';
  if(savedContrast){root.setAttribute('data-coram-high-contrast','');if(contrast)contrast.checked=true;}
 }catch(e){}
 if(contrast)contrast.addEventListener('change',()=>{
  if(contrast.checked)root.setAttribute('data-coram-high-contrast','');
  else root.removeAttribute('data-coram-high-contrast');
  try{localStorage.setItem('coram-deo-a11y-contrast',String(contrast.checked));}catch(e){}
  setStatus(contrast.checked?'Alto contraste ativado.':'Alto contraste desativado.');
 });

 const parseA11yRange=(reference)=>{
  const match=reference.match(/^(.+?)\s+(\d+)(?::(\d+)-(\d+))?(?:-(\d+))?$/);
  if(match){
   return {
    book:match[1],
    startChapter:Number(match[2]),
    endChapter:Number(match[5]||match[2]),
    startVerse:Number(match[3]||1),
    endVerse:match[4]?Number(match[4]):null
   };
  }
  if(ONE_CHAPTER_BOOKS?.has(reference)){
   return {book:reference,startChapter:1,endChapter:1,startVerse:1,endVerse:null};
  }
  return null;
 };
 const bookCache=new Map();
 const fetchBook=(book)=>{
  if(bookCache.has(book))return bookCache.get(book);
  const id=BIBLE_API_BOOK?.[book];
  if(!id)return Promise.reject(new Error('Não encontrei o livro bíblico '+book+'.'));
  const url='https://raw.githubusercontent.com/maatheusgois/bible/main/versions/pt-br/acf/'+id+'/'+id+'.json';
  const promise=fetch(url).then(response=>{
   if(!response.ok)throw new Error('Não foi possível carregar '+book+'.');
   return response.json();
  }).then(data=>{
   if(!Array.isArray(data.chapters))throw new Error('O texto de '+book+' está indisponível.');
   return data;
  }).catch(error=>{bookCache.delete(book);throw error;});
  bookCache.set(book,promise);
  return promise;
 };
 const buildSpeechChunks=async(reference)=>{
  const range=parseA11yRange(reference);
  if(!range)throw new Error('Não consegui interpretar a referência '+reference+'.');
  const book=await fetchBook(range.book);
  if(range.startChapter<1||range.endChapter>book.chapters.length||range.endChapter<range.startChapter)throw new Error('A referência '+reference+' está fora do intervalo disponível.');
  const chunks=[];
  let current='';
  for(let chapter=range.startChapter;chapter<=range.endChapter;chapter++){
   const verses=book.chapters[chapter-1];
   if(!Array.isArray(verses))throw new Error('O capítulo '+chapter+' de '+range.book+' não está disponível.');
   const first=chapter===range.startChapter?range.startVerse:1;
   const last=chapter===range.endChapter&&range.endVerse!==null?Math.min(range.endVerse,verses.length):verses.length;
   if(first<1||first>verses.length||last<first)throw new Error('Os versículos de '+reference+' não estão disponíveis.');
   for(let verse=first;verse<=last;verse++){
    const text=verses[verse-1];
    if(typeof text!=='string'||!text.trim())continue;
    const line='Capítulo '+chapter+', versículo '+verse+'. '+text.trim();
    if(current.length+line.length>1900&&current){chunks.push(current);current='';}
    current+=(current?' ':'')+line;
   }
  }
  if(current)chunks.push(current);
  if(!chunks.length)throw new Error('Não encontrei o texto da leitura '+reference+'.');
  return chunks;
 };

 let speechToken=0;
 let speechRate=0.95;
 const rateSelect=document.getElementById('accessibilityRate');
 if(rateSelect)rateSelect.addEventListener('change',()=>{speechRate=Number(rateSelect.value)||0.95;setStatus('Velocidade da voz atualizada.');});
 const voiceSelect=document.getElementById('accessibilityVoice');
 const speechVoices=()=>window.speechSynthesis?.getVoices?.()||[];
 const portugueseVoices=()=>speechVoices().filter(item=>/^pt([_-]|$)/i.test(item.lang));
 const naturalScore=voice=>{
  const name=(voice.name||'').toLowerCase();
  return (/natural|neural|online/.test(name)?0:/(google|microsoft)/.test(name)?1:2);
 };
 const populateVoices=()=>{
  if(!voiceSelect)return;
  const available=portugueseVoices().sort((a,b)=>naturalScore(a)-naturalScore(b)||(a.name||'').localeCompare(b.name||'','pt-BR'));
  const previous=voiceSelect.value;
  voiceSelect.innerHTML='<option value="">Automática (melhor disponível)</option>';
  available.forEach(voice=>{
   const option=document.createElement('option');option.value=voice.voiceURI;
   option.textContent=voice.name+(naturalScore(voice)===0?' · natural':'')+' ('+voice.lang+')';
   voiceSelect.append(option);
  });
  let saved='';try{saved=localStorage.getItem('coram-deo-a11y-voice')||'';}catch(e){}
  const desired=available.some(v=>v.voiceURI===previous)?previous:saved;
  if(desired&&available.some(v=>v.voiceURI===desired))voiceSelect.value=desired;
  else if(!voiceSelect.value&&available.length)voiceSelect.value=available[0].voiceURI;
  if(!available.length)setStatus('Nenhuma voz em português foi encontrada no aparelho. Instale uma voz pt-BR nas configurações do dispositivo.');
 };
 if(voiceSelect)voiceSelect.addEventListener('change',()=>{
  try{localStorage.setItem('coram-deo-a11y-voice',voiceSelect.value);}catch(e){}
  setStatus(voiceSelect.value?'Voz selecionada.':'Usando a melhor voz disponível automaticamente.');
 });
 populateVoices();
 if('speechSynthesis' in window)window.speechSynthesis.addEventListener?.('voiceschanged',populateVoices);
 const configureUtterance=(utterance)=>{
  utterance.lang='pt-BR';utterance.rate=speechRate;utterance.pitch=1;
  const voices=portugueseVoices(),selectedVoice=voiceSelect?.value;
  const voice=(selectedVoice&&voices.find(item=>item.voiceURI===selectedVoice))||voices.sort((a,b)=>naturalScore(a)-naturalScore(b))[0];
  if(voice)utterance.voice=voice;
 };
 const playChunks=(chunks,label,token,index=0)=>{
  if(token!==speechToken)return;
  if(index>=chunks.length){
   if(stopButton)stopButton.disabled=true;
   setStatus('Leitura concluída: '+label+'.');
   return;
  }
  const utterance=new SpeechSynthesisUtterance(chunks[index]);
  configureUtterance(utterance);
  utterance.onend=()=>playChunks(chunks,label,token,index+1);
  utterance.onerror=(event)=>{
   if(token!==speechToken)return;
   if(stopButton)stopButton.disabled=true;
   setStatus('O áudio foi interrompido. Tente iniciar a leitura novamente. '+(event.error||''));
  };
  window.speechSynthesis.speak(utterance);
 };
 const startReading=async(kind)=>{
  if(!('speechSynthesis' in window)||!('SpeechSynthesisUtterance' in window)){
   setStatus('Este navegador não oferece leitura em voz alta. Ative o TalkBack ou VoiceOver no aparelho e abra uma das referências bíblicas.');
   return;
  }
  const day=typeof get==='function'?get(selected):null;
  const reading=day?(kind==='nt'?day.nt:day.ot):null;
  if(!reading){setStatus('Selecione um dia do plano antes de iniciar o áudio.');return;}
  const token=++speechToken;
  window.speechSynthesis.cancel();
  if(stopButton)stopButton.disabled=false;
  setStatus('Carregando o texto completo de '+reading+'.');
  const loadingCue=new SpeechSynthesisUtterance('Preparando a leitura.');
  configureUtterance(loadingCue);
  const chunksPromise=buildSpeechChunks(reading);
  loadingCue.onend=()=>{
   chunksPromise.then(chunks=>{
    if(token!==speechToken)return;
    setStatus('Lendo '+reading+'. Você pode usar o botão Parar áudio a qualquer momento.');
    playChunks(chunks,reading,token);
   }).catch(error=>{
    if(token!==speechToken)return;
    if(stopButton)stopButton.disabled=true;
    console.error('Falha ao carregar leitura para áudio:',error);
    setStatus((error?.message||'Não foi possível carregar o texto.')+' Verifique a conexão e tente novamente.');
   });
  };
  loadingCue.onerror=()=>{
   if(token!==speechToken)return;
   chunksPromise.then(chunks=>{if(token===speechToken)playChunks(chunks,reading,token);}).catch(error=>{
    if(token!==speechToken)return;
    if(stopButton)stopButton.disabled=true;
    setStatus(error?.message||'Não foi possível iniciar o áudio.');
   });
  };
  window.speechSynthesis.speak(loadingCue);
  chunksPromise.catch(()=>{});
 };
 if(speakNt)speakNt.addEventListener('click',()=>startReading('nt'));
 if(speakOt)speakOt.addEventListener('click',()=>startReading('ot'));
 const stopAudio=()=>{
  speechToken++;
  if('speechSynthesis' in window)window.speechSynthesis.cancel();
  if(stopButton)stopButton.disabled=true;
  setStatus('Leitura interrompida.');
 };
 if(stopButton)stopButton.addEventListener('click',stopAudio);
})();
</script>
"""
if 'const startReading=async(kind)' not in h:
    h = h.replace("</body>", accessibility_script + "\n</body>", 1)

required = [
 'id="accessibilityToggle"',
 'id="accessibilitySpeakNt"',
 'id="accessibilitySpeakOt"',
 'data-coram-a11y-scale',
 'function',
 'TalkBack',
 'SpeechSynthesisUtterance',
 'BIBLE_API_BOOK',
 'Almeida Corrigida Fiel'
]
for token in required:
    if token not in h:
        raise SystemExit('Validação da acessibilidade falhou: '+token)

p.write_text(h, encoding="utf-8")
print("Acessibilidade adicionada: fonte ampliável, contraste, leitor de tela e áudio bíblico completo.")



# Final accessibility, mobile sizing, admin member photo, and plan editor adjustments.
h = p.read_text(encoding="utf-8")

# Apply the mobile-first sizing adjustments to the generated HTML.
mobile_defaults = """
@media(max-width:760px){
 .top{padding:18px 20px 22px!important}
 .brand-logo{width:120px!important;max-width:38vw!important;max-height:58px!important}
 .brand-caption{font-size:10px!important;line-height:1.45!important;letter-spacing:.12em!important;max-width:160px!important}
 .sidebar-intro{display:block!important;margin-top:19px!important}
 .top .eyebrow{font-size:10px!important;margin-bottom:8px!important}
 .top h1{font-size:32px!important;line-height:1.1!important}
 .top p{font-size:13px!important;line-height:1.5!important}
 .nav button{min-height:66px!important;padding:9px 3px!important;gap:6px!important}
 .nav button .nav-icon{width:26px!important;height:25px!important;font-size:20px!important}
 .nav button svg{width:22px!important;height:22px!important}
 .nav button .nav-text{font-size:10px!important;line-height:1.2!important}
 .content{padding-top:28px!important}
 .page-heading h2{font-size:36px!important}.page-heading p{font-size:12px!important}.page-kicker{font-size:10px!important}
 .datebar strong{font-size:10px!important}.datebar select{font-size:12px!important;min-height:42px!important}
 .label{font-size:10px!important}.card h2{font-size:20px!important}.ref{font-size:17px!important}
 .check{font-size:13px!important;min-height:46px!important}.proghead{font-size:13px!important}
 .monthrow button{font-size:11px!important;min-height:40px!important}.plan-header span{font-size:8px!important}
 .dayrow{grid-template-columns:34px minmax(0,1fr) minmax(0,1fr)!important;gap:6px!important;padding:8px 0!important}
 .daynum{min-height:70px!important;font-size:12px!important}.reading-cell{min-height:70px!important;padding:10px 7px 8px!important}
 .reading-kicker{font-size:8px!important}.reading-cell .scripture-link{font-size:11.5px!important;line-height:1.3!important}
 .community-banner p{font-size:12px!important}.muted{font-size:13px!important;line-height:1.55!important}
}
@media(max-width:380px){
 .top{padding-left:16px!important;padding-right:16px!important}.brand-logo{width:108px!important;max-width:34vw!important}
 .brand-caption{font-size:9px!important}.nav button .nav-text{font-size:9.5px!important}
 .dayrow{grid-template-columns:32px minmax(0,1fr) minmax(0,1fr)!important;gap:4px!important}
 .reading-cell .scripture-link{font-size:10.5px!important}
}
.profile-settings{margin:14px 0 20px}
"""
if "mobile-defaults-coram" not in h:
    h = h.replace("</style>", mobile_defaults + "/* mobile-defaults-coram */\\n</style>", 1)

# Put the accessibility controls inside the member profile, not as a floating action.
if 'id="accessibilityToggle"' in h and 'class="profile-settings"' not in h:
    raise SystemExit("O painel de acessibilidade não foi movido para Meu perfil.")
if 'id="accessibilityToggle"' in h and h.find('id="accessibilityToggle"') < h.find('id="profile"'):
    raise SystemExit("O painel de acessibilidade ainda está fora de Meu perfil.")

# Let the existing reading functions use administrator overrides from Supabase.
if "let readingOverrides={};" not in h:
    state = "let selected=planDateForToday();let month=monthForDate(selected);"
    if state not in h: raise SystemExit("Estado de data não encontrado.")
    h = h.replace(state, "let readingOverrides={};"+state, 1)
get_old = "const $=id=>document.getElementById(id);const get=d=>DATA.find(x=>x.date===d);"
get_new = "const $=id=>document.getElementById(id);const get=d=>{const base=DATA.find(x=>x.date===d);return base?{...base,...(readingOverrides[d]||{})}:null};"
if get_old in h: h = h.replace(get_old,get_new,1)
elif get_new not in h: raise SystemExit("Função get() não encontrada.")
load_old = "done=(rows||[]).map(r=>r.reading_date);await refreshOwnBadges();"
load_new = """done=(rows||[]).map(r=>r.reading_date);
 const {data:overrideRows,error:overrideError}=await supabase.from('reading_plan_overrides').select('reading_date,nt_reading,ot_reading');
 if(overrideError){console.warn('Não foi possível carregar correções do plano:',overrideError.message);readingOverrides={};}
 else readingOverrides=Object.fromEntries((overrideRows||[]).map(row=>[row.reading_date,{nt:row.nt_reading,ot:row.ot_reading}]));
 await refreshOwnBadges();
 document.getElementById('adminPlanDate')?.dispatchEvent(new Event('change'));"""
if load_old in h: h=h.replace(load_old,load_new,1)
elif "from('reading_plan_overrides').select" not in h: raise SystemExit("Carregamento de progresso não encontrado.")
month_old="const items=DATA.filter(item=>monthForDate(item.date)===month);"
if month_old in h:h=h.replace(month_old,"const items=DATA.filter(item=>monthForDate(item.date)===month).map(item=>get(item.date));",1)
elif "map(item=>get(item.date))" not in h:raise SystemExit("renderMonth não encontrado.")

nav_old = "const adminNav=$('adminNav');if(adminNav)adminNav.style.display=profile.is_admin?'flex':'none';"
nav_new = "const adminNav=$('adminNav');if(adminNav){adminNav.style.display=profile.is_admin?'flex':'none';adminNav.parentElement?.classList.toggle('has-admin',profile.is_admin===true);}"
if nav_old in h: h = h.replace(nav_old, nav_new, 1)

# Add administrator-only photo removal action to each member card.
remove_old = """const remove=!admin&&!self?'<button type="button" class="admin-danger" data-admin-remove="'+m.member_id+'">Remover</button>':'';
  return open+edit+remove+'</div></article>';"""
remove_new = """const recover=m.can_recover&&!self?'<button type="button" class="admin-secondary" data-admin-recover="'+m.member_id+'">Recuperar acesso</button>':'';
  const removeAvatar=!admin&&!self&&m.avatar_url?'<button type="button" class="admin-secondary" data-admin-remove-avatar="'+m.member_id+'">Remover foto</button>':'';
  const remove=!admin&&!self?'<button type="button" class="admin-danger" data-admin-remove="'+m.member_id+'">Remover</button>':'';
  return open+edit+recover+removeAvatar+remove+'</div></article>';"""
if remove_old in h:h=h.replace(remove_old,remove_new,1)
elif "data-admin-remove-avatar" not in h:raise SystemExit("Ações dos membros não encontradas.")
if "data-admin-remove-avatar" in h and "data-admin-recover" not in h:
    h=h.replace("const removeAvatar=", """const recover=m.can_recover&&!self?'<button type="button" class="admin-secondary" data-admin-recover="'+m.member_id+'">Recuperar acesso</button>':'';\n  const removeAvatar=""", 1)
    h=h.replace("return open+edit+removeAvatar+remove", "return open+edit+recover+removeAvatar+remove", 1)
recover_handler = """host.querySelectorAll('[data-admin-recover]').forEach(btn=>btn.addEventListener('click',async()=>{
  const member=members.find(m=>m.member_id===btn.dataset.adminRecover);if(!member||!member.can_recover)return;
  const email=prompt('Peça ao próprio participante para digitar aqui o e-mail pessoal que deseja vincular à conta. Não digite o e-mail do administrador:');if(email===null)return;
  const normalizedEmail=email.trim().toLowerCase();
  if(!/^[^\\s@]+@[^\\s@]+\\.[^\\s@]+$/.test(normalizedEmail)){showAdminMessage('Digite um endereço de e-mail válido.','error');return;}
  if(!confirm('O participante confirmou que este é o e-mail pessoal dele? O link de confirmação será enviado para '+normalizedEmail+'. Não use o e-mail do administrador. O perfil, as leituras e as medalhas serão preservados.'))return;
  btn.disabled=true;btn.textContent='Enviando…';
  try{await callAdmin('recover',{member_id:member.member_id,email:normalizedEmail});showAdminMessage('Enviamos a confirmação para '+normalizedEmail+'. Peça ao participante para abrir a mensagem e concluir a recuperação.');}
  catch(error){showAdminMessage(error.message,'error');}
  finally{await renderAdminMembers();}
 }));
 """
handler = """host.querySelectorAll('[data-admin-remove]').forEach(btn=>btn.addEventListener('click',async()=>{"""
photo_handler = """host.querySelectorAll('[data-admin-remove-avatar]').forEach(btn=>btn.addEventListener('click',async()=>{
  const member=members.find(m=>m.member_id===btn.dataset.adminRemoveAvatar);if(!member)return;
  if(!confirm('Remover somente a foto de '+member.full_name+'? O acesso e as leituras serão preservados.'))return;
  btn.disabled=true;
  try{await callAdmin('remove_avatar',{member_id:member.member_id});}
  catch(error){showAdminMessage(error.message,'error');btn.disabled=false;return;}
  showAdminMessage('Foto de '+member.full_name+' removida. O progresso foi preservado.');await renderAdminMembers();await renderCommunity();
 }));
 """
if handler in h and "data-admin-remove-avatar" in h and photo_handler not in h:
    h=h.replace(handler,recover_handler+photo_handler+handler,1)
elif handler in h and "data-admin-recover" not in h:
    h=h.replace(handler,recover_handler+handler,1)

# Add a persistent plan editor to the administrator page.
if 'id="adminPlanSave"' not in h:
    anchor='<div class="admin-members-head"><h3>Membros cadastrados</h3>'
    editor="""<div class="admin-invite-card admin-plan-editor" id="adminPlanEditor">
 <h3>Corrigir plano de leitura</h3>
 <p>Escolha um dia e ajuste as referências do Novo e do Antigo Testamento. A correção será aplicada para todos os membros. Você pode restaurar o plano original a qualquer momento.</p>
 <div class="admin-field"><label for="adminPlanDate">Dia do plano</label><input id="adminPlanDate" type="date" min="2027-01-01" max="2027-12-31" value="2027-01-01"></div>
 <div class="admin-field"><label for="adminPlanNt">Novo Testamento</label><input id="adminPlanNt" maxlength="120" placeholder="Ex.: Mateus 1"></div>
 <div class="admin-field"><label for="adminPlanOt">Antigo Testamento</label><input id="adminPlanOt" maxlength="120" placeholder="Ex.: Gênesis 1-3"></div>
 <div class="profile-avatar-actions"><button class="admin-primary" id="adminPlanSave" type="button">Salvar correção</button><button class="admin-secondary" id="adminPlanReset" type="button">Restaurar original</button></div>
 <div class="admin-message" id="adminPlanMessage" role="status" aria-live="polite"></div>
</div>
<div class="admin-members-head"><h3>Membros cadastrados</h3>"""
    if anchor not in h:raise SystemExit("Cabeçalho de membros não encontrado.")
    h=h.replace(anchor,editor,1)
    admin_css=".admin-plan-editor{margin:18px 0 24px}.admin-plan-editor .admin-field{margin:12px 0}.admin-plan-editor .admin-field input{min-height:46px;font-size:14px}.admin-plan-editor .profile-avatar-actions{margin-top:12px}.admin-plan-editor .admin-message{font-size:13px}"
    h=h.replace("</style>",admin_css+"\\n</style>",1)

# Wire the admin editor to the RLS-protected overrides table.
if 'id="adminPlanSave"' in h and "const adminPlanEditorReady" not in h:
    script = """<script>
const adminPlanEditorReady = (() => {
 const date=document.getElementById('adminPlanDate'),nt=document.getElementById('adminPlanNt'),ot=document.getElementById('adminPlanOt'),save=document.getElementById('adminPlanSave'),reset=document.getElementById('adminPlanReset'),message=document.getElementById('adminPlanMessage');
 if(!date||!nt||!ot||!save||!reset||!message)return false;
 const say=(text,type='success')=>{message.textContent=text;message.className='admin-message show '+type;};
 const load=()=>{
  const base=DATA.find(item=>item.date===date.value);
  if(!base){nt.value='';ot.value='';reset.disabled=true;say('Escolha uma data válida de 2027.','error');return;}
  const effective=get(date.value)||base;nt.value=effective.nt||'';ot.value=effective.ot||'';
  reset.disabled=!readingOverrides[date.value];message.className='admin-message';message.textContent='';
 };
 date.addEventListener('change',load);
 save.addEventListener('click',async()=>{
  if(currentProfile?.is_admin!==true||!supabase)return;
  const base=DATA.find(item=>item.date===date.value),nextNt=nt.value.trim(),nextOt=ot.value.trim();
  if(!base){say('Escolha uma data válida de 2027.','error');return;}
  if(!nextNt||!nextOt||nextNt.length>120||nextOt.length>120){say('Preencha as duas referências (até 120 caracteres cada).','error');return;}
  save.disabled=true;save.textContent='Salvando…';
  try{
   const {error}=await supabase.from('reading_plan_overrides').upsert({reading_date:date.value,nt_reading:nextNt,ot_reading:nextOt,updated_by:currentUser.id},{onConflict:'reading_date'});
   if(error)throw error;
   readingOverrides[date.value]={nt:nextNt,ot:nextOt};
   if(selected===date.value)renderHome();renderMonth();reset.disabled=false;say('Correção salva e aplicada para todos os membros.');
  }catch(error){console.error('Falha ao corrigir o plano:',error);say(error?.message||'Não foi possível salvar a correção.','error');}
  finally{save.disabled=false;save.textContent='Salvar correção';}
 });
 reset.addEventListener('click',async()=>{
  if(currentProfile?.is_admin!==true||!supabase)return;
  if(!readingOverrides[date.value]){load();return;}
  if(!confirm('Restaurar as referências originais deste dia para todos os membros?'))return;
  reset.disabled=true;
  try{
   const {error}=await supabase.from('reading_plan_overrides').delete().eq('reading_date',date.value);
   if(error)throw error;
   delete readingOverrides[date.value];load();if(selected===date.value)renderHome();renderMonth();say('Plano original restaurado para este dia.');
  }catch(error){say(error?.message||'Não foi possível restaurar o dia.','error');reset.disabled=false;}
 });
 load();return true;
})();
</script>"""
    h=h.replace("</body>",script+"\n</body>",1)

for token in ["reading_plan_overrides","data-admin-remove-avatar","data-admin-recover","adminPlanSave","accessibilityVoice","Configurações de acessibilidade","naturalScore"]:
    if token not in h:raise SystemExit("Validação de integração falhou: "+token)
p.write_text(h,encoding="utf-8")
print("Ajustes mobile, configurações de acessibilidade, voz e administração integrados.")



# Final visual refinements: remove duplicate caption, strengthen title, make logo a home control, and use full desktop width.
h = p.read_text(encoding="utf-8")

brand_old = '<div class="brand"><img class="brand-logo" src="assets/coram-deo-logo.webp" alt="Coram Deo — Comunidade Cristã"><span class="brand-caption">PLANO DE LEITURA · 2027</span></div>'
brand_new = '<div class="brand"><button class="brand-home" id="brandHomeButton" type="button" aria-label="Voltar ao início" title="Voltar ao início"><img class="brand-logo" src="assets/coram-deo-logo.webp" alt="Coram Deo — Comunidade Cristã"></button></div>'
if brand_old in h:
    h = h.replace(brand_old, brand_new, 1)
elif 'id="brandHomeButton"' not in h:
    raise SystemExit("Não encontrei a marca superior para substituir.")

brand_css = """
/* coram-brand-home-final */
.app{width:100%!important;max-width:none!important;margin:0!important}
.content{width:100%!important;max-width:none!important;margin:0!important;padding:clamp(32px,3.2vw,58px) clamp(26px,4vw,72px) 78px!important}
.brand-home{display:block;width:auto;max-width:100%;margin:0;padding:0;border:0;background:transparent;line-height:0;text-align:left;cursor:pointer;appearance:none;-webkit-appearance:none}
.brand-home .brand-logo{display:block;width:178px;max-width:100%;height:auto;object-fit:contain;mix-blend-mode:multiply}
.brand-home:hover{filter:brightness(1.04);transform:translateY(-1px)}
.brand-home:focus-visible{outline:3px solid #b98a56;outline-offset:5px;border-radius:7px}
.sidebar-intro h1{font-size:37px!important;line-height:1.06!important;letter-spacing:-.055em!important}
.sidebar-intro h1 em{font-size:1.06em!important;color:var(--wine)!important}
@media(min-width:701px){
 .app{grid-template-columns:280px minmax(0,1fr)!important}
 .top{padding:36px 24px 28px!important}
 .sidebar-intro{margin-top:48px!important}
 .top .sidebar-intro h1{font-size:37px!important}
 .content{padding-left:clamp(32px,4vw,72px)!important;padding-right:clamp(32px,4vw,72px)!important}
}
@media(max-width:900px) and (min-width:701px){
 .app{grid-template-columns:230px minmax(0,1fr)!important}
 .top{padding:28px 18px 24px!important}
 .brand-home .brand-logo{width:158px}
 .sidebar-intro{margin-top:38px!important}
 .sidebar-intro h1{font-size:35px!important}
 .content{padding:34px 28px 65px!important}
}
@media(max-width:700px){
 .app{width:100%!important;max-width:none!important;margin:0!important}
 .content{width:100%!important;max-width:none!important;padding:25px 17px 35px!important}
 .top{padding:20px 20px 24px!important}
 .brand{display:flex!important;flex-direction:row!important;align-items:center!important;gap:0!important}
 .brand-home{width:min(122px,38vw)!important;flex:0 0 auto!important}
 .brand-home .brand-logo{width:100%!important;max-width:none!important;max-height:none!important}
 .sidebar-intro{margin-top:23px!important}
 .sidebar-intro h1{font-size:38px!important;line-height:1.04!important;letter-spacing:-.055em!important}
 .sidebar-intro .eyebrow{font-size:10px!important;margin-bottom:9px!important}
 .sidebar-intro p{font-size:13px!important;line-height:1.55!important}
}
@media(max-width:380px){
 .brand-home{width:min(112px,36vw)!important}
 .sidebar-intro h1{font-size:36px!important}
}
"""
if "coram-brand-home-final" not in h:
    if "</style>" not in h:
        raise SystemExit("Não encontrei o fechamento do CSS para os ajustes visuais.")
    h = h.replace("</style>", brand_css + "\n</style>", 1)

brand_script = """
<script>
(()=>{
 const logoHome=document.getElementById('brandHomeButton');
 if(!logoHome||logoHome.dataset.homeBound==='true')return;
 logoHome.dataset.homeBound='true';
 logoHome.addEventListener('click',()=>{
  if(typeof tab==='function'){tab('home');return;}
  document.querySelectorAll('section').forEach(section=>section.classList.toggle('hidden',section.id!=='home'));
  document.querySelectorAll('.nav button').forEach(button=>button.classList.toggle('active',button.dataset.tab==='home'));
 });
})();
</script>
"""
if 'brandHomeButton' in h and 'brandHomeButton.dataset.homeBound' not in h:
    h = h.replace("</body>", brand_script + "\n</body>", 1)

for token in ['id="brandHomeButton"', "coram-brand-home-final", "max-width:none!important", "Plano Bíblico"]:
    if token not in h:
        raise SystemExit("Validação do ajuste visual falhou: " + token)

p.write_text(h, encoding="utf-8")
print("Cabeçalho, logo clicável e largura desktop ajustados.")


# Normalize escaped newlines accidentally present in the generated stylesheet.
h = p.read_text(encoding="utf-8")
style_start = h.find("<style>")
style_end = h.find("</style>", style_start)
if style_start < 0 or style_end < 0:
    raise SystemExit("Não encontrei o bloco de estilos para corrigir as quebras de linha.")
css = h[style_start + len("<style>"):style_end]
css = css.replace("\\n", "\n")
h = h[:style_start + len("<style>")] + css + h[style_end:]
if "/* coram-brand-home-final */\n.app{width:100%!important;max-width:none!important;margin:0!important}" not in h:
    raise SystemExit("A regra de largura total não foi recuperada após normalizar o CSS.")
p.write_text(h, encoding="utf-8")
print("CSS final normalizado e layout full-width confirmado.")

# Personalized toast when a member unlocks a new medal.
h = p.read_text(encoding="utf-8")
medal_toast_script = r"""
<script>
(()=>{
 if(window.__coramMedalToastInstalled)return;
 window.__coramMedalToastInstalled=true;
 const css=document.createElement('style');
 css.textContent=`
 #coramMedalToast{position:fixed;z-index:10050;left:50%;bottom:calc(24px + env(safe-area-inset-bottom));transform:translate(-50%,18px);width:min(440px,calc(100vw - 28px));padding:14px 17px;border:1px solid #e5cfaa;border-radius:16px;background:#fffdf8;color:#54252d;box-shadow:0 14px 38px #2914112b;display:flex;align-items:center;gap:12px;opacity:0;pointer-events:none;transition:opacity .22s ease,transform .22s ease;font:500 13px/1.45 system-ui,sans-serif}
 #coramMedalToast.show{opacity:1;transform:translate(-50%,0)}
 #coramMedalToast .medal-toast-icon{font-size:28px;line-height:1}
 #coramMedalToast strong{display:block;font-weight:850;font-size:14px;margin-bottom:2px}
 @media(prefers-reduced-motion:reduce){#coramMedalToast{transition:none}}
 `;
 document.head.appendChild(css);
 const toast=document.createElement('div');
 toast.id='coramMedalToast';toast.setAttribute('role','status');toast.setAttribute('aria-live','polite');
 document.body.appendChild(toast);
 let hideTimer=null;
 function congratulate(badge){
  const name=(typeof currentProfile!=='undefined'&&currentProfile?.full_name)||'Parabéns';
  toast.innerHTML='<span class="medal-toast-icon">'+String(badge.icon||'🏅')+'</span><span><strong>'+name.replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]))+', parabéns!</strong>Você conquistou a medalha '+String(badge.name||'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]))+'!</span>';
  toast.classList.add('show');
  if(hideTimer)clearTimeout(hideTimer);
  hideTimer=setTimeout(()=>toast.classList.remove('show'),5200);
 }
 function install(){
  if(typeof window.toggle!=='function'||typeof earnedBadgeCodes==='undefined'||typeof BADGES==='undefined')return false;
  if(window.toggle.__coramMedalWrapped)return true;
  const original=window.toggle;
  const wrapped=async function(...args){
   const before=new Set(Array.isArray(earnedBadgeCodes)?earnedBadgeCodes:[]);
   const result=await original.apply(this,args);
   const unlocked=BADGES.find(b=>!before.has(b.code)&&Array.isArray(earnedBadgeCodes)&&earnedBadgeCodes.includes(b.code));
   if(unlocked)congratulate(unlocked);
   return result;
  };
  wrapped.__coramMedalWrapped=true;
  window.toggle=wrapped;
  return true;
 }
 if(!install()){
  let attempts=0;
  const retry=setInterval(()=>{attempts++;if(install()||attempts>=40)clearInterval(retry);},250);
 }
})();
</script>
"""
if 'coramMedalToastInstalled' not in h:
    h = h.replace("</body>", medal_toast_script + "\n</body>", 1)
if 'coramMedalToastInstalled' not in h or 'window.toggle.__coramMedalWrapped' not in h:
    raise SystemExit("Validação da notificação de medalha falhou.")
p.write_text(h, encoding="utf-8")
print("Notificação personalizada de medalhas integrada.")

