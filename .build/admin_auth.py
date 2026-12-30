from pathlib import Path
import re, sys
p = Path(sys.argv[1])
h = p.read_text(encoding='utf-8')

# Full name + e-mail + password access.
start = h.find('<div class="auth-gate" id="authGate"')
end_marker = '<script src="supabase-config.js"></script>'
end = h.find(end_marker, start)
if start < 0 or end < 0:
    raise SystemExit('Não encontrei o bloco de autenticação.')
auth = """<div class="auth-gate" id="authGate" role="dialog" aria-modal="true" aria-labelledby="authTitle">
  <div class="auth-panel">
    <div class="auth-brand"><img src="assets/coram-deo-logo.webp" alt=""><span>CORAM DEO CHURCH<br>PLANO DE LEITURA · 2027</span></div>
    <h2 id="authTitle">Entre na sua conta.</h2>
    <p id="authSubtitle">Acesse suas leituras, medalhas e progresso.</p>
    <form id="authForm">
      <div id="authNameWrap" style="display:none"><label for="authName">Nome completo</label><input id="authName" type="text" autocomplete="name" maxlength="70" placeholder="Como deseja aparecer na comunidade"></div>
      <label for="authEmail">E-mail</label><input id="authEmail" type="email" autocomplete="email" required maxlength="254" placeholder="voce@email.com">
      <label for="authPassword">Senha</label><input id="authPassword" type="password" autocomplete="current-password" minlength="8" required placeholder="Pelo menos 8 caracteres">
      <button class="auth-action" id="authSubmit" type="submit">Entrar</button>
    </form>
    <button class="auth-switch" id="authSwitch" type="button">Ainda não tenho uma conta · Criar cadastro</button>
    <button class="auth-forgot" id="authForgot" type="button">Esqueci minha senha</button>
    <div class="auth-message" id="authMessage" role="status" aria-live="polite"></div>
    <div class="install-note">Crie sua conta com nome, e-mail e senha. Seu progresso fica vinculado à sua conta e acompanha você em outros aparelhos.</div>
  </div>
</div>

"""
h = h[:start] + auth + h[end:]

# Align history labels/references in a consistent two-column layout.
css = """
.history-item{grid-template-columns:32px minmax(0,1fr);align-items:center}
.history-item>div:last-child{min-width:0}
.history-passage{grid-template-columns:112px minmax(0,1fr);gap:12px;align-items:center}
.history-passage-label{white-space:nowrap;letter-spacing:.045em;line-height:1.25}
.history-passage .scripture-link{display:inline-flex;align-items:center;min-height:20px;line-height:1.35}
@media(max-width:600px){.history-passage{grid-template-columns:100px minmax(0,1fr);gap:8px}.history-passage-label{font-size:8px}}
@media(max-width:360px){.history-passage{grid-template-columns:1fr;gap:2px}.history-passage-label{font-size:8px}}
.auth-forgot{display:block;width:100%;margin:2px 0 0;border:0;background:transparent;color:#8b7777;font-size:10px;font-weight:700;padding:7px;cursor:pointer}
.admin-content{max-width:100%}
.admin-intro{margin-bottom:18px}
.admin-intro h3{font:500 22px Georgia,serif;color:var(--wine-dark);margin:0 0 6px}
.admin-intro p{font-size:12px;color:var(--muted);line-height:1.5;margin:0}
.admin-invite-card{background:#fff;border:1px solid var(--line);border-radius:16px;padding:18px;margin-bottom:20px}
.admin-invite-card h3{font:500 20px Georgia,serif;margin:0 0 6px;color:var(--wine-dark)}
.admin-invite-card>p{font-size:11px;color:var(--muted);line-height:1.5;margin:0 0 14px}
.admin-invite-form{display:grid;grid-template-columns:1fr 1fr auto;gap:10px;align-items:end}
.admin-field label{display:block;font-size:10px;color:#725f5d;font-weight:800;margin:0 0 5px}
.admin-field input{width:100%;min-width:0;padding:11px 12px;border:1px solid var(--line);border-radius:9px;background:#fffdfa;font:inherit;font-size:12px;color:var(--ink)}
.admin-primary,.admin-secondary,.admin-danger{border:0;border-radius:9px;padding:11px 13px;font-size:10px;font-weight:850;cursor:pointer;white-space:nowrap}
.admin-primary{background:var(--wine);color:white}
.admin-secondary{background:#f5eee8;color:var(--wine)}
.admin-danger{background:#fff0ef;color:#a33d38}
.admin-message{display:none;margin-top:12px;padding:10px 12px;border-radius:9px;font-size:11px;line-height:1.5}
.admin-message.show{display:block}.admin-message.error{background:#fff0ef;color:#9a302d}.admin-message.success{background:#edf5ee;color:#315d3b}
.admin-members-head{display:flex;align-items:center;justify-content:space-between;gap:12px;margin:0 0 10px}
.admin-members-head h3{font:500 22px Georgia,serif;color:var(--wine-dark);margin:0}
.admin-members-head span{font-size:10px;color:var(--muted)}
.admin-member-list{display:grid;gap:9px}
.admin-member{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:12px;align-items:center;padding:14px;border:1px solid var(--line);border-radius:13px;background:#fff}
.admin-member strong{display:block;color:#49383a;font-size:12px;overflow-wrap:anywhere}
.admin-member p{font-size:11px;color:var(--muted);margin:4px 0;overflow-wrap:anywhere}
.admin-member small{font-size:10px;color:#9a8882}
.admin-member-actions{display:flex;gap:6px;flex-wrap:wrap;justify-content:flex-end}
.admin-empty{padding:16px;text-align:center;border:1px dashed var(--line);border-radius:12px;color:var(--muted);font-size:12px}
@media(max-width:760px){.admin-invite-form{grid-template-columns:1fr 1fr}.admin-invite-form .admin-primary{grid-column:1/-1}}
@media(max-width:480px){.admin-invite-form{grid-template-columns:1fr}.admin-invite-form .admin-primary{grid-column:auto}.admin-member{grid-template-columns:1fr}.admin-member-actions{justify-content:flex-start}}
"""
if '</style>' not in h:
    raise SystemExit('Não encontrei o fechamento do CSS.')
h = h.replace('</style>', css + '\n</style>', 1)

nav_anchor = '<button data-tab="profile"><span class="nav-icon"><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="8" r="4"/><path d="M4 21a8 8 0 0 1 16 0"/></svg></span><span class="nav-text">Meu perfil</span></button>'
admin_nav = nav_anchor + '\n<button data-tab="admin" id="adminNav" style="display:none"><span class="nav-icon"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3 4 7v5c0 5 3.5 8 8 9 4.5-1 8-4 8-9V7z"/><path d="m9 12 2 2 4-4"/></svg></span><span class="nav-text">Administração</span></button>'
if nav_anchor not in h:
    raise SystemExit('Não encontrei o botão Meu perfil.')
h = h.replace(nav_anchor, admin_nav, 1)

admin_section = """
<section id="admin" class="content hidden admin-content">
  <div class="page-heading compact"><div><span class="page-kicker">ACESSO RESTRITO</span><h2>Painel <em>administrativo.</em></h2><p>Gerencie os participantes do Plano Bíblico Coram Deo.</p></div></div>
  <div class="admin-intro"><h3>Gestão da comunidade</h3><p>Convide pessoas por e-mail, ajuste nomes e remova contas quando necessário. As alterações são protegidas no banco de dados.</p></div>
  <div class="admin-invite-card">
    <h3>Adicionar membro</h3><p>Envie um convite por e-mail. A pessoa receberá um link para confirmar o endereço e criar a própria senha.</p>
    <form class="admin-invite-form" id="adminInviteForm">
      <div class="admin-field"><label for="inviteName">Nome do membro</label><input id="inviteName" maxlength="70" required placeholder="Nome completo"></div>
      <div class="admin-field"><label for="inviteEmail">E-mail</label><input id="inviteEmail" type="email" maxlength="254" required placeholder="membro@email.com"></div>
      <button class="admin-primary" id="adminInviteSubmit" type="submit">Enviar convite</button>
    </form>
    <div class="admin-message" id="adminMessage" role="status" aria-live="polite"></div>
  </div>
  <div class="admin-members-head"><h3>Membros cadastrados</h3><span id="adminMemberCount">0 membros</span></div>
  <div class="admin-member-list" id="adminMemberList"><div class="admin-empty">Carregando membros…</div></div>
</section>
"""
if '</main>' not in h:
    raise SystemExit('Não encontrei o fechamento do conteúdo.')
h = h.replace('</main>', admin_section + '\n</main>', 1)

h = h.replace('Seu progresso fica salvo neste aparelho. Se limpar os dados do navegador ou trocar de aparelho, será necessário criar um novo perfil.', 'Seu progresso fica salvo na sua conta e sincronizado nos aparelhos em que você entrar.')
h = h.replace("currentUser?'Perfil conectado neste aparelho':'Perfil não conectado'", "currentUser?(currentUser.email||'Conta conectada')+(currentProfile?.is_admin?' · Administrador':''):'Perfil não conectado'")
h = h.replace('Ao sair, este perfil anônimo não poderá ser recuperado. Deseja continuar?', 'Deseja sair da sua conta neste aparelho?')

new_tab = "function tab(t){if(t==='admin'&&currentProfile?.is_admin!==true)return;document.querySelectorAll('section').forEach(x=>x.classList.toggle('hidden',x.id!==t));document.querySelectorAll('.nav button').forEach(x=>x.classList.toggle('active',x.dataset.tab===t));if(t==='plan')renderMonth();if(t==='profile')renderStats();if(t==='community')renderCommunity();if(t==='admin')renderAdminMembers();}"
h, n = re.subn(r'function tab\(t\)\s*\{[^\n]*\}', new_tab, h, count=1)
if n != 1:
    raise SystemExit('Não consegui substituir tab().')

new_mode = "function setAuthMode(mode='login'){authMode=mode;hideAuthMessage();const creating=mode==='signup';$('authTitle').textContent=creating?'Crie sua conta.':'Entre na sua conta.';$('authSubtitle').textContent=creating?'Informe seu nome, e-mail e crie uma senha para participar da comunidade.':'Acesse seu progresso, suas leituras concluídas e suas medalhas.';$('authNameWrap').style.display=creating?'block':'none';$('authName').required=creating;$('authSubmit').textContent=creating?'Criar minha conta':'Entrar';$('authSwitch').textContent=creating?'Já tenho uma conta · Fazer login':'Ainda não tenho uma conta · Criar cadastro';$('authPassword').autocomplete=creating?'new-password':'current-password';$('authPassword').placeholder=creating?'Crie uma senha com pelo menos 8 caracteres':'Digite sua senha';$('authForgot').style.display=creating?'none':'block';}"
h, n = re.subn(r'function setAuthMode\(\)\s*\{[^\n]*\}', new_mode, h, count=1)
if n != 1:
    raise SystemExit('Não consegui substituir setAuthMode().')

new_load = """async function loadAccount(user){
 currentUser=user;
 const {data:profile,error:profileError}=await supabase.from('profiles').select('id,full_name,created_at,is_admin').eq('id',user.id).maybeSingle();
 if(profileError){showAuthGate('Não foi possível carregar seu perfil: '+profileError.message,'error');return;}
 if(!profile){showAuthGate('Sua conta existe, mas o perfil não foi criado pelo banco. Entre em contato com o administrador.','error');return;}
 currentProfile=profile;
 const {data:rows,error}=await supabase.from('reading_completions').select('reading_date').eq('user_id',user.id).order('reading_date');
 if(error){showAuthGate('Não foi possível carregar seu progresso: '+error.message,'error');return;}
 done=(rows||[]).map(r=>r.reading_date);await refreshOwnBadges();
 $('name').value=currentProfile.full_name||'';
 $('accountEmail').textContent=(currentUser.email||'')+(currentProfile.is_admin?' · Administrador':'');
 const adminNav=$('adminNav');if(adminNav)adminNav.style.display=currentProfile.is_admin?'flex':'none';
 hideAuthGate();renderHome();renderMonth();renderStats();await renderCommunity();
 if(currentProfile.is_admin)await renderAdminMembers();
}
"""
h, n = re.subn(r'async function loadAccount\(user\)\s*\{.*?(?=async function authSubmit\()', new_load, h, count=1, flags=re.S)
if n != 1:
    raise SystemExit('Não consegui substituir loadAccount().')

new_auth = r"""async function authSubmit(e){
 e.preventDefault();if(busy)return;
 if(!supabase){showAuthMessage('O serviço de acesso ainda não está pronto. Atualize a página e tente novamente.','error');return;}
 const email=$('authEmail').value.trim().toLowerCase(),password=$('authPassword').value,fullName=$('authName').value.trim();
 if(authMode==='signup'&&(fullName.length<2||fullName.length>70)){showAuthMessage('Informe seu nome completo (2 a 70 caracteres).','error');return;}
 if(password.length<8){showAuthMessage('A senha precisa ter pelo menos 8 caracteres.','error');return;}
 busy=true;$('authSubmit').disabled=true;$('authSubmit').textContent=authMode==='signup'?'Criando conta…':'Entrando…';hideAuthMessage();
 try{
  if(authMode==='signup'){
   const {data,error}=await supabase.auth.signUp({email,password,options:{data:{full_name:fullName},emailRedirectTo:window.location.origin+window.location.pathname}});
   if(error)throw error;
   if(data.session&&data.user)await loadAccount(data.user);
   else{setAuthMode('login');showAuthMessage('Cadastro iniciado! Enviamos um link de confirmação para '+email+'. Confirme o e-mail e depois entre com sua senha. Verifique também a pasta de spam.','success');}
  }else{
   const {data,error}=await supabase.auth.signInWithPassword({email,password});
   if(error)throw error;
   if(data.user)await loadAccount(data.user);
  }
 }catch(err){
  const message=err?.message||'Não foi possível concluir. Confira os dados e tente novamente.';
  if(/email not confirmed/i.test(message))showAuthMessage('Seu e-mail ainda não foi confirmado. Abra a mensagem enviada e clique no link de confirmação.','error');
  else if(/invalid login credentials/i.test(message))showAuthMessage('E-mail ou senha incorretos. Confira os dados ou use “Esqueci minha senha”.','error');
  else showAuthMessage(message,'error');
 }finally{$('authSubmit').disabled=false;$('authSubmit').textContent=authMode==='signup'?'Criar minha conta':'Entrar';busy=false;}
}

async function requestPasswordReset(){
 const email=$('authEmail').value.trim().toLowerCase();
 if(!email){showAuthMessage('Digite seu e-mail no campo acima para receber o link de redefinição.','error');return;}
 const {error}=await supabase.auth.resetPasswordForEmail(email,{redirectTo:window.location.origin+window.location.pathname});
 if(error)showAuthMessage(error.message,'error');
 else showAuthMessage('Se houver uma conta cadastrada com esse endereço, você receberá um link para redefinir a senha.','success');
}

function showAdminMessage(message,type='success'){$('adminMessage').textContent=message;$('adminMessage').className='admin-message show '+type;}
async function renderAdminMembers(){
 if(currentProfile?.is_admin!==true)return;
 const host=$('adminMemberList');if(!host)return;
 host.innerHTML='<div class="admin-empty">Carregando membros…</div>';
 const {data,error}=await supabase.rpc('admin_list_members');
 if(error){host.innerHTML='<div class="admin-empty">Não foi possível carregar os membros: '+escapeHTML(error.message)+'</div>';return;}
 const members=data||[];$('adminMemberCount').textContent=members.length+' '+(members.length===1?'membro':'membros');
 if(!members.length){host.innerHTML='<div class="admin-empty">Nenhum membro cadastrado ainda.</div>';return;}
 host.innerHTML=members.map(m=>{
  const self=m.member_id===currentUser.id,admin=m.is_admin===true,days=Number(m.completed_days||0);
  const joined=m.created_at?new Date(m.created_at).toLocaleDateString('pt-BR'):'—';
  const open='<article class="admin-member"><div><strong>'+escapeHTML(m.full_name||'Membro')+'</strong><p>'+escapeHTML(m.email||'E-mail não disponível')+'</p><small>'+days+' '+(days===1?'dia concluído':'dias concluídos')+' · cadastro em '+joined+(admin?' · Administrador':'')+(self?' · Você':'')+'</small></div><div class="admin-member-actions">';
  const edit='<button type="button" class="admin-secondary" data-admin-edit="'+m.member_id+'" '+(admin&&!self?'disabled':'')+'>Editar nome</button>';
  const remove=!admin&&!self?'<button type="button" class="admin-danger" data-admin-remove="'+m.member_id+'">Remover</button>':'';
  return open+edit+remove+'</div></article>';
 }).join('');
 host.querySelectorAll('[data-admin-edit]').forEach(btn=>btn.addEventListener('click',async()=>{
  const member=members.find(m=>m.member_id===btn.dataset.adminEdit);if(!member)return;
  const next=prompt('Novo nome do membro:',member.full_name||'');if(next===null)return;
  const name=next.trim();if(name.length<2||name.length>70){showAdminMessage('O nome precisa ter entre 2 e 70 caracteres.','error');return;}
  const {error}=await supabase.rpc('admin_update_member_name',{target_user_id:member.member_id,new_full_name:name});
  if(error){showAdminMessage(error.message,'error');return;}
  showAdminMessage('Nome atualizado com sucesso.');await renderAdminMembers();await renderCommunity();
 }));
 host.querySelectorAll('[data-admin-remove]').forEach(btn=>btn.addEventListener('click',async()=>{
  const member=members.find(m=>m.member_id===btn.dataset.adminRemove);if(!member)return;
  if(!confirm('Remover '+member.full_name+' ('+member.email+')? O acesso, perfil, progresso e medalhas desta conta serão apagados. Esta ação não pode ser desfeita.'))return;
  const {data,error}=await supabase.rpc('admin_remove_member',{target_user_id:member.member_id});
  if(error){showAdminMessage(error.message,'error');return;}
  if(data!==true){showAdminMessage('O membro não foi encontrado.','error');return;}
  showAdminMessage('Membro removido. O perfil e o progresso também foram excluídos.');await renderAdminMembers();await renderCommunity();
 }));
}

async function inviteAdminMember(event){
 event.preventDefault();if(currentProfile?.is_admin!==true)return;
 const full_name=$('inviteName').value.trim(),email=$('inviteEmail').value.trim().toLowerCase();
 if(full_name.length<2||full_name.length>70){showAdminMessage('Informe um nome entre 2 e 70 caracteres.','error');return;}
 const btn=$('adminInviteSubmit');btn.disabled=true;btn.textContent='Enviando…';
 try{
  const {data,error}=await supabase.functions.invoke('admin-invite-member',{body:{full_name,email}});
  if(error){
   let detail=error.message;
   try{const body=await error.context.json();detail=body.error||detail;}catch{}
   throw new Error(detail);
  }
  if(data?.error)throw new Error(data.error);
  $('adminInviteForm').reset();showAdminMessage(data?.message||'Convite enviado por e-mail.');await renderAdminMembers();
 }catch(err){showAdminMessage(err?.message||'Não foi possível enviar o convite.','error');}
 finally{btn.disabled=false;btn.textContent='Enviar convite';}
}
"""
h, n = re.subn(r'async function authSubmit\(e\)\s*\{.*?(?=async function startApp\()', new_auth, h, count=1, flags=re.S)
if n != 1:
    raise SystemExit('Não consegui substituir authSubmit().')

new_start = r"""async function startApp(){
 try{
  DATA.forEach(item=>{const option=document.createElement('option');option.value=item.date;option.textContent=fmt(item.date);$('datepick').append(option);});
  $('datepick').value=selected;
  $('datepick').onchange=event=>{selected=event.target.value;selectedManually=true;month=monthForDate(selected);renderHome();renderMonth();};
  const refreshBrazilDay=()=>{
   const today=brazilTodayISO();if(today!==observedBrazilDate){observedBrazilDate=today;selectedManually=false;}
   if(!selectedManually){const next=planDateForToday();if(next!==selected){selected=next;month=monthForDate(selected);$('datepick').value=selected;renderHome();renderMonth();}}
  };
  refreshBrazilDay();
  if(!window.coramDayTicker){window.coramDayTicker=setInterval(refreshBrazilDay,60000);document.addEventListener('visibilitychange',()=>{if(!document.hidden)refreshBrazilDay();});}
  const homeProgress=$('homeProgress');
  if(homeProgress){const openHistory=()=>{tab('profile');setTimeout(()=>$('readinghistory')?.scrollIntoView({behavior:'smooth',block:'start'}),80);};homeProgress.addEventListener('click',openHistory);homeProgress.addEventListener('keydown',event=>{if(event.key==='Enter'||event.key===' '){event.preventDefault();openHistory();}});}
  document.querySelectorAll('.nav button').forEach(button=>button.onclick=()=>tab(button.dataset.tab));
  $('authForm').addEventListener('submit',authSubmit);
  $('authSwitch').addEventListener('click',()=>setAuthMode(authMode==='login'?'signup':'login'));
  $('authForgot').addEventListener('click',requestPasswordReset);
  $('adminInviteForm').addEventListener('submit',inviteAdminMember);
  $('saveprofile').onclick=async()=>{
   if(!currentUser)return;
   const name=$('name').value.trim();if(name.length<2||name.length>70){alert('Informe um nome entre 2 e 70 caracteres.');return;}
   const {data,error}=await supabase.from('profiles').update({full_name:name}).eq('id',currentUser.id).select('id,full_name,created_at,is_admin').single();
   if(error){alert('Não foi possível salvar seu perfil: '+error.message);return;}
   currentProfile=data;renderStats();await renderCommunity();
   $('saveprofile').textContent='Perfil salvo ✓';setTimeout(()=>$('saveprofile').textContent='Salvar meu perfil',1800);
  };
  $('logoutBtn').onclick=async()=>{if(!confirm('Deseja sair da sua conta neste aparelho?'))return;const {error}=await supabase.auth.signOut();if(error)alert('Não foi possível sair: '+error.message);};
  const config=window.CORAM_SUPABASE_CONFIG||{};
  if(!config.url||!config.anonKey)throw new Error('O serviço de acesso ainda não está configurado.');
  await window.CORAM_SUPABASE_SDK_READY;
  if(!window.coramSupabaseSDK?.createClient)throw new Error('A biblioteca de autenticação não foi carregada.');
  supabase=window.coramSupabaseSDK.createClient(config.url,config.anonKey,{auth:{persistSession:true,autoRefreshToken:true,detectSessionInUrl:true}});
  supabase.auth.onAuthStateChange(event=>{
   if(event==='SIGNED_OUT'){
    currentUser=null;currentProfile=null;done=[];earnedBadgeCodes=[];
    const adminNav=$('adminNav');if(adminNav)adminNav.style.display='none';
    document.querySelectorAll('section').forEach(section=>section.classList.toggle('hidden',section.id!=='home'));
    document.querySelectorAll('.nav button').forEach(button=>button.classList.toggle('active',button.dataset.tab==='home'));
    setAuthMode('login');showAuthGate();
   }
  });
  const {data,error}=await supabase.auth.getSession();if(error)throw error;
  if(data?.session?.user)await loadAccount(data.session.user);else{setAuthMode('login');showAuthGate();}
 }catch(error){
  console.error('Falha ao iniciar Plano Bíblico Coram Deo:',error);
  showAuthGate('Não foi possível iniciar o acesso. Atualize a página e tente novamente. Detalhe: '+(error?.message||'erro desconhecido'),'error');
 }
}
startApp();"""
h, n = re.subn(r'async function startApp\(\)\s*\{.*?\n\}\s*\nstartApp\(\);', new_start, h, count=1, flags=re.S)
if n != 1:
    raise SystemExit('Não consegui substituir startApp().')

p.write_text(h, encoding='utf-8')
print('Admin auth bundle generated.')
