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
      <div id="authEmailWrap"><label for="authEmail">E-mail</label><input id="authEmail" type="email" autocomplete="email" required maxlength="254" placeholder="voce@email.com"></div>
      <div id="authPasswordWrap"><label for="authPassword">Senha</label><input id="authPassword" type="password" autocomplete="current-password" minlength="8" required placeholder="Pelo menos 8 caracteres"></div>
      <button class="auth-action" id="authSubmit" type="submit">Entrar</button>
    </form>
    <button class="auth-switch" id="authSwitch" type="button">Ainda não tenho uma conta · Criar cadastro</button>
    <button class="auth-forgot" id="authForgot" type="button">Esqueci minha senha</button>
    <div class="auth-message" id="authMessage" role="status" aria-live="polite"></div>
    <div class="install-note">Seu progresso fica vinculado à sua conta. Se você já usou o aplicativo antes, transforme seu perfil antigo em uma conta para manter as leituras concluídas.</div>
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

new_mode = """function setAuthMode(mode='login'){
 authMode=mode;hideAuthMessage();
 const creating=mode==='signup',converting=mode==='convert',finishing=mode==='finish_password';
 const showName=creating||converting,showEmail=!finishing,showPassword=!converting;
 $('authTitle').textContent=creating?'Crie sua conta.':converting?'Transforme seu perfil em conta.':finishing?'Defina sua senha.':'Entre na sua conta.';
 $('authSubtitle').textContent=creating?'Informe seu nome, e-mail e crie uma senha para participar da comunidade.':converting?'Seu histórico atual será mantido. Informe um e-mail para vincular este perfil e confirme a mensagem que enviaremos.':finishing?'Seu e-mail foi confirmado. Crie uma senha para acessar este mesmo perfil em outros aparelhos.':'Acesse seu progresso, suas leituras concluídas e suas medalhas.';
 $('authNameWrap').style.display=showName?'block':'none';$('authName').required=showName;
 $('authEmailWrap').style.display=showEmail?'block':'none';$('authEmail').required=showEmail;
 $('authPasswordWrap').style.display=showPassword?'block':'none';$('authPassword').required=showPassword;
 $('authSubmit').textContent=creating?'Criar minha conta':converting?'Enviar confirmação':finishing?'Salvar senha':'Entrar';
 $('authSwitch').style.display=(mode==='login'||creating)?'block':'none';
 $('authSwitch').textContent=creating?'Já tenho uma conta · Fazer login':'Ainda não tenho uma conta · Criar cadastro';
 $('authForgot').style.display=mode==='login'?'block':'none';
 $('authPassword').autocomplete=creating||finishing?'new-password':'current-password';
 $('authPassword').placeholder=creating||finishing?'Crie uma senha com pelo menos 8 caracteres':'Digite sua senha';
}"""
h, n = re.subn(r'function setAuthMode\(\)\s*\{[^\n]*\}', new_mode, h, count=1)
if n != 1:
    raise SystemExit('Não consegui substituir setAuthMode().')

new_load = """async function loadAccount(user){
 currentUser=user;
 // Recovery must take precedence over anonymous-profile routing.
 if(window.coramPasswordRecoveryPending||user?.user_metadata?.coram_password_pending===true){
  $('authEmail').value=user.email||user.user_metadata?.coram_pending_email||'';
  setAuthMode('finish_password');showAuthGate();
  showAuthMessage('Defina uma nova senha para concluir a recuperação da conta.','success');
  return;
 }
 // A recovered anonymous identity may still carry is_anonymous=true after an admin email/password assignment.
 if(user?.is_anonymous===true&&!user?.email){
  const {data:oldProfile,error}=await supabase.from('profiles').select('full_name').eq('id',user.id).maybeSingle();
  if(error){showAuthGate('Não foi possível carregar seu perfil antigo. Atualize a página e tente novamente.','error');return;}
  $('authName').value=oldProfile?.full_name||user.user_metadata?.full_name||'';
  const pendingEmail=user.user_metadata?.coram_pending_email||user.new_email||'';
  $('authEmail').value=pendingEmail;
  setAuthMode('convert');showAuthGate();
  if(pendingEmail)showAuthMessage('A confirmação para '+pendingEmail+' ainda está pendente. Abra o e-mail enviado e confirme o endereço. Seu histórico continua neste perfil.','success');
  else showAuthMessage('Encontramos seu perfil antigo. Vincule um e-mail para manter seu progresso ao criar sua conta.','success');
  return;
 }
 const {data:profile,error:profileError}=await supabase.from('profiles').select('id,full_name,created_at,is_admin').eq('id',user.id).maybeSingle();
 if(profileError){showAuthGate('Não foi possível carregar seu perfil. Atualize a página e tente novamente.','error');return;}
 if(!profile){showAuthGate('Sua conta existe, mas o perfil não foi criado pelo banco. Entre em contato com o administrador.','error');return;}
 currentProfile=profile;
 const {data:rows,error}=await supabase.from('reading_completions').select('reading_date').eq('user_id',user.id).order('reading_date');
 if(error){showAuthGate('Não foi possível carregar seu progresso. Atualize a página e tente novamente.','error');return;}
 done=(rows||[]).map(r=>r.reading_date);await refreshOwnBadges();
 $('name').value=currentProfile.full_name||'';
 $('accountEmail').textContent=(currentUser.email||'')+(currentProfile.is_admin?' · Administrador':'');
 const logout=$('logoutBtn');if(logout)logout.style.display='block';
 const adminNav=$('adminNav');if(adminNav)adminNav.style.display=currentProfile.is_admin?'flex':'none';
 hideAuthGate();renderHome();renderMonth();renderStats();await renderCommunity();
 if(currentProfile.is_admin)await renderAdminMembers();
}
"""
h, n = re.subn(r'async function loadAccount\(user\)\s*\{.*?(?=async function authSubmit\()', new_load, h, count=1, flags=re.S)
if n != 1:
    raise SystemExit('Não consegui substituir loadAccount().')

new_auth = r"""
function translateAuthError(error){
 const raw=String(error?.message||error||'').trim();
 const code=String(error?.code||'').toLowerCase();
 const rules=[
  [/invalid login credentials|invalid credentials/i,'E-mail ou senha incorretos. Confira os dados e tente novamente.'],
  [/email not confirmed/i,'Seu e-mail ainda não foi confirmado. Abra a mensagem enviada e confirme o endereço.'],
  [/user already registered|email.*already.*registered|already exists/i,'Já existe uma conta cadastrada com esse e-mail.'],
  [/password should be at least|weak password|password.*too short/i,'A senha precisa ter pelo menos 8 caracteres e ser mais difícil de adivinhar.'],
  [/same password/i,'Escolha uma senha diferente da senha atual.'],
  [/rate limit|too many requests/i,'Muitas tentativas em pouco tempo. Aguarde alguns minutos e tente novamente.'],
  [/network|fetch failed|failed to fetch/i,'Não foi possível conectar ao serviço. Verifique sua internet e tente novamente.'],
  [/expired|otp.*expired|token.*expired/i,'Este link expirou ou já foi utilizado. Solicite um novo e-mail.'],
  [/invalid.*otp|otp.*invalid|token.*invalid/i,'Este link não é válido ou já foi utilizado. Solicite um novo e-mail.']
 ];
 for(const [pattern,message] of rules)if(pattern.test(raw))return message;
 if(code==='over_email_send_rate_limit')return 'Muitos e-mails foram solicitados em pouco tempo. Aguarde e tente novamente.';
 if(code==='weak_password')return 'A senha escolhida é muito fácil. Escolha outra com pelo menos 8 caracteres.';
 return 'Não foi possível concluir a solicitação. Confira os dados e tente novamente.';
}

async function authSubmit(e){
 e.preventDefault();if(busy)return;
 if(!supabase){showAuthMessage('O serviço de acesso ainda não está pronto. Atualize a página e tente novamente.','error');return;}
 const email=$('authEmail').value.trim().toLowerCase(),password=$('authPassword').value,fullName=$('authName').value.trim();
 if((authMode==='signup'||authMode==='convert')&&(fullName.length<2||fullName.length>70)){showAuthMessage('Informe seu nome completo (2 a 70 caracteres).','error');return;}
 if(authMode==='convert'&&!email){showAuthMessage('Informe um e-mail válido para vincular ao seu perfil.','error');return;}
 if((authMode==='signup'||authMode==='login'||authMode==='finish_password')&&password.length<8){showAuthMessage('A senha precisa ter pelo menos 8 caracteres.','error');return;}
 busy=true;$('authSubmit').disabled=true;
 $('authSubmit').textContent=authMode==='signup'?'Criando conta…':authMode==='convert'?'Enviando confirmação…':authMode==='finish_password'?'Salvando senha…':'Entrando…';
 hideAuthMessage();
 try{
  if(authMode==='convert'){
   const metadata={...(currentUser?.user_metadata||{}),full_name:fullName,coram_password_pending:true,coram_pending_email:email};
   const {data,error}=await supabase.auth.updateUser({email,data:metadata});
   if(error)throw error;
   currentUser=data.user||currentUser;
   if(currentUser?.is_anonymous===false){
    setAuthMode('finish_password');
    $('authEmail').value=currentUser.email||email;
    showAuthMessage('E-mail vinculado. Agora crie sua senha para concluir a conversão. Seu histórico foi preservado.','success');
   }else{
    $('authEmail').value=email;
    showAuthMessage('Enviamos uma confirmação para '+email+'. Abra o e-mail e confirme o endereço neste mesmo navegador. Seu histórico continuará salvo no perfil atual. Depois da confirmação, você poderá criar sua senha.','success');
   }
  }else if(authMode==='finish_password'){
   const metadata={...(currentUser?.user_metadata||{}),coram_password_pending:false,coram_pending_email:''};
   const {data,error}=await supabase.auth.updateUser({password,data:metadata});
   if(error)throw error;
   window.coramPasswordRecoveryPending=false;
   await loadAccount(data.user||currentUser);
  }else if(authMode==='signup'){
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
  if(/email_exists|already registered/i.test(message)&&authMode==='convert')showAuthMessage('Esse e-mail já pertence a outra conta. Seu perfil e suas leituras antigas continuam intactos neste navegador. Use outro e-mail para convertê-lo; não saia deste perfil antes de resolvermos a vinculação.','error');
  else if(/email not confirmed/i.test(message))showAuthMessage('Seu e-mail ainda não foi confirmado. Abra a mensagem enviada e clique no link de confirmação.','error');
  else if(/invalid login credentials/i.test(message))showAuthMessage('E-mail ou senha incorretos. Confira os dados ou use “Esqueci minha senha”.','error');
  else showAuthMessage(translateAuthError(err),'error');
 }finally{
  $('authSubmit').disabled=false;
  $('authSubmit').textContent=authMode==='signup'?'Criar minha conta':authMode==='convert'?'Enviar confirmação':authMode==='finish_password'?'Salvar senha':'Entrar';
  busy=false;
 }
}

async function requestPasswordReset(){
 const email=$('authEmail').value.trim().toLowerCase();
 if(!email){showAuthMessage('Digite seu e-mail no campo acima para receber o link de redefinição.','error');return;}
 const recoveryRedirect=new URL(window.location.pathname,window.location.origin);recoveryRedirect.searchParams.set('flow','recovery');
 const {error}=await supabase.auth.resetPasswordForEmail(email,{redirectTo:recoveryRedirect.toString()});
 if(error)showAuthMessage(translateAuthError(error),'error');
 else showAuthMessage('Se houver uma conta com esse e-mail, enviaremos uma mensagem com o link para criar uma nova senha. O acesso só será liberado depois que você salvar a nova senha.','success');
}

function showAdminMessage(message,type='success'){$('adminMessage').textContent=message;$('adminMessage').className='admin-message show '+type;}
async function callAdmin(action,payload={}){
 const {data,error}=await supabase.functions.invoke('admin-invite-member',{body:{action,...payload}});
 if(error){let detail=error.message;try{const body=await error.context.json();detail=body.error||detail;}catch{}throw new Error(detail);}
 if(data?.error)throw new Error(data.error);
 return data;
}
async function renderAdminMembers(){
 if(currentProfile?.is_admin!==true)return;
 const host=$('adminMemberList');if(!host)return;
 host.innerHTML='<div class="admin-empty">Carregando membros…</div>';
 let result;
 try{result=await callAdmin('list');}catch(error){host.innerHTML='<div class="admin-empty">Não foi possível carregar os membros. Atualize a página e tente novamente.</div>';return;}
 const members=result?.members||[];$('adminMemberCount').textContent=members.length+' '+(members.length===1?'membro':'membros');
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
  try{await callAdmin('rename',{member_id:member.member_id,full_name:name});}
  catch(error){showAdminMessage(translateAuthError(error),'error');return;}
  showAdminMessage('Nome atualizado com sucesso.');await renderAdminMembers();await renderCommunity();
 }));
 host.querySelectorAll('[data-admin-remove]').forEach(btn=>btn.addEventListener('click',async()=>{
  const member=members.find(m=>m.member_id===btn.dataset.adminRemove);if(!member)return;
  if(!confirm('Remover '+member.full_name+' ('+member.email+')? O acesso, perfil, progresso e medalhas desta conta serão apagados. Esta ação não pode ser desfeita.'))return;
  try{await callAdmin('remove',{member_id:member.member_id});}
  catch(error){showAdminMessage(error.message,'error');return;}
  showAdminMessage('Membro removido. O perfil e o progresso também foram excluídos.');await renderAdminMembers();await renderCommunity();
 }));
}

async function inviteAdminMember(event){
 event.preventDefault();if(currentProfile?.is_admin!==true)return;
 const full_name=$('inviteName').value.trim(),email=$('inviteEmail').value.trim().toLowerCase();
 if(full_name.length<2||full_name.length>70){showAdminMessage('Informe um nome entre 2 e 70 caracteres.','error');return;}
 const btn=$('adminInviteSubmit');btn.disabled=true;btn.textContent='Enviando…';
 try{
  const data=await callAdmin('invite',{full_name,email});
  $('adminInviteForm').reset();showAdminMessage(data?.message||'Convite enviado por e-mail.');await renderAdminMembers();
 }catch(err){showAdminMessage(translateAuthError(err),'error');}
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
  const authForm=$('authForm');
  authForm.addEventListener('submit',authSubmit);
  $('authSwitch').addEventListener('click',()=>setAuthMode(authMode==='login'?'signup':'login'));
  $('authForgot').addEventListener('click',requestPasswordReset);
  $('adminInviteForm').addEventListener('submit',inviteAdminMember);
  $('saveprofile').onclick=async()=>{
   if(!currentUser)return;
   const name=$('name').value.trim();if(name.length<2||name.length>70){alert('Informe um nome entre 2 e 70 caracteres.');return;}
   const {data,error}=await supabase.from('profiles').update({full_name:name}).eq('id',currentUser.id).select('id,full_name,created_at,is_admin').single();
   if(error){alert('Não foi possível salvar seu perfil. Verifique sua conexão e tente novamente.');return;}
   currentProfile=data;renderStats();await renderCommunity();
   $('saveprofile').textContent='Perfil salvo ✓';setTimeout(()=>$('saveprofile').textContent='Salvar meu perfil',1800);
  };
  
function closeLogoutDialog(){document.getElementById('coramLogoutDialog')?.remove();}
function showLogoutDialog(){
 closeLogoutDialog();
 const linked=!!currentUser?.email&&currentUser?.is_anonymous!==true;
 const dialog=document.createElement('div');
 dialog.id='coramLogoutDialog';
 dialog.className='coram-logout-backdrop';
 dialog.innerHTML=linked
  ? '<section class="coram-logout-card" role="dialog" aria-modal="true" aria-labelledby="coramLogoutTitle"><h3 id="coramLogoutTitle">Tem certeza que quer sair?</h3><p>Para voltar, toque em <strong>“Já tenho conta”</strong> e entre com seu e-mail e senha. Só o nome não funciona.</p><div class="coram-logout-actions"><button type="button" class="coram-logout-stay">Ficar no app</button><button type="button" class="coram-logout-confirm">Sair</button></div></section>'
  : '<section class="coram-logout-card" role="dialog" aria-modal="true" aria-labelledby="coramLogoutTitle"><h3 id="coramLogoutTitle">Tem certeza que quer sair?</h3><p>Você ainda não vinculou um e-mail. Se sair, digitar só o seu nome não vai trazer sua conta de volta.</p><div class="coram-logout-actions coram-logout-unlinked"><button type="button" class="coram-logout-link">Vincular meu e-mail</button><button type="button" class="coram-logout-stay">Ficar no app</button><button type="button" class="coram-logout-confirm">Sair mesmo assim</button></div></section>';
 document.body.appendChild(dialog);
 dialog.querySelector('.coram-logout-stay').addEventListener('click',closeLogoutDialog);
 dialog.addEventListener('click',event=>{if(event.target===dialog)closeLogoutDialog();});
 dialog.querySelector('.coram-logout-confirm').addEventListener('click',async()=>{
  const button=dialog.querySelector('.coram-logout-confirm');button.disabled=true;button.textContent='Saindo…';
  const {error}=await supabase.auth.signOut();
  if(error){closeLogoutDialog();alert(translateAuthError(error));}
 });
 const link=dialog.querySelector('.coram-logout-link');
 if(link)link.addEventListener('click',()=>{
  closeLogoutDialog();
  $('authName').value=currentProfile?.full_name||'';
  $('authEmail').value='';
  setAuthMode('convert');
  showAuthGate();
 });
 dialog.querySelector('.coram-logout-stay').focus();
}
const logoutDialogStyle=document.createElement('style');
logoutDialogStyle.textContent='.coram-logout-backdrop{position:fixed;inset:0;z-index:10080;display:grid;place-items:center;padding:20px;background:rgba(24,17,18,.42);backdrop-filter:blur(3px);animation:coramLogoutFade .16s ease-out}.coram-logout-card{box-sizing:border-box;width:min(100%,360px);padding:22px 20px 18px;border:1px solid rgba(120,37,50,.12);border-radius:18px;background:#fffdfb;color:#33282a;box-shadow:0 18px 55px rgba(25,15,17,.2)}.coram-logout-card h3{margin:0 0 8px;color:#782532;font-size:17px;line-height:1.25}.coram-logout-card p{margin:0;color:#6f6464;font-size:13px;line-height:1.55}.coram-logout-actions{display:flex;flex-direction:column;gap:8px;margin-top:18px}.coram-logout-actions button{min-height:40px;border:0;border-radius:10px;padding:10px 14px;font:700 12px system-ui,sans-serif;cursor:pointer}.coram-logout-stay{background:#f1ece8;color:#49383a}.coram-logout-confirm{background:#782532;color:#fff}.coram-logout-unlinked .coram-logout-link{min-height:44px;background:#782532;color:#fff;font-size:13px}.coram-logout-unlinked .coram-logout-stay{order:2}.coram-logout-unlinked .coram-logout-confirm{order:3;min-height:30px;padding:5px;background:transparent;color:#8b7779;font-size:11px;text-decoration:underline}.coram-logout-actions button:focus-visible{outline:3px solid #d8ad61;outline-offset:2px}@keyframes coramLogoutFade{from{opacity:0}to{opacity:1}}@media(prefers-reduced-motion:reduce){.coram-logout-backdrop{animation:none}}';
document.head.appendChild(logoutDialogStyle);
\n$('logoutBtn').onclick=showLogoutDialog;
  const config=window.CORAM_SUPABASE_CONFIG||{};
  if(!config.url||!config.anonKey)throw new Error('O serviço de acesso ainda não está configurado.');
  await window.CORAM_SUPABASE_SDK_READY;
  if(!window.coramSupabaseSDK?.createClient)throw new Error('A biblioteca de autenticação não foi carregada.');
  supabase=window.coramSupabaseSDK.createClient(config.url,config.anonKey,{auth:{persistSession:true,autoRefreshToken:true,detectSessionInUrl:true}});
  const recoveryHash=new URLSearchParams((window.location.hash||'').replace(/^#/,''));
  const recoveryQuery=new URLSearchParams(window.location.search);
  if(recoveryHash.get('type')==='recovery'||recoveryQuery.get('type')==='recovery'||recoveryQuery.get('flow')==='recovery')window.coramPasswordRecoveryPending=true;
  supabase.auth.onAuthStateChange((event,session)=>{
   if(event==='PASSWORD_RECOVERY'||window.coramPasswordRecoveryPending){
    window.coramPasswordRecoveryPending=true;currentUser=session?.user||currentUser;
    const cleanUrl=new URL(window.location.href);cleanUrl.searchParams.delete('flow');
    window.history.replaceState({},document.title,cleanUrl.pathname+(cleanUrl.search?cleanUrl.search:'')+cleanUrl.hash);
    setAuthMode('finish_password');showAuthGate('Para recuperar seu acesso, crie e salve uma nova senha abaixo. Você ainda não entrou na conta.','success');
   }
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
